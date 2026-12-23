// Instantiating a generic type can make new types without end, which
// `visited` can't tell apart: the property types of
// `{ inner: ReturnType<typeof nest<[X]>> }` for `nest<X>`, for one. Past
// a number of types from one declaration, how the others use the type
// parameter is unknown, as it is for a type parameter that can't be
// resolved. Counting types, not how deeply they are nested, gives the same
// result whatever order they are visited in.
const declaration = type.getSymbol() ?? type;
let types = expanded.get(declaration);
if (!types) {
  types = new Set();
  expanded.set(declaration, types);
}
if (types.size === expansionsPerDeclaration && !types.has(type)) {
  passedTo.add(undefined);
  return;
}
types.add(type);
