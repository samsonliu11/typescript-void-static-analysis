function visitType(
  type: ts.Type,
  position: Position,
  visited: Set<ts.Type>,
): boolean {
  if (type === typeParameterType) {
    return use(position);
  }

  if (visited.has(type)) {
    return false;
  }
  visited.add(type);

  const nested = position === 'return' ? 'return' : 'other';

  if (tsutils.isUnionType(type)) {
    return type.types.some(part => visitType(part, position, visited));
  }

  if (tsutils.isIntersectionType(type)) {
    return type.types.some(part =>
      visitType(part, inIntersection(position), visited),
    );
  }
