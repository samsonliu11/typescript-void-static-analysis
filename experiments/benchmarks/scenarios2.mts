// Stress scenarios added for the v1.2.0+ analysis: long cycles, deep nesting
// of type arguments, forwarding across files, inferred return types and
// trailing parameters.
import type { Scenario } from './scenarios.mts';

const range = (n: number): number[] => Array.from({ length: n }, (_, i) => i);

export function getStressScenarios(): Scenario[] {
  return [
    {
      name: 'long-cycles',
      description:
        '10 cycles of 50 aliases with two type parameters swapped at each step; `void` at every alias (all reported)',
      files: {
        'main.ts': range(10)
          .map(c =>
            range(50)
              .map(
                i =>
                  `type K${c}_${i}<A, B> = { next: K${c}_${(i + 1) % 50}<B, A>; first: Set<A> };\ntype UseK${c}_${i} = K${c}_${i}<void, void>;`,
              )
              .join('\n'),
          )
          .join('\n'),
      },
    },
    {
      name: 'deep-nesting',
      description:
        '200 aliases nesting type arguments 8 levels deep around T, ending in a property; `void` for each (all reported)',
      files: {
        'main.ts':
          'type Box<T> = { value: T };\n' +
          range(200)
            .map(
              i =>
                `type N${i}<T> = Box<Box<Box<Box<Box<Box<Box<Box<T | null>>>>>>>>;\ntype UseN${i} = N${i}<void>;`,
            )
            .join('\n'),
      },
    },
    {
      name: 'cross-file-forwarding',
      description:
        '80 files forwarding `void` through the same 100-alias chain in a shared file (program-wide reuse)',
      files: Object.fromEntries([
        [
          'chain.ts',
          range(99)
            .map(i => `export type F${i}<T> = { next: F${i + 1}<T> };`)
            .join('\n') + '\nexport type F99<T> = { value: T };',
        ],
        ...range(80).map(i => [
          `user${i}.ts`,
          `import type { F0, F50 } from './chain';\nexport type A${i} = F0<void>;\nexport type B${i} = F50<void>;\nexport type P${i} = Promise<void>;\nexport type M${i} = Map<string, void>;`,
        ]),
      ]),
    },
    {
      name: 'inferred-returns',
      description:
        '300 generic functions with inferred return types (objects, closures, arrays), called with `void`',
      files: {
        'main.ts': range(300)
          .map(
            i =>
              `function make${i}<T>(value: T, label: string) {\n  return { label, read: () => value, all: [value] };\n}\nmake${i}<void>(undefined, 'x');`,
          )
          .join('\n'),
      },
    },
    {
      name: 'trailing-with-bodies',
      description:
        '300 generic functions with bodies and inferred return types that use T as the last required parameter, called with `void`',
      files: {
        'main.ts': range(300)
          .map(
            i =>
              `function apply${i}<T>(value: T) {\n  const parts = [String(value), 'x', '${i}'];\n  return parts.map(part => part.toUpperCase()).filter(part => part.length > 0).join(',');\n}\napply${i}<void>(undefined);`,
          )
          .join('\n'),
      },
    },
    {
      name: 'trailing-parameters',
      description:
        '300 call signatures using T as the last required parameter (valid) or before another one (reported)',
      files: {
        'main.ts': range(300)
          .map(i =>
            i % 2
              ? `declare function emit${i}<T>(name: string, value: T, options?: { once: boolean }): void;\nemit${i}<void>('x');`
              : `declare function pair${i}<T>(value: T, name: string): void;\npair${i}<void>(undefined, 'x');`,
          )
          .join('\n'),
      },
    },
  ];
}
