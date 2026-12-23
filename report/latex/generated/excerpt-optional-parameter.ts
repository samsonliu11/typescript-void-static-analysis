/**
 * Gets the parameter after which every parameter may be left out. Callers may
 * leave it out too when its type is `void`, other than a setter's.
 */
function getLastRequiredParameter(
  node: ts.SignatureDeclaration,
): ts.ParameterDeclaration | undefined {
  if (ts.isSetAccessorDeclaration(node)) {
    return undefined;
  }

  return node.parameters[
    findLastIndex(
      node.parameters,
      parameter =>
        !isThisParameter(parameter) && !isOptionalParameter(parameter),
    )
  ];
}

/** Whether callers may leave out a parameter whatever its type is. */
function isOptionalParameter(node: ts.ParameterDeclaration): boolean {
  return (
    node.questionToken != null ||
    node.initializer != null ||
    node.dotDotDotToken != null ||
    (isInJavaScriptFile(node) &&
      ts.getJSDocParameterTags(node).some(isOptionalJSDocParameterTag))
  );
}
