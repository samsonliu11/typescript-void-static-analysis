// Shared helpers for the experiments: loading the built rule variants, making
// in-memory TypeScript programs, and linting with or without type information.
//
// Environment: TSESLINT_REPO (typescript-eslint checkout whose node_modules
// supply typescript, eslint and the parser) and VOID_WORK (where
// build-variants.sh put the variants). See REPRODUCIBILITY.md.
import { createRequire } from 'node:module';
import * as path from 'node:path';

export function requiredEnv(name: string): string {
  const value = process.env[name];
  if (!value) {
    throw new Error(`set ${name}; see REPRODUCIBILITY.md`);
  }
  return value;
}

export const REPO = requiredEnv('TSESLINT_REPO');
export const WORK = requiredEnv('VOID_WORK');

export const requireFromPlugin = createRequire(
  path.join(REPO, 'packages/eslint-plugin/package.json'),
);
export const ts = requireFromPlugin('typescript') as typeof import('typescript');
const eslint = requireFromPlugin('eslint') as typeof import('eslint');
export const { Linter } = eslint;
export const parser = requireFromPlugin('@typescript-eslint/parser');

const unwrap = (m: any) => m.default?.default ?? m.default ?? m;

export function loadRule(variant: string, name = 'no-invalid-void-type'): unknown {
  return unwrap(
    requireFromPlugin(
      path.join(WORK, 'variants', variant, `packages/eslint-plugin/dist/rules/${name}.js`),
    ),
  );
}

export const compilerOptions: import('typescript').CompilerOptions = {
  lib: ['lib.esnext.d.ts'],
  module: ts.ModuleKind.ESNext,
  moduleResolution: ts.ModuleResolutionKind.Bundler,
  noEmit: true,
  skipLibCheck: true,
  strict: true,
  target: ts.ScriptTarget.ESNext,
  types: [],
};

// Library SourceFiles are shared between programs, as a language service
// document registry shares them; every program still gets its own checker.
const sharedSourceFiles = new Map<string, import('typescript').SourceFile>();

export function createProgram(
  inMemory: Record<string, string>,
  options = compilerOptions,
  rootNames = Object.keys(inMemory),
): import('typescript').Program {
  const host = ts.createCompilerHost(options, true);
  const getSourceFile = host.getSourceFile.bind(host);
  const fileExists = host.fileExists.bind(host);
  const readFile = host.readFile.bind(host);
  const directoryExists = host.directoryExists?.bind(host);
  const inMemoryDirectories = new Set(
    Object.keys(inMemory).flatMap(f => {
      const directories: string[] = [];
      for (let d = path.dirname(f); d !== '/'; d = path.dirname(d)) {
        directories.push(d);
      }
      return directories;
    }),
  );
  // In-memory files live under /virtual, which is also the program's
  // current directory: TypeOrValueSpecifier's { from: 'file' } only matches
  // declarations in files under it.
  host.getCurrentDirectory = () => '/virtual';
  host.fileExists = f => f in inMemory || fileExists(f);
  host.readFile = f => inMemory[f] ?? readFile(f);
  // Module resolution looks for directories before files.
  host.directoryExists = d => inMemoryDirectories.has(d) || (directoryExists?.(d) ?? false);
  host.getSourceFile = (fileName, languageVersion, onError, shouldCreate) => {
    if (fileName in inMemory) {
      return ts.createSourceFile(fileName, inMemory[fileName], languageVersion, true);
    }
    if (fileName.endsWith('.d.ts')) {
      let sourceFile = sharedSourceFiles.get(fileName);
      if (!sourceFile) {
        sourceFile = getSourceFile(fileName, languageVersion, onError, shouldCreate);
        if (sourceFile) {
          sharedSourceFiles.set(fileName, sourceFile);
        }
      }
      return sourceFile;
    }
    return getSourceFile(fileName, languageVersion, onError, shouldCreate);
  };
  return ts.createProgram(rootNames, options, host);
}

export interface Diagnostic {
  code: number;
  line: number;
  message: string;
}

export function compilerDiagnostics(program: import('typescript').Program, fileName: string): Diagnostic[] {
  return ts
    .getPreEmitDiagnostics(program)
    .filter(d => d.file?.fileName === fileName)
    .map(d => ({
      code: d.code,
      line: d.file!.getLineAndCharacterOfPosition(d.start ?? 0).line + 1,
      message: ts.flattenDiagnosticMessageText(d.messageText, ' '),
    }));
}

export function parse(code: string, fileName: string, program?: import('typescript').Program): unknown {
  return parser.parseForESLint(code, {
    comment: true,
    ecmaVersion: 'latest',
    filePath: fileName,
    loc: true,
    range: true,
    sourceType: 'module',
    tokens: true,
    ...(program ? { programs: [program] } : {}),
  });
}

export const linter = new Linter({ configType: 'flat', cwd: '/' });

export interface Report {
  column: number;
  line: number;
  messageId: string;
}

/** Lints one parsed file with one rule variant; throws on parse errors. */
export function lint(code: string, fileName: string, parsed: unknown, rule: unknown, ruleOptions?: object): Report[] {
  const config = [
    {
      files: ['**/*.ts', '**/*.tsx', '**/*.mts', '**/*.cts', '**/*.js'],
      languageOptions: { parser: { parseForESLint: () => parsed } },
      linterOptions: { reportUnusedDisableDirectives: 'off' },
      ...(rule
        ? {
            plugins: { experiment: { rules: { rule } } },
            rules: { 'experiment/rule': ['error', ...(ruleOptions ? [ruleOptions] : [])] },
          }
        : {}),
    },
  ];
  const messages = linter.verify(code, config as never, fileName);
  const fatal = messages.find(m => m.fatal || m.ruleId == null);
  if (fatal) {
    throw new Error(`${fileName}: ${fatal.message}`);
  }
  return messages
    .filter(m => m.ruleId === 'experiment/rule')
    .map(m => ({ column: m.column, line: m.line, messageId: m.messageId! }));
}

/** Lints a single in-memory file, typed (with a fresh program) or untyped. */
export function lintSnippet(code: string, rule: unknown, ruleOptions: object | undefined, typed: boolean, fileName = '/virtual/file.ts'): Report[] {
  const program = typed ? createProgram({ [fileName]: code }) : undefined;
  return lint(code, fileName, parse(code, fileName, program), rule, ruleOptions);
}

export function environment(): Record<string, string> {
  return {
    eslint: requireFromPlugin('eslint/package.json').version,
    node: process.version,
    parser: requireFromPlugin('@typescript-eslint/parser/package.json').version,
    platform: `${process.platform} ${process.arch}`,
    typescript: ts.version,
  };
}
