interface ProgramCaches {
  /** Whether type parameters accept `void`, by the rule's options. */
  readonly acceptingVoid: Map<string, Map<ts.Symbol, boolean>>;
  /** How type parameters are used, which doesn't depend on the options. */
  readonly uses: Map<ts.Symbol, TypeParameterUses>;
}

/**
 * The files of a program share what the rule finds out about its type
 * parameters. A program doesn't change: a new one replaces it when files
 * change, and its caches go with it.
 */
const cachesByProgram = new WeakMap<ts.Program, ProgramCaches>();

function getProgramCaches(
  program: ts.Program,
  optionsKey: string,
): {
  acceptingVoid: Map<ts.Symbol, boolean>;
  uses: Map<ts.Symbol, TypeParameterUses>;
} {
  const caches = getOrCreate(cachesByProgram, program, (): ProgramCaches => ({
    acceptingVoid: new Map(),
    uses: new Map(),
  }));

  return {
    acceptingVoid: getOrCreate(
      caches.acceptingVoid,
      optionsKey,
      () => new Map<ts.Symbol, boolean>(),
    ),
    uses: caches.uses,
  };
}
