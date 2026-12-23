// When may a caller leave out an argument whose parameter type is `void`?
// Each line marked "ok" or "error" states what the compiler reported for it
// in this study (see results/raw/correctness/void-omission.log).

// Instantiated signatures: the argument may be left out.
type H<T> = (x: T) => void;
declare const h: H<void>;
h(); // ok

interface I<T> {
  m(x: T): void;
}
declare const i: I<void>;
i.m(); // ok

declare class Emitter<T> {
  emit(value: T): void;
}
new Emitter<void>().emit(); // ok

new Promise<void>(resolve => resolve()); // ok

declare function f<T>(x: T): void;
const g = f<void>;
g(); // ok: an instantiation expression instantiates the signature

declare function n(x: void): void;
n(); // ok: not generic

// Explicit type arguments of a direct call: the arity check runs on the
// generic signature, whose parameter type is T, before T is instantiated.
f<void>(); // error TS2554

declare function d<T = void>(x: T): void;
d(); // error TS2554

declare class Box<T> {
  constructor(value: T);
}
new Box<void>(); // error TS2554

declare const o: { m<T>(x: T): void };
o.m<void>(); // error TS2554

// A rest parameter of a tuple type with a required element takes an argument.
type R<T> = (value: T, ...args: [label: string]) => void;
declare const r: R<void>;
r(); // error TS2554

export {};
