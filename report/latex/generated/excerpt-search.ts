/**
 * Whether `void` may be passed to a type parameter: either `void` is
 * meaningful for it, or `allow` allows what it's a type parameter of, or
 * it is passed on to a type parameter that `void` may be passed to.
 */
function typeParameterAcceptsVoid(typeParameter: ts.Symbol): boolean {
  const cached = typeParametersAcceptingVoid.get(typeParameter);
  if (cached != null) {
    return cached;
  }

  // Type parameters may be passed on to each other in cycles, so this
  // searches every type parameter reachable from `typeParameter`, and
  // only concludes `false` once `void` is meaningful for none of them.
  // Each reachable type parameter maps to the one that passes it on.
  const passedFrom = new Map<ts.Symbol, ts.Symbol | undefined>([
    [typeParameter, undefined],
  ]);
  const queue = [typeParameter];

  for (const current of queue) {
    const uses = getUses(current);

    if (
      typeParametersAcceptingVoid.get(current) ||
      isVoidMeaningful(uses) ||
      isAllowedTypeParameter(current)
    ) {
      // Every type parameter on the way from `typeParameter` to `current`
      // passes `void` on to it, so they all accept `void`.
      for (
        let accepting: ts.Symbol | undefined = current;
        accepting;
        accepting = passedFrom.get(accepting)
      ) {
        typeParametersAcceptingVoid.set(accepting, true);
      }
      return true;
    }

    for (const passedTo of uses.passedTo) {
      if (
        passedTo &&
        !passedFrom.has(passedTo) &&
        typeParametersAcceptingVoid.get(passedTo) !== false
      ) {
        passedFrom.set(passedTo, current);
        queue.push(passedTo);
      }
    }
  }

  for (const current of passedFrom.keys()) {
    typeParametersAcceptingVoid.set(current, false);
  }
  return false;
}
