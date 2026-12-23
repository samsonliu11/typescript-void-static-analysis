// Adds to each occurrence of a real-world result file the index of the
// `void` among its type arguments (or the type parameter's index for a
// default), by parsing the files again without type information. Used for
// the classification of report Section 12.2.
//
// Usage: node --experimental-strip-types occurrence-index.mts <corpus.json> <out.json>
import * as fs from 'node:fs';
import * as path from 'node:path';

import { parser, REPO } from './lib/harness.mts';

const [input, out] = process.argv.slice(2);
const data = JSON.parse(fs.readFileSync(input, 'utf8'));
const store = path.join(REPO, 'node_modules/.pnpm');
const roots = new Map<string, string>();
const packageRoot = (spec: string) => {
  if (!roots.has(spec)) {
    const name = spec.slice(0, spec.lastIndexOf('@'));
    const version = spec.slice(spec.lastIndexOf('@') + 1);
    const prefix = `${name.replace('/', '+')}@${version}`;
    const dir = fs.readdirSync(store).find(d => d === prefix || d.startsWith(`${prefix}_`))!;
    roots.set(spec, path.join(store, dir, 'node_modules', name));
  }
  return roots.get(spec)!;
};
const resolveFile = (unit: string) => {
  if (data.corpus === 'sources') {
    return path.join(REPO, unit);
  }
  if (data.corpus === 'libs') {
    const [dir, file] = unit.split('/');
    return dir === 'lib' ? path.join(REPO, 'node_modules/.pnpm', fs.readdirSync(store).find(d => d === 'typescript@6.0.3')!, 'node_modules/typescript/lib', file) : path.join(REPO, 'node_modules/@types/node', dir === 'node' ? '' : dir, file);
  }
  const at = unit.indexOf('@', 1);
  const slash = unit.indexOf('/', at);
  return path.join(packageRoot(unit.slice(0, slash)), unit.slice(slash + 1));
};
for (const unit of data.units) {
  const fileName = resolveFile(unit.name);
  const code = fs.readFileSync(fileName, 'utf8');
  const { ast } = parser.parseForESLint(code, { filePath: fileName, loc: true, range: true });
  const byPosition = new Map<string, number>();
  const visit = (node: any) => {
    if (node.type === 'TSTypeParameterInstantiation' || node.type === 'TSTypeParameterDeclaration') {
      node.params.forEach((param: any, index: number) => {
        const target = node.type === 'TSTypeParameterDeclaration' ? param.default : param;
        if (target?.type === 'TSVoidKeyword') {
          byPosition.set(`${target.loc.start.line}:${target.loc.start.column + 1}`, index);
        }
      });
    }
    for (const key in node) {
      if (key === 'parent') continue;
      const value = node[key];
      for (const child of Array.isArray(value) ? value : [value]) {
        if (child && typeof child.type === 'string') visit(child);
      }
    }
  };
  visit(ast);
  for (const occurrence of unit.occurrences) {
    occurrence.index = byPosition.get(`${occurrence.line}:${occurrence.column}`);
    if (occurrence.index == null) {
      throw new Error(`${unit.name}:${occurrence.line}:${occurrence.column} not found`);
    }
  }
}
fs.writeFileSync(out, JSON.stringify(data, null, 1) + '\n');
