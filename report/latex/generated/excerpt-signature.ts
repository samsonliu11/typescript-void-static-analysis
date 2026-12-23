function visitSignature(node: ts.SignatureDeclaration): boolean {
  const returnType = getReturnTypeNode(node);
  if (returnType) {
    if (visit(returnType, 'return')) {
      return true;
    }
  } else if (hasInferredReturnType(node)) {
    inferredReturnTypes.push(node);
  }

  const lastRequiredParameter = getLastRequiredParameter(node);
  for (const parameter of node.parameters) {
    const type = parameter.type ?? getJSDocType(parameter);
    if (!type) {
      continue;
    }

    if (isThisParameter(parameter) && isTypeParameter(type)) {
      thisParameter = true;
      continue;
    }

    if (
      visit(type, parameter === lastRequiredParameter ? 'parameter' : 'other')
    ) {
      return true;
    }
  }

  return node.typeParameters?.some(child => visit(child, 'other')) ?? false;
}
