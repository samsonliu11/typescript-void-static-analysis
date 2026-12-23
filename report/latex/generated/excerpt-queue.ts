/**
 * Looks for the type parameter in the return type the checker inferred for a
 * function, the way `visit` does in a type node. The types to visit wait in a
 * queue, as they can be nested deeper than recursion can go.
 */
function visitInferredReturnType(node: ts.SignatureDeclaration): boolean {
  const queue: [ts.Type, Position][] = [];
  // The checker reuses types such as `T | null`, which can be used in a
  // parameter and in a return type alike, so each position is visited.
  const visited = new Map<ts.Type, Set<Position>>();

  function enqueue(type: ts.Type, position: Position): void {
    let positions = visited.get(type);
    if (!positions) {
      positions = new Set();
      visited.set(type, positions);
    }
    if (!positions.has(position)) {
      positions.add(position);
      queue.push([type, position]);
    }
  }

  const signature = checker.getSignatureFromDeclaration(node);
  if (signature) {
    enqueue(checker.getReturnTypeOfSignature(signature), 'return');
  }

  for (const [type, position] of queue) {
    if (type !== typeParameterType) {
      visitNestedTypes(type, position, enqueue);
    } else if (use(position)) {
      return true;
    }
  }
  return false;
}
