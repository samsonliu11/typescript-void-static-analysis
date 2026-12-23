// The snippets of the existing valid tests that the prototype changes, and
// the documentation example, compiled with tsc6 --noEmit --strict --target
// esnext --lib esnext (outside any tsconfig.json): errors on lines 5 (TS2554), 7 (TS2555), 16 (TS2554).
declare function emit<T>(event: string, payload: T, options?: { once: boolean }): void;
emit<void>('done');
declare function spread<T>(value: T, ...rest: string[]): void;
spread<void>();
function retry<T>(value: T, attempts = 3) {}
retry<void>(undefined);
declare function functionGeneric<T>(arg: T): void;
functionGeneric<void>(undefined);
declare function load<T>(id: string): Promise<T>;
declare function load<T>(id: string, value: T): void;
load<void>('id', undefined);
declare function resolve<T>(value: T, options?: { delay: number }): void;
resolve<void>();
export {};
