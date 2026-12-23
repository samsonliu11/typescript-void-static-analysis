// Generates synthetic benchmark inputs. Each scenario is a list of files
// (name -> source text); every file is linted.

export interface Scenario {
  name: string;
  description: string;
  files: Record<string, string>;
}

const range = (n: number): number[] => Array.from({ length: n }, (_, i) => i);

export function getScenarios(): Scenario[] {
  return [
    {
      name: 'no-void',
      description: '400 generic interfaces/functions, no `void` anywhere',
      files: {
        'main.ts': range(400)
          .map(
            i => `
interface Box${i}<T> { value: T; map<U>(fn: (value: T) => U): Box${i}<U>; }
declare function make${i}<T>(value: T): Box${i}<T>;
const box${i}: Box${i}<string> = make${i}<string>('x');`,
          )
          .join('\n'),
      },
    },
    {
      name: 'return-voids',
      description:
        '1200 `void` return types (functions, methods, function types), no type arguments',
      files: {
        'main.ts': range(400)
          .map(
            i => `
function f${i}(): void {}
interface I${i} { m(): void; cb: (x: number) => void; }`,
          )
          .join('\n'),
      },
    },
    {
      name: 'repeated-instantiation',
      description: '2000 × `Callback<void>` of one alias (cache hits)',
      files: {
        'main.ts':
          'type Callback<T> = () => T;\n' +
          range(2000)
            .map(i => `type A${i} = Callback<void>;`)
            .join('\n'),
      },
    },
    {
      name: 'distinct-generics',
      description:
        '600 distinct aliases each instantiated with `void` once (half valid, half reported)',
      files: {
        'main.ts': range(600)
          .map(i =>
            i % 2 === 0
              ? `type G${i}<T> = { get(): T; set(value: T): void };\ntype U${i} = G${i}<void>;`
              : `type G${i}<T> = { value: T; other: string };\ntype U${i} = G${i}<void>;`,
          )
          .join('\n'),
      },
    },
    {
      name: 'deep-chain-positive',
      description:
        'chain of 500 forwarding aliases ending in `() => T`; `void` at 50 chain positions',
      files: {
        'main.ts':
          range(499)
            .map(i => `type C${i}<T> = { next: C${i + 1}<T> };`)
            .join('\n') +
          '\ntype C499<T> = () => T;\n' +
          range(50)
            .map(i => `type Use${i} = C${i * 10}<void>;`)
            .join('\n'),
      },
    },
    {
      name: 'deep-chain-negative',
      description:
        'chain of 500 forwarding aliases ending in `{ value: T }`; `void` at 50 chain positions (all reported)',
      files: {
        'main.ts':
          range(499)
            .map(i => `type C${i}<T> = { next: C${i + 1}<T> };`)
            .join('\n') +
          '\ntype C499<T> = { value: T };\n' +
          range(50)
            .map(i => `type Use${i} = C${i * 10}<void>;`)
            .join('\n'),
      },
    },
    {
      name: 'mutual-recursion',
      description:
        '300 mutually recursive alias pairs without a return type use (cycles, all reported)',
      files: {
        'main.ts': range(300)
          .map(
            i => `
type L${i}<T> = { right: R${i}<T>; value: T };
type R${i}<T> = { left: L${i}<T> };
type UseL${i} = L${i}<void>;
type UseR${i} = R${i}<void>;`,
          )
          .join('\n'),
      },
    },
    {
      name: 'large-merged-interface',
      description:
        'interface merged across 50 declarations × 40 members, T only in a parameter; 200 uses',
      files: {
        'main.ts':
          range(50)
            .map(
              d =>
                `interface Big<T> {\n${range(40)
                  .map(m => `  m${d}_${m}(value: T, other: string): number;`)
                  .join('\n')}\n}`,
            )
            .join('\n') +
          '\n' +
          range(200)
            .map(i => `type UseBig${i} = Big<void>;`)
            .join('\n'),
      },
    },
    {
      name: 'calls',
      description:
        '1000 calls with `void` type arguments to 10 generic functions (signature resolution)',
      files: {
        'main.ts':
          range(10)
            .map(
              f =>
                `declare function use${f}<S>(initial?: S): [S, (value: S) => void];`,
            )
            .join('\n') +
          '\n' +
          range(1000)
            .map(i => `const r${i} = use${i % 10}<void>();`)
            .join('\n'),
      },
    },
    {
      name: 'lib-types',
      description:
        '1600 lib instantiations: Promise/PromiseLike/Map/Set/Array/ReadonlyArray/Generator/Record with `void`',
      files: {
        'main.ts': range(200)
          .map(
            i => `
type P${i} = Promise<void>;
type PL${i} = PromiseLike<void>;
type M${i} = Map<string, void>;
type S${i} = Set<void>;
type A${i} = Array<void>;
type RA${i} = ReadonlyArray<void>;
type G${i} = Generator<number, void, unknown>;
type Rec${i} = Record<string, void>;`,
          )
          .join('\n'),
      },
    },
    {
      name: 'multi-file',
      description:
        '60 files sharing one declaration file; each uses Promise/Map/Shared/Callback with `void` (per-file cache)',
      files: Object.fromEntries([
        [
          'shared.ts',
          'export type Callback<T> = () => T;\nexport interface Shared<T> { get(): T; set(value: T): void }\nexport type Holder<T> = { value: T };',
        ],
        ...range(60).map(i => [
          `file${i}.ts`,
          `import type { Callback, Holder, Shared } from './shared';
export type P${i} = Promise<void>;
export type M${i} = Map<string, void>;
export type S${i} = Shared<void>;
export type C${i} = Callback<void>;
export type H${i} = Holder<void>;
export async function run${i}(): Promise<void> {}`,
        ]),
      ]),
    },
  ];
}
