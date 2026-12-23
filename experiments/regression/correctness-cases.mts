// Correctness cases for no-invalid-void-type (report Chapter 11).
//
// `expect` is the number of reports the reference semantics R of Section 5.2
// prescribes with type information, or 'ambiguous' where R does not settle
// the case. `mode` says what applies without type information: for
// 'type-argument' cases, the documented behavior of the type-aware rule is to
// report nothing without type information; 'syntax' and 'deprecated' cases
// do not depend on type information.
//
// A `probe` is compiled by TypeScript twice, with `$T` replaced by `void` and
// by `undefined`. It shows, for the R criterion named in `basis`, whether
// `void` changes what TypeScript accepts.

export type Basis =
  | 'R1 return'
  | 'R2 element'
  | 'R3 omissible parameter'
  | 'R4 forwarded'
  | 'R5 allow'
  | 'R5 this'
  | 'R6 no meaningful use'
  | 'R7 unchanged syntactic check'
  | 'R8 deprecated option'
  | 'undetermined';

export interface Case {
  id: string;
  category: string;
  title: string;
  code: string;
  expect: 0 | 1 | 'ambiguous';
  basis: Basis;
  mode: 'type-argument' | 'syntax' | 'deprecated';
  options?: object;
  /** Other in-memory files, by name relative to the case's directory. */
  files?: Record<string, string>;
  /** File name of `code`, for JavaScript cases. */
  fileName?: string;
  probe?: string;
  note?: string;
}

export const cases: Case[] = [
  // A. Return positions
  { id: 'A1', category: 'A return', title: 'function type returning T (spec example)', code: 'type Callback<T> = () => T;\ntype A = Callback<void>;', expect: 0, basis: 'R1 return', mode: 'type-argument', probe: 'type Callback<T> = () => T;\nconst probe: Callback<$T> = () => 42;' },
  { id: 'A2', category: 'A return', title: 'method returning T', code: 'interface Factory<T> {\n  create(): T;\n}\ntype A = Factory<void>;', expect: 0, basis: 'R1 return', mode: 'type-argument' },
  { id: 'A3', category: 'A return', title: 'Promise<void>', code: 'type A = Promise<void>;', expect: 0, basis: 'R1 return', mode: 'type-argument' },
  { id: 'A4', category: 'A return', title: 'T nested in a return type', code: 'type Async<T> = () => Promise<T>;\ntype A = Async<void>;', expect: 0, basis: 'R1 return', mode: 'type-argument' },
  { id: 'A5', category: 'A return', title: 'Generator TReturn', code: 'type A = Generator<number, void, unknown>;', expect: 0, basis: 'R1 return', mode: 'type-argument' },
  { id: 'A6', category: 'A return', title: 'construct signature returning T', code: 'type Ctor<T> = new () => T;\ntype A = Ctor<void>;', expect: 0, basis: 'R1 return', mode: 'type-argument' },
  { id: 'A7', category: 'A return', title: 'inferred return type', code: 'function createGetter<T>(value: T) {\n  return () => value;\n}\ncreateGetter<void>(undefined);', expect: 0, basis: 'R1 return', mode: 'type-argument' },
  { id: 'A8', category: 'A return', title: 'conditional type whose void branch is a return', code: 'type Cond<T> = T extends string ? T : () => T;\ntype A = Cond<void>;', expect: 0, basis: 'R1 return', mode: 'type-argument' },
  { id: 'A9', category: 'A return', title: 'call returning T (#7227)', code: 'declare function logAndReturn<T>(value: T): T;\nlogAndReturn<void>(undefined);', expect: 0, basis: 'R1 return', mode: 'type-argument' },
  { id: 'A10', category: 'A return', title: 'call of mx<T>(): T (#7227)', code: 'declare function mx<T>(): T;\nmx<void>();', expect: 0, basis: 'R1 return', mode: 'type-argument' },
  { id: 'A11', category: 'A return', title: 'new Promise<void>', code: 'const p = new Promise<void>(resolve => resolve());', expect: 0, basis: 'R1 return', mode: 'type-argument' },
  { id: 'A12', category: 'A return', title: 'Promise.withResolvers<void>()', code: 'const r = Promise.withResolvers<void>();', expect: 0, basis: 'R1 return', mode: 'type-argument' },
  { id: 'A13', category: 'A return', title: 'PromiseLike<void>', code: 'type A = PromiseLike<void>;', expect: 0, basis: 'R4 forwarded', mode: 'type-argument', note: 'T is the default of then()\'s TResult1, which is returned' },
  { id: 'A14', category: 'A return', title: 'Iterable<void>', code: 'type A = Iterable<void>;', expect: 0, basis: 'R1 return', mode: 'type-argument' },

  // B. Data positions
  { id: 'B1', category: 'B data', title: 'property of type T (spec example)', code: 'type Container<T> = { value: T };\ntype B = Container<void>;', expect: 1, basis: 'R6 no meaningful use', mode: 'type-argument', probe: 'type Container<T> = { value: T };\nconst probe: Container<$T> = { value: undefined };' },
  { id: 'B2', category: 'B data', title: 'index signature of type T', code: 'type Dict<T> = { [key: string]: T };\ntype B = Dict<void>;', expect: 1, basis: 'R6 no meaningful use', mode: 'type-argument' },
  { id: 'B3', category: 'B data', title: 'class property of type T', code: 'class Box<T> {\n  value!: T;\n}\ntype B = Box<void>;', expect: 1, basis: 'R6 no meaningful use', mode: 'type-argument' },
  { id: 'B4', category: 'B data', title: 'Record<string, void>', code: 'type B = Record<string, void>;', expect: 1, basis: 'R6 no meaningful use', mode: 'type-argument', note: 'mapped type value' },
  { id: 'B5', category: 'B data', title: 'keyof T only', code: 'type Keys<T> = { keys: keyof T };\ntype B = Keys<void>;', expect: 1, basis: 'R6 no meaningful use', mode: 'type-argument' },
  { id: 'B6', category: 'B data', title: 'unused type parameter', code: 'type Unused<T> = { value: string };\ntype B = Unused<void>;', expect: 1, basis: 'R6 no meaningful use', mode: 'type-argument' },
  { id: 'B7', category: 'B data', title: 'intersection parameter T & object', code: 'type H<T> = (value: T & object) => string;\ntype B = H<void>;', expect: 1, basis: 'R6 no meaningful use', mode: 'type-argument', probe: 'type H<T> = (value: T & object) => string;\ndeclare const h: H<$T>;\nh();' },
  { id: 'B8', category: 'B data', title: 'conditional type whose void branch is data', code: 'type Cond<T> = T extends string ? () => T : { value: T };\ntype B = Cond<void>;', expect: 1, basis: 'R6 no meaningful use', mode: 'type-argument' },
  { id: 'B9', category: 'B data', title: 'conditional type whose void branch is T itself', code: 'type Cond<T> = T extends string ? () => T : T;\ntype B = Cond<void>;', expect: 1, basis: 'R6 no meaningful use', mode: 'type-argument' },
  { id: 'B10', category: 'B data', title: 'type parameter used only in a constraint', code: 'type Narrow<T> = <U extends T>(value: U) => string;\ntype B = Narrow<void>;', expect: 1, basis: 'R6 no meaningful use', mode: 'type-argument' },

  // C. Parameter positions
  { id: 'C1', category: 'C parameter', title: 'last required parameter', code: 'type H<T> = (value: T) => string;\ntype C = H<void>;', expect: 0, basis: 'R3 omissible parameter', mode: 'type-argument', probe: 'type H<T> = (value: T) => string;\ndeclare const h: H<$T>;\nh();' },
  { id: 'C2', category: 'C parameter', title: 'parameter followed by a required one', code: 'type H<T> = (value: T, label: string) => string;\ntype C = H<void>;', expect: 1, basis: 'R6 no meaningful use', mode: 'type-argument', probe: "type H<T> = (value: T, label: string) => string;\ndeclare const h: H<$T>;\nh('label');" },
  { id: 'C3', category: 'C parameter', title: 'optional parameter', code: 'type H<T> = (value?: T) => string;\ntype C = H<void>;', expect: 1, basis: 'R6 no meaningful use', mode: 'type-argument', probe: 'type H<T> = (value?: T) => string;\ndeclare const h: H<$T>;\nh();', note: 'already omissible, so void changes nothing' },
  { id: 'C4', category: 'C parameter', title: 'direct call: parameter followed by one with a default', code: 'function retry<T>(value: T, attempts = 3) {}\nretry<void>(undefined);', expect: 1, basis: 'R6 no meaningful use', note: 'explicit type argument of a direct call: TypeScript checks arity before instantiating (Section 11.5)', mode: 'type-argument', probe: 'function retry<T>(value: T, attempts = 3) {}\nretry<$T>();' },
  { id: 'C5', category: 'C parameter', title: 'direct call: parameter followed by a rest array (upstream PR test)', code: 'declare function spread<T>(value: T, ...rest: string[]): void;\nspread<void>();', expect: 1, basis: 'R6 no meaningful use', note: 'the call itself fails to compile (TS2555)', mode: 'type-argument', probe: 'declare function spread<T>(value: T, ...rest: string[]): void;\nspread<$T>();' },
  { id: 'C6', category: 'C parameter', title: 'parameter followed by a required tuple rest (Section 11.3)', code: 'type Handler<T> = (value: T, ...args: [label: string]) => void;\ntype Result = Handler<void>;', expect: 1, basis: 'R6 no meaningful use', mode: 'type-argument', probe: 'type Handler<T> = (value: T, ...args: [label: string]) => void;\ndeclare const h: Handler<$T>;\nh();' },
  { id: 'C7', category: 'C parameter', title: 'parameter followed by an optional tuple rest', code: 'type Handler<T> = (value: T, ...args: [label?: string]) => void;\ntype Result = Handler<void>;', expect: 0, basis: 'R3 omissible parameter', mode: 'type-argument', probe: 'type Handler<T> = (value: T, ...args: [label?: string]) => void;\ndeclare const h: Handler<$T>;\nh();' },
  { id: 'C8', category: 'C parameter', title: 'parameter followed by a generic rest defaulting to a required tuple', code: 'type Handler<T, A extends unknown[] = [label: string]> = (\n  value: T,\n  ...args: A\n) => void;\ntype Result = Handler<void>;', expect: 1, basis: 'R6 no meaningful use', mode: 'type-argument', probe: 'type Handler<T, A extends unknown[] = [label: string]> = (value: T, ...args: A) => void;\ndeclare const h: Handler<$T>;\nh();' },
  { id: 'C9', category: 'C parameter', title: 'T as the only element of a rest tuple', code: 'type Handler<T> = (...args: [value: T]) => void;\ntype Result = Handler<void>;', expect: 0, basis: 'R3 omissible parameter', mode: 'type-argument', probe: 'type Handler<T> = (...args: [value: T]) => void;\ndeclare const h: Handler<$T>;\nh();' },
  { id: 'C10', category: 'C parameter', title: 'T as a non-final element of a rest tuple', code: 'type Handler<T> = (...args: [value: T, label: string]) => void;\ntype Result = Handler<void>;', expect: 'ambiguous', basis: 'undetermined', mode: 'type-argument', probe: "type Handler<T> = (...args: [value: T, label: string]) => void;\ndeclare const h: Handler<$T>;\nh('label');", note: 'R2 (tuple element) and R3 (parameter) disagree for a rest tuple' },
  { id: 'C11', category: 'C parameter', title: 'setter parameter', code: 'interface Settable<T> {\n  set value(next: T);\n}\ntype C = Settable<void>;', expect: 1, basis: 'R6 no meaningful use', mode: 'type-argument' },
  { id: 'C12', category: 'C parameter', title: 'direct call: union with PromiseLike as the last parameter', code: 'declare function settle<T>(value: T | PromiseLike<T>): void;\nsettle<void>();', expect: 0, basis: 'R4 forwarded', note: 'T is also passed to PromiseLike<T>, whose T is returned (R4), although the call itself fails to compile (TS2554)', mode: 'type-argument', probe: 'declare function settle<T>(value: T | PromiseLike<T>): void;\nsettle<$T>();' },
  { id: 'C13', category: 'C parameter', title: 'Node-style callback with an optional result', code: 'type Callback<T> = (error: Error | null, result?: T) => void;\ntype C = Callback<void>;', expect: 1, basis: 'R6 no meaningful use', mode: 'type-argument', probe: 'type Callback<T> = (error: Error | null, result?: T) => void;\ndeclare const cb: Callback<$T>;\ncb(null);' },
  { id: 'C14', category: 'C parameter', title: 'TanStack-like default TVariables = void (#8113)', code: 'declare function useMutation<TData, TError, TVariables = void>(): {\n  mutate(variables: TVariables, options?: { onSuccess?: () => void }): void;\n};\nuseMutation<string, Error>().mutate();', expect: 0, basis: 'R3 omissible parameter', mode: 'type-argument' },
  { id: 'C15', category: 'C parameter', title: 'direct construction: constructor parameter property', code: 'class Box<T> {\n  constructor(public value: T) {}\n}\nconst box = new Box<void>(undefined);', expect: 1, basis: 'R6 no meaningful use', note: 'the value property is data; the constructor argument cannot be left out', mode: 'type-argument', probe: 'class Box<T> {\n  constructor(public value: T) {}\n}\nnew Box<$T>();' },
  { id: 'C18', category: 'C parameter', title: 'instantiation expression of the same declaration as C5', code: 'declare function spread<T>(value: T, ...rest: string[]): void;\nconst spreadVoid = spread<void>;\nspreadVoid();', expect: 0, basis: 'R3 omissible parameter', mode: 'type-argument', probe: 'declare function spread<T>(value: T, ...rest: string[]): void;\nconst spreadVoid = spread<$T>;\nspreadVoid();' },
  { id: 'C19', category: 'C parameter', title: 'documentation example resolve<void>() (v2.0.0 docs, Correct tab)', code: 'declare function resolve<T>(value: T, options?: { delay: number }): void;\nresolve<void>();', expect: 1, basis: 'R6 no meaningful use', mode: 'type-argument', probe: 'declare function resolve<T>(value: T, options?: { delay: number }): void;\nresolve<$T>();', note: 'the documented example fails to compile (TS2554)' },
  { id: 'C16', category: 'C parameter', title: 'call where T is followed by a required parameter', code: "declare function log<T>(value: T, label: string): string;\nlog<void>(undefined, 'label');", expect: 1, basis: 'R6 no meaningful use', mode: 'type-argument' },
  { id: 'C17', category: 'C parameter', title: 'Set<void> (add(value: T) is the last parameter)', code: 'type C = Set<void>;', expect: 0, basis: 'R3 omissible parameter', mode: 'type-argument', probe: 'declare const s: Set<$T>;\ns.add();' },

  // D. Arrays and tuples
  { id: 'D1', category: 'D element', title: 'void[]', code: 'type D = void[];', expect: 0, basis: 'R2 element', mode: 'syntax', note: 'documented as valid; not a type argument' },
  { id: 'D2', category: 'D element', title: '[void, void]', code: 'type D = [void, void];', expect: 0, basis: 'R2 element', mode: 'syntax' },
  { id: 'D3', category: 'D element', title: 'Promise<void[]> (#8113)', code: 'declare const promises: Promise<void>[];\nconst all: Promise<void[]> = Promise.all(promises);', expect: 0, basis: 'R2 element', mode: 'type-argument' },
  { id: 'D4', category: 'D element', title: 'Promise<[void, void]> (#8113)', code: 'declare const p1: Promise<void>;\ndeclare const p2: Promise<void>;\nconst both: Promise<[void, void]> = Promise.all([p1, p2]);', expect: 0, basis: 'R2 element', mode: 'type-argument' },
  { id: 'D5', category: 'D element', title: 'T as an array element', code: 'type List<T> = { items: T[] };\ntype D = List<void>;', expect: 0, basis: 'R2 element', mode: 'type-argument' },
  { id: 'D6', category: 'D element', title: 'readonly void[]', code: 'type D = readonly void[];', expect: 0, basis: 'R2 element', mode: 'syntax' },
  { id: 'D7', category: 'D element', title: 'Array<void>', code: 'type D = Array<void>;', expect: 0, basis: 'R1 return', mode: 'type-argument' },
  { id: 'D8', category: 'D element', title: 'Map<string, void> (#7227)', code: 'const voidMap: Map<string, void> = new Map<string, void>();', expect: 0, basis: 'R1 return', mode: 'type-argument', note: 'two type arguments, both V of get(): V | undefined' },

  // E. Unions
  { id: 'E1', category: 'E union', title: 'Promise<void | null> (#8113)', code: 'type E = () => Promise<void | null>;', expect: 1, basis: 'R7 unchanged syntactic check', mode: 'syntax', note: 'union constituent, reported by upstream too' },
  { id: 'E2', category: 'E union', title: 'string | void', code: 'type E = string | void;', expect: 1, basis: 'R7 unchanged syntactic check', mode: 'syntax' },
  { id: 'E3', category: 'E union', title: 'void | never', code: 'type E = void | never;', expect: 0, basis: 'R7 unchanged syntactic check', mode: 'syntax' },

  // F. Type parameter defaults
  { id: 'F1', category: 'F default', title: 'interface Box<T = void> with a property', code: 'interface Box<T = void> {\n  value: T;\n}', expect: 1, basis: 'R6 no meaningful use', mode: 'type-argument' },
  { id: 'F2', category: 'F default', title: 'printArg<T = void>(arg: T, label: string)', code: 'declare function printArg<T = void>(arg: T, label: string): void;', expect: 1, basis: 'R6 no meaningful use', mode: 'type-argument' },
  { id: 'F3', category: 'F default', title: 'Cb<T = void> = () => T', code: 'type Cb<T = void> = () => T;', expect: 0, basis: 'R1 return', mode: 'type-argument' },
  { id: 'F4', category: 'F default', title: 'class Emitter<T = void> with emit(value: T)', code: 'class Emitter<T = void> {\n  emit(value: T): void {}\n}', expect: 0, basis: 'R3 omissible parameter', mode: 'type-argument' },

  // G. Forwarding and recursion
  { id: 'G1', category: 'G forwarding', title: 'forwarded to a return', code: 'type Callback<T> = () => T;\ntype Task<T> = Callback<T>;\ntype G = Task<void>;', expect: 0, basis: 'R4 forwarded', mode: 'type-argument' },
  { id: 'G2', category: 'G forwarding', title: 'forwarded to data', code: 'type Container<T> = { value: T };\ntype Wrap<T> = Container<T>;\ntype G = Wrap<void>;', expect: 1, basis: 'R6 no meaningful use', mode: 'type-argument' },
  { id: 'G3', category: 'G forwarding', title: 'mutual recursion reaching a return', code: 'type A<T> = { b: B<T> };\ntype B<T> = { a: A<T>; get(): T };\ntype G = A<void>;', expect: 0, basis: 'R4 forwarded', mode: 'type-argument' },
  { id: 'G4', category: 'G forwarding', title: 'mutual recursion without a meaningful use', code: 'type A<T> = { b: B<T> };\ntype B<T> = { a: A<T>; value: T };\ntype G = A<void>;', expect: 1, basis: 'R6 no meaningful use', mode: 'type-argument' },
  { id: 'G5', category: 'G forwarding', title: 'cycle that swaps type parameters', code: 'type K<A, B> = { next: K<B, A>; get(): A };\ntype G = K<string, void>;', expect: 0, basis: 'R4 forwarded', mode: 'type-argument' },
  { id: 'G6', category: 'G forwarding', title: 'self-recursive tree with data only', code: 'type Tree<T> = { value: T; children: Tree<T>[] };\ntype G = Tree<void>;', expect: 1, basis: 'R6 no meaningful use', mode: 'type-argument' },
  { id: 'G7', category: 'G forwarding', title: 'imported declaration', code: "import type { Callback } from './lib';\ntype G = Callback<void>;", files: { 'lib.ts': 'export type Callback<T> = () => T;' }, expect: 0, basis: 'R1 return', mode: 'type-argument' },
  { id: 'G8', category: 'G forwarding', title: 'undeclared function (upstream test)', code: 'functionGeneric<void>(undefined);', expect: 'ambiguous', basis: 'undetermined', mode: 'type-argument', note: 'no receiving type parameter; TypeScript reports TS2304' },
  { id: 'G9', category: 'G forwarding', title: 'identity alias used in a return type', code: 'type Id<T> = T;\ntype G = () => Id<void>;', expect: 'ambiguous', basis: 'undetermined', mode: 'type-argument', note: 'R judges the receiving declaration, not where the instantiation is used' },
  { id: 'G10', category: 'G forwarding', title: 'Awaited<void>', code: 'type G = Awaited<void>;', expect: 'ambiguous', basis: 'undetermined', mode: 'type-argument', note: 'identity-like library alias' },

  // H. Expression and heritage forms
  { id: 'H1', category: 'H expression', title: 'extends Base<void> with data', code: 'class Base<T> {\n  value!: T;\n}\nclass Derived extends Base<void> {}', expect: 1, basis: 'R6 no meaningful use', mode: 'type-argument' },
  { id: 'H2', category: 'H expression', title: 'implements I<void> with a return', code: 'interface Runner<T> {\n  run(): T;\n}\nclass C implements Runner<void> {\n  run() {}\n}', expect: 0, basis: 'R1 return', mode: 'type-argument' },
  { id: 'H3', category: 'H expression', title: 'instantiation expression', code: 'declare function make<T>(): T;\nconst m = make<void>;', expect: 0, basis: 'R1 return', mode: 'type-argument' },
  { id: 'H4', category: 'H expression', title: 'typeof query with type arguments', code: 'declare function make<T>(): T;\ntype M = typeof make<void>;', expect: 0, basis: 'R1 return', mode: 'type-argument' },
  { id: 'H5', category: 'H expression', title: 'import() type with type arguments', code: "type P = import('./lib').Callback<void>;", files: { 'lib.ts': 'export type Callback<T> = () => T;' }, expect: 0, basis: 'R1 return', mode: 'type-argument' },
  { id: 'H6', category: 'H expression', title: 'tagged template with type arguments', code: 'declare function tag<T>(strings: TemplateStringsArray): () => T;\nconst t = tag<void>`x`;', expect: 0, basis: 'R1 return', mode: 'type-argument' },
  { id: 'H7', category: 'H expression', title: 'call with T only as a callback parameter', code: 'declare function subscribe<T>(listener: (value: T) => void, label: string): void;\nsubscribe<void>(() => {}, \'label\');', expect: 1, basis: 'R6 no meaningful use', mode: 'type-argument', note: 'the listener is called by subscribe, where T is generic, so no caller can leave the argument out' },

  { id: 'H8', category: 'H expression', title: 'new of a class with a constructor, T only data (Section 11.4)', code: "class Box<T> {\n  value!: T;\n  constructor(label: string) {}\n}\nconst box = new Box<void>('label');", expect: 1, basis: 'R6 no meaningful use', mode: 'type-argument' },
  { id: 'H9', category: 'H expression', title: 'new of a class without a constructor, T only data', code: 'class Box<T> {\n  value!: T;\n}\nconst box = new Box<void>();', expect: 1, basis: 'R6 no meaningful use', mode: 'type-argument' },

  // I. Positions other than type arguments (unchanged by the change)
  { id: 'I1', category: 'I syntactic', title: 'variable of type void', code: 'let x: void;', expect: 1, basis: 'R7 unchanged syntactic check', mode: 'syntax' },
  { id: 'I2', category: 'I syntactic', title: 'parameter of type void', code: 'function f(x: void) {}', expect: 1, basis: 'R7 unchanged syntactic check', mode: 'syntax' },
  { id: 'I3', category: 'I syntactic', title: 'return type void', code: 'function f(): void {}', expect: 0, basis: 'R7 unchanged syntactic check', mode: 'syntax' },
  { id: 'I4', category: 'I syntactic', title: 'function type returning void', code: 'type Fn = () => void;', expect: 0, basis: 'R7 unchanged syntactic check', mode: 'syntax' },
  { id: 'I5', category: 'I syntactic', title: 'this: void without the option', code: 'function f(this: void) {}', expect: 1, basis: 'R7 unchanged syntactic check', mode: 'syntax' },
  { id: 'I6', category: 'I syntactic', title: 'class property of type void', code: 'class C {\n  private readonly prop!: void;\n}', expect: 1, basis: 'R7 unchanged syntactic check', mode: 'syntax' },

  // K. Options
  { id: 'K1', category: 'K options', title: 'allow by name', code: 'interface Mutation<T> {\n  mutate(variables: T, options: object): void;\n}\ntype K = Mutation<void>;', options: { allow: ['Mutation'] }, expect: 0, basis: 'R5 allow', mode: 'type-argument' },
  { id: 'K2', category: 'K options', title: 'allow by file specifier', code: 'interface Mutation<T> {\n  mutate(variables: T, options: object): void;\n}\ntype K = Mutation<void>;', options: { allow: [{ from: 'file', name: 'Mutation' }] }, expect: 0, basis: 'R5 allow', mode: 'type-argument' },
  { id: 'K3', category: 'K options', title: 'allow propagated through forwarding', code: 'interface Mutation<T> {\n  mutate(variables: T, options: object): void;\n}\ntype MyMutation<T> = Mutation<T>;\ntype K = MyMutation<void>;', options: { allow: [{ from: 'file', name: 'Mutation' }] }, expect: 0, basis: 'R5 allow', mode: 'type-argument' },
  { id: 'K4', category: 'K options', title: 'allow lists something else', code: 'interface Mutation<T> {\n  mutate(variables: T, options: object): void;\n}\ntype K = Mutation<void>;', options: { allow: ['Other'] }, expect: 1, basis: 'R6 no meaningful use', mode: 'type-argument' },
  { id: 'K5', category: 'K options', title: 'allow a library type', code: 'type K = Record<string, void>;', options: { allow: [{ from: 'lib', name: 'Record' }] }, expect: 0, basis: 'R5 allow', mode: 'type-argument' },
  { id: 'K6', category: 'K options', title: 'allowAsThisParameter with this: T', code: 'type H<T> = (this: T) => string;\ntype K = H<void>;', options: { allowAsThisParameter: true }, expect: 0, basis: 'R5 this', mode: 'type-argument' },
  { id: 'K7', category: 'K options', title: 'this: T without the option', code: 'type H<T> = (this: T) => string;\ntype K = H<void>;', expect: 1, basis: 'R6 no meaningful use', mode: 'type-argument' },
  { id: 'K8', category: 'K options', title: 'this: void with allowAsThisParameter', code: 'function f(this: void) {}', options: { allowAsThisParameter: true }, expect: 0, basis: 'R7 unchanged syntactic check', mode: 'syntax' },
  { id: 'K9', category: 'K options', title: 'deprecated allowInGenericTypeArguments: false', code: 'type K = Promise<void>;', options: { allowInGenericTypeArguments: false }, expect: 1, basis: 'R8 deprecated option', mode: 'deprecated' },
  { id: 'K10', category: 'K options', title: 'deprecated list: listed type', code: 'type K = Promise<void>;', options: { allowInGenericTypeArguments: ['Promise'] }, expect: 0, basis: 'R8 deprecated option', mode: 'deprecated' },
  { id: 'K11', category: 'K options', title: 'deprecated list: unlisted type', code: 'type K = Set<void>;', options: { allowInGenericTypeArguments: ['Promise'] }, expect: 1, basis: 'R8 deprecated option', mode: 'deprecated' },

  // L. Type parameters declared with JSDoc in a JavaScript file, used from TypeScript
  { id: 'L1', category: 'L JSDoc', title: '@typedef with a property of type T', files: { 'lib.js': '/**\n * @template T\n * @typedef {{ value: T }} Container\n */\nexport {};' }, code: "import type { Container } from './lib.js';\ntype L = Container<void>;", expect: 1, basis: 'R6 no meaningful use', mode: 'type-argument' },
  { id: 'L2', category: 'L JSDoc', title: '@callback returning T', files: { 'lib.js': '/**\n * @template T\n * @callback Getter\n * @returns {T}\n */\nexport {};' }, code: "import type { Getter } from './lib.js';\ntype L = Getter<void>;", expect: 0, basis: 'R1 return', mode: 'type-argument' },
  { id: 'L3', category: 'L JSDoc', title: '@template function returning T', files: { 'lib.js': '/**\n * @template T\n * @param {T} value\n * @returns {T}\n */\nexport function identity(value) {\n  return value;\n}' }, code: "import { identity } from './lib.js';\nidentity<void>(undefined);", expect: 0, basis: 'R1 return', mode: 'type-argument' },
];
