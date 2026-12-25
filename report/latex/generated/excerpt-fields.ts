// A field initialized with a function, such as
// `get = (): T => this.value`, is used as a method is. The types of
// other initializers are inferred. Mapped type keys aren't uses.
if (ts.isPropertyDeclaration(node) && node.initializer) {
  if (
    ts.isArrowFunction(node.initializer) ||
    ts.isFunctionExpression(node.initializer)
  ) {
    return visitSignature(node.initializer);
  }
  if (mayUseTypeParameter(node.initializer)) {
    inferredTypes.push(node);
  }
}
return false;
