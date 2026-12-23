// Differential evaluation of rule variants on real code and on the rule's own
// test snippets (report Chapter 12).
//
// Every `void` type argument and type parameter default in the linted files
// is recorded as an occurrence, with what receives it and which variants
// report it, so that differences can be classified one by one.
//
// Usage: node --experimental-strip-types realworld.mts <corpus> <variant,...> <out.json>
// Corpora:
//   tests     every snippet, with its options, of the baseline and v2.0.0 test
//             files (experiments/datasets), typed (one program per snippet)
//             and untyped
//   sources   the src files of every package of the typescript-eslint
//             checkout, one program per package (its tsconfig.build.json)
//   libs      TypeScript's lib .d.ts files and @types/node, one program
//   packages  the declaration files of 11 installed packages, one program each
import * as fs from 'node:fs';
import * as path from 'node:path';

import { environment, linter, loadRule, parser, REPO, requireFromPlugin, ts } from './lib/harness.mts';

const [corpus, variantArg, out] = process.argv.slice(2);
const variants = variantArg.split(',');
const rules = Object.fromEntries(variants.map(v => [v, loadRule(v)]));
const DATASETS = path.join(import.meta.dirname, '../datasets');

// Message ids that v1.0.0 renamed; reports are compared by what they mean.
const renamedMessageIds: Record<string, string> = {
  invalidVoidForGeneric: 'invalidVoidForType',
  invalidVoidNotReturnOrGeneric: 'invalidVoidNotReturnOrTypeArgument',
  invalidVoidNotReturnOrThisParamOrGeneric: 'invalidVoidNotReturnOrThisParamOrTypeArgument',
};

interface Occurrence {
  column: number;
  /** Where the receiving declaration is, as package/file:line. */
  declaredAt?: string;
  kind: 'default' | 'typeArgument';
  line: number;
  /** What receives the type argument, or declares the type parameter. */
  receiver: string;
  /** The syntax around it: TSTypeReference, CallExpression, ... */
  site: string;
}

/** Shortens a declaration's file name to package/file. */
function shortFile(fileName: string): string {
  const inModules = fileName.lastIndexOf('/node_modules/');
  if (inModules >= 0) {
    return fileName.slice(inModules + '/node_modules/'.length);
  }
  return fileName.startsWith(REPO) ? path.relative(REPO, fileName) : path.basename(fileName);
}

/** Finds the `void` type arguments and defaults in a parsed file. */
function findOccurrences(ast: any, code: string, services: any): Occurrence[] {
  const found: Occurrence[] = [];
  const checker: import('typescript').TypeChecker | undefined = services?.program?.getTypeChecker();
  const text = (node: any) => code.slice(node.range[0], node.range[1]).replace(/\s+/g, ' ').slice(0, 80);
  const where = (declaration: import('typescript').Node | undefined) => {
    if (!declaration) {
      return undefined;
    }
    const file = declaration.getSourceFile();
    return `${shortFile(file.fileName)}:${file.getLineAndCharacterOfPosition(declaration.getStart()).line + 1}`;
  };
  const receiverDeclaration = (receiver: any, site: any) => {
    if (!checker) {
      return undefined;
    }
    const tsNode = services.esTreeNodeToTSNodeMap.get(site);
    if (tsNode && (ts.isCallExpression(tsNode) || ts.isNewExpression(tsNode) || ts.isTaggedTemplateExpression(tsNode))) {
      return where(checker.getResolvedSignature(tsNode)?.getDeclaration());
    }
    const nameNode = services.esTreeNodeToTSNodeMap.get(receiver);
    let symbol = nameNode && checker.getSymbolAtLocation(nameNode);
    if (symbol && symbol.flags & ts.SymbolFlags.Alias) {
      symbol = checker.getAliasedSymbol(symbol);
    }
    return where(symbol?.declarations?.[0]);
  };
  const ownerName = (owner: any): string =>
    owner?.id?.name ?? owner?.key?.name ?? (owner?.parent?.type === 'VariableDeclarator' ? owner.parent.id.name : undefined) ?? owner?.type ?? '?';
  const visit = (node: any, ancestors: any[]) => {
    const [parent, grandparent, owner] = [ancestors.at(-1), ancestors.at(-2), ancestors.at(-3)];
    if (node.type === 'TSVoidKeyword') {
      if (parent?.type === 'TSTypeParameterInstantiation') {
        const receiver =
          grandparent.typeName ?? grandparent.callee ?? grandparent.expression ?? grandparent.exprName ?? grandparent.qualifier ?? grandparent.tag ?? grandparent.name ?? grandparent.superClass;
        found.push({
          column: node.loc.start.column + 1,
          declaredAt: receiver ? receiverDeclaration(receiver, grandparent) : undefined,
          kind: 'typeArgument',
          line: node.loc.start.line,
          receiver: receiver ? text(receiver) : '?',
          site: grandparent.type,
        });
      } else if (parent?.type === 'TSTypeParameter' && parent.default === node) {
        found.push({
          column: node.loc.start.column + 1,
          declaredAt: checker ? where(services.esTreeNodeToTSNodeMap.get(owner)) : undefined,
          kind: 'default',
          line: node.loc.start.line,
          receiver: `${parent.name.name} of ${ownerName(owner)}`,
          site: 'TSTypeParameter',
        });
      }
    }
    for (const key in node) {
      if (key === 'parent' || key === 'loc' || key === 'range' || key === 'tokens' || key === 'comments') {
        continue;
      }
      const value = node[key];
      for (const child of Array.isArray(value) ? value : [value]) {
        if (child && typeof child.type === 'string') {
          visit(child, [...ancestors, node]);
        }
      }
    }
  };
  visit(ast, []);
  return found;
}

type Result = string[] | string;

function lintWith(program: import('typescript').Program | undefined, code: string, fileName: string, rule: unknown, options: unknown[]): { ast: any; result: Result; services: any } {
  const parsed = parser.parseForESLint(code, {
    comment: true,
    ecmaVersion: 'latest',
    filePath: fileName,
    loc: true,
    range: true,
    sourceType: 'module',
    tokens: true,
    ...(program ? { programs: [program] } : {}),
  });
  try {
    const messages = linter.verify(
      code,
      [
        {
          files: ['**/*.ts', '**/*.tsx', '**/*.d.ts', '**/*.mts', '**/*.cts'],
          languageOptions: { parser: { parseForESLint: () => parsed } },
          linterOptions: { reportUnusedDisableDirectives: 'off' },
          plugins: { p: { rules: { r: rule } } },
          rules: { 'p/r': ['error', ...options] },
        },
      ] as never,
      // ESLint ignores node_modules; the parse above already has the real path.
      fileName.replaceAll('/node_modules/', '/node-modules/'),
    );
    const fatal = messages.find(m => m.fatal || m.ruleId == null);
    if (fatal) {
      return { ast: parsed.ast, result: `fatal: ${fatal.message}`, services: parsed.services };
    }
    return {
      ast: parsed.ast,
      services: parsed.services,
      result: messages.filter(m => m.ruleId === 'p/r').map(m => `${m.line}:${m.column} ${renamedMessageIds[m.messageId!] ?? m.messageId}`),
    };
  } catch (error) {
    const message = (error as Error).message.split('\n')[0];
    return { ast: parsed.ast, result: /type information|parserOptions/.test(message) ? 'requires-type-information' : `config-error: ${message}`, services: parsed.services };
  }
}

interface Unit {
  name: string;
  occurrences: (Occurrence & { reportedBy: string[] })[];
  options: unknown[];
  results: Record<string, Result>;
  typed: boolean;
}
const units: Unit[] = [];
let linted = 0;

function compare(name: string, code: string, fileName: string, program: import('typescript').Program | undefined, options: unknown[] = []) {
  linted++;
  const results: Record<string, Result> = {};
  let occurrences: Occurrence[] = [];
  for (const [variant, rule] of Object.entries(rules)) {
    const { ast, result, services } = lintWith(program, code, fileName, rule, options);
    results[variant] = result;
    if (variant === variants[0]) {
      occurrences = findOccurrences(ast, code, program ? services : undefined);
    }
  }
  const anyReport = Object.values(results).some(r => typeof r === 'string' || r.length);
  if (!occurrences.length && !anyReport) {
    return;
  }
  units.push({
    name,
    occurrences: occurrences.map(o => ({
      ...o,
      reportedBy: variants.filter(v => {
        const r = results[v];
        return typeof r !== 'string' && r.some(x => x.startsWith(`${o.line}:${o.column} `));
      }),
    })),
    options,
    results,
    typed: program != null,
  });
}

const snippetOptions: import('typescript').CompilerOptions = {
  lib: ['lib.esnext.d.ts', 'lib.dom.d.ts'],
  noEmit: true,
  skipLibCheck: true,
  strict: true,
  target: ts.ScriptTarget.ESNext,
  types: [],
};

function snippetProgram(code: string, fileName: string) {
  const host = ts.createCompilerHost(snippetOptions, true);
  const getSourceFile = host.getSourceFile.bind(host);
  const fileExists = host.fileExists.bind(host);
  host.getCurrentDirectory = () => '/virtual';
  host.fileExists = f => f === fileName || fileExists(f);
  host.getSourceFile = (f, l, ...rest) => (f === fileName ? ts.createSourceFile(f, code, l, true) : getSourceFile(f, l, ...rest));
  return ts.createProgram([fileName], snippetOptions, host);
}

/** Extracts the code and options of every test case of a RuleTester file. */
function extractSnippets(testFile: string, origin: string) {
  const text = fs.readFileSync(testFile, 'utf8');
  const source = ts.createSourceFile(testFile, text, ts.ScriptTarget.ESNext, true);
  const snippets: { code: string; options: unknown[]; origin: string; typed: boolean }[] = [];
  let typed = true;
  const stringValue = (node: import('typescript').Node): string | undefined => {
    if (ts.isStringLiteral(node) || ts.isNoSubstitutionTemplateLiteral(node)) {
      return node.text;
    }
    if (ts.isTaggedTemplateExpression(node) && ts.isNoSubstitutionTemplateLiteral(node.template)) {
      return node.template.text;
    }
    return undefined;
  };
  const visitRun = (node: import('typescript').Node, run: string): void => {
    if (ts.isArrayLiteralExpression(node)) {
      for (const element of node.elements) {
        const code = stringValue(element);
        if (code != null) {
          snippets.push({ code, options: [], origin: run, typed });
        } else {
          visitRun(element, run);
        }
      }
      return;
    }
    if (ts.isObjectLiteralExpression(node)) {
      const property = (name: string) =>
        node.properties.find((p): p is import('typescript').PropertyAssignment => ts.isPropertyAssignment(p) && p.name.getText(source) === name);
      const code = property('code');
      if (code) {
        // Cases that need their own project (JSDoc fixtures) are left out.
        if (property('languageOptions') || property('filename')) {
          return;
        }
        const value = stringValue(code.initializer);
        if (value != null) {
          const options = property('options');
          // The options in these test files are literals.
          snippets.push({ code: value, options: options ? new Function(`return (${options.initializer.getText(source)});`)() : [], origin: run, typed });
        }
        return;
      }
    }
    ts.forEachChild(node, child => visitRun(child, run));
  };
  const visit = (node: import('typescript').Node): void => {
    if (ts.isCallExpression(node) && ts.isPropertyAccessExpression(node.expression) && node.expression.name.text === 'run') {
      typed = !node.expression.expression.getText(source).includes('WithoutTypes');
      const name = node.arguments[0] && stringValue(node.arguments[0]);
      for (const argument of node.arguments.slice(2)) {
        visitRun(argument, `${origin} > ${name}`);
      }
      return;
    }
    ts.forEachChild(node, visit);
  };
  visit(source);
  return snippets;
}

const corpusFiles: Record<string, string[]> = {};

if (corpus === 'tests') {
  const seen = new Set<string>();
  for (const [file, origin] of [
    ['baseline-no-invalid-void-type.test.ts', 'baseline'],
    ['v2.0.0-no-invalid-void-type.test.ts', 'v2.0.0'],
  ]) {
    for (const snippet of extractSnippets(path.join(DATASETS, file), origin)) {
      for (const typed of [true, false]) {
        const key = JSON.stringify([snippet.code, snippet.options, typed]);
        if (seen.has(key)) {
          continue;
        }
        seen.add(key);
        const fileName = /<\w+[ />]/.test(snippet.code) && snippet.code.includes('</') ? '/virtual/file.tsx' : '/virtual/file.ts';
        compare(`${typed ? 'typed' : 'untyped'} ${snippet.origin}\n${snippet.code.trim()}`, snippet.code, fileName, typed ? snippetProgram(snippet.code, fileName) : undefined, snippet.options);
      }
    }
  }
} else if (corpus === 'sources') {
  for (const pkg of fs.readdirSync(path.join(REPO, 'packages')).sort()) {
    const configPath = path.join(REPO, 'packages', pkg, 'tsconfig.build.json');
    if (!fs.existsSync(configPath)) {
      continue;
    }
    const config = ts.getParsedCommandLineOfConfigFile(configPath, {}, { ...ts.sys, onUnRecoverableConfigFileDiagnostic: () => {} })!;
    const program = ts.createProgram(config.fileNames, config.options);
    const files = config.fileNames.filter(f => /\.[cm]?tsx?$/.test(f) && f.includes('/src/'));
    corpusFiles[pkg] = files.map(f => path.relative(REPO, f));
    for (const fileName of files) {
      const code = fs.readFileSync(fileName, 'utf8');
      if (code.includes('void')) {
        compare(path.relative(REPO, fileName), code, fileName, program);
      } else {
        linted++;
      }
    }
  }
} else if (corpus === 'libs') {
  const tsLib = path.dirname(ts.getDefaultLibFilePath({}));
  const libFiles = fs.readdirSync(tsLib).filter(f => /^lib\..*\.d\.ts$/.test(f)).map(f => path.join(tsLib, f));
  const nodeTypes = path.join(REPO, 'node_modules/@types/node');
  const nodeFiles = (fs.readdirSync(nodeTypes, { recursive: true }) as string[])
    .map(f => path.join(nodeTypes, String(f)))
    .filter(f => f.endsWith('.d.ts') && !f.includes('/ts5.') && !f.includes('/compatibility/'));
  const options: import('typescript').CompilerOptions = {
    lib: ['lib.esnext.full.d.ts'],
    noEmit: true,
    skipLibCheck: true,
    target: ts.ScriptTarget.ESNext,
    types: ['node'],
    typeRoots: [path.join(REPO, 'node_modules/@types')],
  };
  const program = ts.createProgram(nodeFiles, options);
  const inProgram = new Set(program.getSourceFiles().map(f => f.fileName));
  const files = [...libFiles, ...nodeFiles].filter(f => inProgram.has(f));
  corpusFiles.libs = files.map(f => `${path.basename(path.dirname(f))}/${path.basename(f)}`);
  for (const fileName of files) {
    const code = fs.readFileSync(fileName, 'utf8');
    if (code.includes('void')) {
      compare(`${path.basename(path.dirname(fileName))}/${path.basename(fileName)}`, code, fileName, program);
    } else {
      linted++;
    }
  }
} else if (corpus === 'packages') {
  const store = path.join(REPO, 'node_modules/.pnpm');
  const packages: [string, string][] = [
    ['nx', 'nx@'],
    ['vitest', 'vitest@'],
    ['typescript', 'typescript@6.0.3'],
    ['@jsonjoy.com/fs-node', '@jsonjoy.com+fs-node@'],
    ['webpack', 'webpack@'],
    ['monaco-editor', 'monaco-editor@'],
    ['lru-cache', 'lru-cache@11'],
    ['@rspack/core', '@rspack+core@'],
    ['vite', 'vite@'],
    ['@rushstack/node-core-library', '@rushstack+node-core-library@'],
    ['path-scurry', 'path-scurry@'],
  ];
  const options: import('typescript').CompilerOptions = {
    lib: ['lib.esnext.full.d.ts'],
    module: ts.ModuleKind.ESNext,
    moduleResolution: ts.ModuleResolutionKind.Bundler,
    noEmit: true,
    skipLibCheck: true,
    target: ts.ScriptTarget.ESNext,
    types: ['node'],
    typeRoots: [path.join(REPO, 'node_modules/@types')],
  };
  for (const [name, prefix] of packages) {
    const entry = fs.readdirSync(store).filter(d => d.startsWith(prefix)).sort()[0];
    const root = path.join(store, entry, 'node_modules', name);
    const version = JSON.parse(fs.readFileSync(path.join(root, 'package.json'), 'utf8')).version;
    const fileNames = (fs.readdirSync(root, { recursive: true }) as string[])
      .filter(f => /\.d\.[cm]?ts$/.test(f) && !f.split(path.sep).includes('node_modules'))
      .map(f => path.join(root, f))
      .sort();
    const program = ts.createProgram(fileNames, options);
    const inProgram = new Set(program.getSourceFiles().map(f => f.fileName));
    corpusFiles[`${name}@${version}`] = fileNames.filter(f => inProgram.has(f)).map(f => path.relative(root, f));
    for (const fileName of fileNames) {
      const code = fs.readFileSync(fileName, 'utf8');
      if (inProgram.has(fileName) && code.includes('void')) {
        compare(`${name}@${version}/${path.relative(root, fileName)}`, code, fileName, program);
      } else {
        linted++;
      }
    }
    console.error(`${name}@${version}: ${fileNames.length} declaration files`);
  }
} else {
  throw new Error(`unknown corpus ${corpus}`);
}

const occurrences = units.flatMap(u => u.occurrences);
const summary = Object.fromEntries(
  variants.map(v => [
    v,
    {
      failedUnits: units.filter(u => typeof u.results[v] === 'string').length,
      reports: units.reduce((n, u) => n + (typeof u.results[v] === 'string' ? 0 : u.results[v].length), 0),
      reportsOnVoidTypeArgumentsAndDefaults: occurrences.filter(o => o.reportedBy.includes(v)).length,
    },
  ]),
);
fs.writeFileSync(
  out,
  JSON.stringify(
    {
      corpus,
      environment: { ...environment(), eslintPlugin: requireFromPlugin('@typescript-eslint/eslint-plugin/package.json').version },
      files: corpusFiles,
      lintedUnits: linted,
      occurrences: occurrences.length,
      summary,
      units,
      variants,
    },
    null,
    1,
  ) + '\n',
);
console.log(`${corpus}: ${linted} units linted, ${units.length} with void type arguments, defaults or reports, ${occurrences.length} occurrences`);
for (const v of variants) {
  console.log(`  ${v.padEnd(18)} ${JSON.stringify(summary[v])}`);
}
