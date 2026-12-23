// Scenario families for the scaling experiments (report Chapter 10):
// E nesting depth, F type-parameter graph shape and size, G declarations
// shared by many files, H files per program, K rule options.
import type { Scenario } from './scenarios.mts';

const range = (n: number): number[] => Array.from({ length: n }, (_, i) => i);

/** E: 100 aliases nesting T in `depth` levels of type arguments, each used with `void`. */
export function depthScenario(depth: number): Scenario {
  const nest = (inner: string) => range(depth).reduce(acc => `Box<${acc}>`, inner);
  return {
    name: `depth-${depth}`,
    description: `100 aliases nesting T in ${depth} levels of Box<...>, each instantiated with void (all reported)`,
    files: {
      'main.ts':
        'type Box<T> = { value: T };\n' +
        range(100).map(i => `type N${i}<T> = ${nest('T')};\ntype UseN${i} = N${i}<void>;`).join('\n'),
    },
  };
}

/** F1: a forwarding chain of n aliases ending in a property (negative) or a return (positive). */
export function chainScenario(n: number, positive: boolean): Scenario {
  const last = positive ? `type C${n - 1}<T> = { get(): T };` : `type C${n - 1}<T> = { value: T };`;
  return {
    name: `chain-${positive ? 'positive' : 'negative'}-${n}`,
    description: `a chain of ${n} aliases forwarding T, ending in ${positive ? 'a return type' : 'a property'}; one void use per alias`,
    files: {
      'main.ts':
        range(n - 1).map(i => `type C${i}<T> = { next: C${i + 1}<T> };`).join('\n') +
        `\n${last}\n` +
        range(n).map(i => `type UseC${i} = C${i}<void>;`).join('\n'),
    },
  };
}

/** F2: one cycle of n aliases (no meaningful use), with a void use of every alias. */
export function cycleScenario(n: number): Scenario {
  return {
    name: `cycle-${n}`,
    description: `one cycle of ${n} aliases forwarding T, no meaningful use; one void use per alias (all reported)`,
    files: {
      'main.ts':
        range(n).map(i => `type K${i}<T> = { next: K${(i + 1) % n}<T>; value: T };`).join('\n') +
        '\n' +
        range(n).map(i => `type UseK${i} = K${i}<void>;`).join('\n'),
    },
  };
}

/**
 * F3: n start aliases S_i, each passing T to a shared hub H, which passes it to
 * n dead ends D_j, and to a private two-step path ending in a return type.
 * Every S_i accepts void, but the breadth-first search from each S_i visits
 * the hub's dead ends before it reaches its own path, and only the path is
 * cached, so the searches together visit about n^2 type parameters.
 */
export function hubScenario(n: number): Scenario {
  return {
    name: `hub-${n}`,
    description: `${n} aliases sharing a hub with ${n} dead ends, each with its own path to a return type (none reported)`,
    files: {
      'main.ts': [
        'type Z<T> = () => T;',
        `type H<T> = { ${range(n).map(j => `d${j}: D${j}<T>;`).join(' ')} };`,
        ...range(n).map(j => `type D${j}<T> = { value: T };`),
        ...range(n).flatMap(i => [
          `type P${i}b<T> = { next: Z<T> };`,
          `type P${i}a<T> = { next: P${i}b<T> };`,
          `type S${i}<T> = { hub: H<T>; path: P${i}a<T> };`,
          `type UseS${i} = S${i}<void>;`,
        ]),
      ].join('\n'),
    },
  };
}

/** The 50 declarations that G and H share: half use T meaningfully. */
function sharedDeclarations(): string {
  return range(50)
    .map(i =>
      i % 2
        ? `export interface Data${i}<T> { value: T; next?: Data${i}<T> }`
        : `export interface Source${i}<T> { read(): Promise<T>; subscribe(listener: (value: T) => void, label: string): () => void }`,
    )
    .join('\n');
}

function sharedUser(file: number): string {
  return (
    `import type { ${range(50).map(i => (i % 2 ? `Data${i}` : `Source${i}`)).join(', ')} } from './shared';\n` +
    range(50).map(i => `export type U${file}_${i} = ${i % 2 ? `Data${i}` : `Source${i}`}<void>;`).join('\n')
  );
}

/** G: k files each instantiating the same 50 shared declarations with void. */
export function sharedScenario(k: number): Scenario {
  return {
    name: `shared-${k}`,
    description: `${k} files, each instantiating the same 50 declarations of a shared file with void (25 reported per file)`,
    files: Object.fromEntries([['shared.ts', sharedDeclarations()], ...range(k).map(i => [`user${i}.ts`, sharedUser(i)])]),
  };
}

/**
 * H: 64 user files of G's kind, linted either all in one program (the rule's
 * caches are shared) or each in a program of its own (nothing is shared).
 */
export function filesPerProgramScenario(separate: boolean): Scenario & { programPerFile: boolean } {
  return {
    ...sharedScenario(64),
    description: `64 files of shared-64, ${separate ? 'each in a program of its own' : 'all in one program'}`,
    name: `files-64-${separate ? 'separate-programs' : 'one-program'}`,
    programPerFile: separate,
  };
}

/** K: a mixed scenario for comparing rule options. */
export function optionsScenario(): Scenario {
  const declarations = range(40).map(i =>
    [
      `interface Mutation${i}<T> { mutate(variables: T, options: { retry: number }): void }`,
      `type Getter${i}<T> = () => T;`,
      `type Handler${i}<T> = (this: T) => string;`,
    ].join('\n'),
  );
  const uses = range(40).map(i => `type M${i} = Mutation${i}<void>;\ntype G${i} = Getter${i}<void>;\ntype H${i} = Handler${i}<void>;\ntype P${i} = Promise<void>;`);
  return {
    name: 'options',
    description: '40 each of Mutation<void> (not meaningful), Getter<void> (return), Handler<void> (this parameter) and Promise<void>',
    files: { 'main.ts': [...declarations, ...uses].join('\n') },
  };
}

/** Option presets for K. */
export const optionPresets: Record<string, object | undefined> = {
  default: undefined,
  'allow-1-name': { allow: ['Mutation0'] },
  'allow-40-names': { allow: range(40).map(i => `Mutation${i}`) },
  'allow-40-file': { allow: range(40).map(i => ({ from: 'file', name: `Mutation${i}` })) },
  'allow-lib-promise': { allow: [{ from: 'lib', name: 'Promise' }] },
  'this-parameter': { allowAsThisParameter: true },
  'deprecated-false': { allowInGenericTypeArguments: false },
  'deprecated-list': { allowInGenericTypeArguments: ['Promise'] },
};
