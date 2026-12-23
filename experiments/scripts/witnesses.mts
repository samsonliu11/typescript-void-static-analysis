// Compiler witnesses for the real-world ground truth (report Section 12.2).
// For a receiver that rule R3 (omissible parameter) accepts, a witness is a
// program that uses the receiver's real declaration and compiles with
// `T = void` but not with `T = undefined`: it shows that `void` lets some
// caller leave an argument out. For a receiver the rule reports, the "same"
// checks are the uses that compile, or fail on the same line with the same
// error code, alike with both types.
//
// Each entry of ../datasets/realworld-witnesses.json names the package whose
// installed declarations it imports. The program is a virtual file in the
// package's directory, so relative imports resolve to its real files.
//
// Usage: node --experimental-strip-types witnesses.mts <out.json>
import * as fs from 'node:fs';
import * as path from 'node:path';

import { REPO, ts } from './lib/harness.mts';

interface Entry {
  code: string;
  expect: 'same' | 'void-only';
  id: string;
  /** Directory prefix of the package in node_modules/.pnpm, and its name. */
  package?: [prefix: string, name: string];
  receiver: string;
}

const entries: Entry[] = JSON.parse(fs.readFileSync(path.join(import.meta.dirname, '../datasets/realworld-witnesses.json'), 'utf8'));
const store = path.join(REPO, 'node_modules/.pnpm');
const options: import('typescript').CompilerOptions = {
  lib: ['lib.esnext.full.d.ts'],
  module: ts.ModuleKind.ESNext,
  moduleResolution: ts.ModuleResolutionKind.Bundler,
  noEmit: true,
  skipLibCheck: true,
  strict: true,
  target: ts.ScriptTarget.ESNext,
  types: ['node'],
  typeRoots: [path.join(REPO, 'node_modules/@types')],
};

function compile(root: string, code: string) {
  const fileName = path.join(root, '__void_witness__.ts');
  const host = ts.createCompilerHost(options, true);
  const getSourceFile = host.getSourceFile.bind(host);
  const fileExists = host.fileExists.bind(host);
  host.fileExists = f => f === fileName || fileExists(f);
  host.getSourceFile = (f, l, ...rest) => (f === fileName ? ts.createSourceFile(f, code, l, true) : getSourceFile(f, l, ...rest));
  const program = ts.createProgram([fileName], options, host);
  const source = program.getSourceFile(fileName)!;
  return [...program.getSyntacticDiagnostics(source), ...program.getSemanticDiagnostics(source)].map(d => {
    const line = d.start == null ? 0 : source.getLineAndCharacterOfPosition(d.start).line + 1;
    return `${line}: TS${d.code} ${ts.flattenDiagnosticMessageText(d.messageText, ' ').slice(0, 120)}`;
  });
}

const results = [];
let mismatches = 0;
for (const entry of entries) {
  let root = path.join(REPO, 'witness-root');
  let version = 'lib';
  if (entry.package) {
    const [prefix, name] = entry.package;
    const dir = fs.readdirSync(store).filter(d => d.startsWith(prefix)).sort()[0];
    root = path.join(store, dir, 'node_modules', name);
    version = `${name}@${JSON.parse(fs.readFileSync(path.join(root, 'package.json'), 'utf8')).version}`;
  }
  const withVoid = compile(root, entry.code.replaceAll('$T', 'void'));
  const withUndefined = compile(root, entry.code.replaceAll('$T', 'undefined'));
  // Diagnostics are compared by line and code: messages name the types.
  const lineAndCode = (diagnostics: string[]) => JSON.stringify(diagnostics.map(d => d.split(' ')[0] + d.split(' ')[1]));
  const observed = withVoid.length === 0 && withUndefined.length > 0 ? 'void-only' : lineAndCode(withVoid) === lineAndCode(withUndefined) ? 'same' : 'different';
  const ok = observed === entry.expect;
  mismatches += ok ? 0 : 1;
  results.push({ ...entry, observed, ok, package: version, withUndefined, withVoid });
  console.log(`${ok ? 'ok  ' : 'FAIL'} ${entry.id.padEnd(28)} ${version.padEnd(34)} expect ${entry.expect.padEnd(9)} observed ${observed}${withUndefined.length ? `  (undefined: ${withUndefined[0]})` : ''}`);
}
fs.writeFileSync(process.argv[2], JSON.stringify({ results, typescript: ts.version }, null, 1) + '\n');
console.log(`${entries.length} witnesses, ${mismatches} mismatches`);
process.exitCode = mismatches ? 1 : 0;
