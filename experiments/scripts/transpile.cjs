// Transpiles every .ts file under <src> to CommonJS under <out> with
// ts.transpileModule, copying .json files. The package builds with
// isolatedModules, so per-file transpilation emits what its tsc build emits.
// Usage: node transpile.cjs <src> <out>   (TSESLINT_REPO must be set)
const fs = require('node:fs');
const path = require('node:path');

const repo = process.env.TSESLINT_REPO;
if (!repo) {
  throw new Error('set TSESLINT_REPO; see REPRODUCIBILITY.md');
}
const ts = require(require.resolve('typescript', { paths: [path.join(repo, 'packages/eslint-plugin')] }));
const [src, out] = process.argv.slice(2);
const compilerOptions = {
  esModuleInterop: true,
  module: ts.ModuleKind.CommonJS,
  target: ts.ScriptTarget.ES2022,
};
let count = 0;
(function walk(dir) {
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const from = path.join(dir, entry.name);
    const rel = path.relative(src, from);
    if (entry.isDirectory()) {
      walk(from);
    } else if (entry.name.endsWith('.ts') && !entry.name.endsWith('.d.ts')) {
      const to = path.join(out, rel.replace(/\.ts$/, '.js'));
      fs.mkdirSync(path.dirname(to), { recursive: true });
      const { outputText } = ts.transpileModule(fs.readFileSync(from, 'utf8'), {
        compilerOptions,
        fileName: from,
      });
      fs.writeFileSync(to, outputText);
      count++;
    } else if (entry.name.endsWith('.json')) {
      const to = path.join(out, rel);
      fs.mkdirSync(path.dirname(to), { recursive: true });
      fs.copyFileSync(from, to);
    }
  }
})(src);
console.log(`transpiled ${count} files`);
