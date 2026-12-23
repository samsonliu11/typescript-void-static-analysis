type Result<R> = Handler<R> | Chain<R>;
type Handler<T> = Box<T>;
interface Box<U> {
  get(): U;
}
type Chain<V> = { next: Chain<V>; value: V };
interface ThenOnly<T> {
  then<TResult1 = T>(onfulfilled?: ((value: T) => TResult1) | null): ThenOnly<TResult1>;
}
interface ThenNoCallbackParam<T> {
  then<TResult1 = T>(onfulfilled?: (() => TResult1) | null): ThenNoCallbackParam<TResult1>;
}
type TCallback<TData> = (error?: Error | null, data?: TData) => void;
interface IEvent<T> {
  (listener: (e: T) => any, thisArgs?: any): { dispose(): void };
}
type Awaitable<T> = T | PromiseLike<T>;
