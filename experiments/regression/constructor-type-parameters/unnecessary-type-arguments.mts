// The constructor defect (DEFECT.md) is inherited from no-unnecessary-type-
// arguments, which the PR moved the code from. This lints that rule's own
// view of `new C<number>()`, where number is C's default, so the type
// argument is unnecessary, with and without a declared constructor.
//
// Usage: node --experimental-strip-types unnecessary-type-arguments.mts <variant,...>
import { lintSnippet, loadRule } from '../../scripts/lib/harness.mts';

const cases = {
  'class without a constructor': 'class C<T = number> {\n  value!: T;\n}\nconst c = new C<number>();',
  'class with a constructor': 'class C<T = number> {\n  value!: T;\n  constructor() {}\n}\nconst c = new C<number>();',
  'class with a constructor parameter': 'class C<T = number> {\n  constructor(public value: string) {}\n}\nconst c = new C<number>("x");',
  'function (control)': 'declare function f<T = number>(): T;\nconst x = f<number>();',
};
for (const variant of process.argv[2].split(',')) {
  const rule = loadRule(variant, 'no-unnecessary-type-arguments');
  for (const [title, code] of Object.entries(cases)) {
    const reports = lintSnippet(code, rule, undefined, true);
    console.log(`${variant.padEnd(16)} ${title.padEnd(36)} ${reports.length ? reports.map(r => `${r.line}:${r.column} ${r.messageId}`).join(', ') : '(none)'}`);
  }
}
