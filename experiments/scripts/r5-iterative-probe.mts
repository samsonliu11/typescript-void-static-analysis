// Report Section 11.7, R5: walks the inferred return type of the review's
// recursive mapped type with the compiler API only, iteratively (no recursion
// in this script), one property per level, as the rule's visitType descends.
// Records, per level, whether the property type is a new type object, the
// time of getTypeOfSymbol, and where a stack overflow occurs.
//
// Usage: node --experimental-strip-types r5-iterative-probe.mts <max levels>
import { createProgram, ts } from './lib/harness.mts';

const file = '/virtual/review/file.ts';
const code = "type Outer<T> = { a: { [K in 'x']: Outer<{ [P in K]: T }>['a'] } };\nexport class C<T> {\n  m() {\n    return null! as Outer<T>['a'];\n  }\n}\n";
const program = createProgram({ [file]: code });
const checker = program.getTypeChecker();
const sf = program.getSourceFile(file)!;
const cls = sf.statements.find(ts.isClassDeclaration)!;
const method = cls.members.find(ts.isMethodDeclaration)!;
let type = checker.getReturnTypeOfSignature(checker.getSignatureFromDeclaration(method)!);
const max = Number(process.argv[2] ?? 2000);
const seen = new Set<import('typescript').Type>([type]);
let level = 0;
const checkpoints: string[] = [];
try {
  for (; level < max; level++) {
    const property = type.getProperties()[0];
    const start = process.hrtime.bigint();
    const next = checker.getTypeOfSymbol(property);
    const ms = Number(process.hrtime.bigint() - start) / 1e6;
    if (seen.has(next)) {
      console.log(`level ${level + 1}: type object seen before; the walk would stop here`);
      break;
    }
    seen.add(next);
    if ([1, 2, 5, 10, 20, 50, 100, 200, 500, 1000, 2000, 5000].includes(level + 1)) {
      checkpoints.push(`level ${level + 1}: new type object, getTypeOfSymbol ${ms.toFixed(2)} ms, ${checker.typeToString(next).length} chars as text`);
    }
    type = next;
  }
  console.log(checkpoints.join('\n'));
  console.log(`completed ${level} levels without an error; ${seen.size} distinct type objects`);
} catch (error) {
  console.log(checkpoints.join('\n'));
  console.log(`level ${level + 1}: ${(error as Error).message.split('\n')[0]}`);
}
