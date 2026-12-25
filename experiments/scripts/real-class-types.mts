// Counts how many types the search of fc90becff expands for the type
// parameters of real source code, to see how near real classes come to its
// limit of 50 types from one declaration. Every type parameter of a source
// tree is searched, whether or not it ever receives void. fc90becff counts the
// types of all inferred members together, so the largest count of one
// declaration is the number that its limit applies to. The build is not
// changed on disk: the counter is added to the text of the module when it is
// loaded.
//
// Usage: node --experimental-strip-types real-class-types.mts <out.json> [tree,...]
import * as fs from 'node:fs';
import { createRequire, Module } from 'node:module';
import * as path from 'node:path';

import { environment, REPO, ts, WORK } from './lib/harness.mts';

const pnpm = path.join(REPO, 'node_modules/.pnpm');
const packages = ['eslint-plugin', 'rule-tester', 'scope-manager', 'type-utils', 'typescript-estree', 'utils', 'website'];
const trees: Record<string, string> = {
  'ajv@8.20.0': path.join(pnpm, 'ajv@8.20.0/node_modules/ajv/lib'), ...Object.fromEntries(['zod@3.25.76', 'zod@4.6.7'].map(z => [z, path.join(pnpm, z, 'node_modules/zod/src')])),
  ...Object.fromEntries(packages.map(p => [p, path.join(REPO, 'packages', p, p === 'website' ? '' : 'src')])),
};
const walk = (dir: string): string[] =>
  fs.readdirSync(dir, { withFileTypes: true }).flatMap(e => {
    const full = path.join(dir, e.name);
    return e.isDirectory() ? (/^(node_modules|dist|build|tests?|__tests__|benchmarks)$/.test(e.name) ? [] : walk(full))
      : /\.tsx?$/.test(e.name) && !/\.(d|test|spec)\.ts$/.test(e.name) ? [full] : [];
  });

const file = path.join(WORK, 'variants/fc90becff/packages/eslint-plugin/dist/rules/no-invalid-void-type-utils/getTypeParameterUses.js');
const end = 'inferredTypes.some(visitInferredType);';
const source = fs.readFileSync(file, 'utf8');
if (source.split(end).length !== 2) {
  throw new Error('the module of fc90becff has another form than expected');
}
const counts: { fields: number; members: number; mostOfOneDeclaration: number; types: number }[] = [];
const module = new Module(file) as any;
module.filename = file;
module.require = createRequire(file);
module.count = (inferred: any[], expanded: Map<unknown, Set<unknown>>) => {
  const sizes = [...expanded.values()].map(types => types.size);
  counts.push({ members: inferred.length, fields: inferred.filter(n => ts.isPropertyDeclaration(n)).length, mostOfOneDeclaration: Math.max(0, ...sizes), types: sizes.reduce((a, b) => a + b, 0) });
};
module._compile(source.replace(end, `${end} if (inferredTypes.length) module.count(inferredTypes, expanded);`), file);

const [out, chosen] = process.argv.slice(2);
const results = (chosen?.split(',') ?? Object.keys(trees)).map(name => {
  const files = walk(trees[name]);
  const program = ts.createProgram(files, { allowImportingTsExtensions: true, jsx: 1, module: 99, moduleResolution: 100, noEmit: true, skipLibCheck: true, strict: true, target: 99, types: [] });
  const checker = program.getTypeChecker(), own = new Set(files), seen = new Set<unknown>();
  counts.length = 0;
  const visit = (node: any): void => {
    if (ts.isTypeParameterDeclaration(node) && !ts.isInferTypeNode(node.parent) && !ts.isMappedTypeNode(node.parent)) {
      const symbol = checker.getSymbolAtLocation(node.name);
      if (symbol && !seen.has(symbol)) {
        seen.add(symbol);
        module.exports.getTypeParameterUses(symbol, checker);
      }
    }
    ts.forEachChild(node, visit);
  };
  program.getSourceFiles().filter(f => own.has(f.fileName)).forEach(visit);
  const most = (key: keyof (typeof counts)[number]) => Math.max(0, ...counts.map(c => c[key]));
  const result = { tree: name, files: files.length, typeParameters: seen.size, withInferredTypes: counts.length, withInferredFields: counts.filter(c => c.fields).length,
                   mostInferredMembers: most('members'), mostTypesOfOneDeclaration: most('mostOfOneDeclaration'), mostTypes: most('types') };
  console.log(JSON.stringify(result));
  return result;
});
fs.writeFileSync(out, `${JSON.stringify({ environment: environment(), build: 'fc90becff', results }, null, 1)}\n`);
