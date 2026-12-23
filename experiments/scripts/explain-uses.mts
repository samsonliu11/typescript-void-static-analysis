// Prints what a variant's getTypeParameterUses finds for type parameters,
// to check the examples the report gives (figures fig04 and fig05, Section 12.2).
// Uses are reported per type parameter as computed by the built variant:
// whether `void` is meaningful, the `this` flag, and what it is passed to.
// To tell *which* use made `void` meaningful, run it on variations of a
// declaration, as the report does.
//
// Usage: node --experimental-strip-types explain-uses.mts <variant> <file.ts> [<name>...]
// Without names, every type parameter declared in the file is listed.
import * as fs from 'node:fs';
import * as path from 'node:path';

import { createProgram, requireFromPlugin, ts, WORK } from './lib/harness.mts';

const [variant, file, ...names] = process.argv.slice(2);
const { getTypeParameterUses } = requireFromPlugin(
  path.join(WORK, 'variants', variant, 'packages/eslint-plugin/dist/rules/no-invalid-void-type-utils/getTypeParameterUses.js'),
) as { getTypeParameterUses: (symbol: import('typescript').Symbol, checker: import('typescript').TypeChecker) => { meaningful: boolean; passedTo: Set<import('typescript').Symbol | undefined>; thisParameter: boolean } };

const fileName = '/virtual/explain.ts';
const program = createProgram({ [fileName]: fs.readFileSync(file, 'utf8') });
const checker = program.getTypeChecker();
const source = program.getSourceFile(fileName)!;
const describe = (symbol: import('typescript').Symbol | undefined) => {
  if (!symbol) {
    return '(unresolved)';
  }
  const owner = symbol.declarations?.[0]?.parent as import('typescript').Node & { name?: import('typescript').Node };
  const ownerName = owner && 'name' in owner && owner.name ? owner.name.getText() : owner ? ts.SyntaxKind[owner.kind] : '?';
  return `${symbol.name} of ${ownerName}`;
};
const visit = (node: import('typescript').Node) => {
  if (ts.isTypeParameterDeclaration(node)) {
    const symbol = checker.getSymbolAtLocation(node.name)!;
    if (!names.length || names.includes(describe(symbol))) {
      const uses = getTypeParameterUses(symbol, checker);
      console.log(`${describe(symbol).padEnd(28)} meaningful=${uses.meaningful} this=${uses.thisParameter} passedTo=[${[...uses.passedTo].map(describe).join(', ')}]`);
    }
  }
  ts.forEachChild(node, visit);
};
visit(source);
