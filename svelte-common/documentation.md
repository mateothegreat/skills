# Documentation

Every method and variable must be documented using jsdoc.

## Requirements

You are required to be self-aware about documentation for every file you access. If you're adding new functionality you must add documentation.
If there is existing functionality then you are required to ensure the documentation is adequate and accurate.

**Required jsdoc tags:**

The following tags are required when the conditions are met and must be in this exact order.

- `@category`: The package it belongs to.
- `@example`: One or more real world usage examples.
- `@template`: If applicable, one or more for each generic used.
- `@param`: If applicable, one or more for each parameter.
- `@subcategory`: Logical grouping of common requirements in the category.
- `@see`: If applicable, link to the related method, type, etc.
- `@returns`: If applicable, the return signature.

## Method Documentation

````ts
/**
 * Include an item in a collection if a condition is true.
 *
 * @param condition - The condition to check.
 * @param item - The item to include in the collection.
 *
 * @returns The collection with the item included if the condition is true.
 *
 * @example
 *
 * ```ts
 * const collection = includeIf(true, { name: "taco" });
 * console.log(collection);
 * // Output: [{ name: "taco" }]
 * ```
 *
 * @category Utils
 */
export const includeIf = <T>(condition: boolean, items: T[]): T[] => {
  return condition ? items : [];
};
````

## Type Documentation Examples

````ts
/**
 * Creates a type that transforms an object type into data attributes with the
 * `data-` prefix.
 *
 * This utility type takes an object type and generates corresponding data
 * attributes, preserving the required/optional nature of each property.
 * Required properties in the input type become required data attributes, while
 * optional properties become optional data attributes.
 *
 * @category Utilities
 *
 * @example
 *
 * ```ts
 * type Props = WithDataAttrs<{
 *   "author-id": string;
 *   bool: boolean;
 * }>;
 *
 * const { "data-author-id": authorId, "data-bool": bool }: Props =
 *   $props();
 * // authorId: string
 * // bool: boolean
 * ```
 *
 * @template T A record type where keys represent the data attribute names
 *   (without the `data-` prefix) and values represent the expected types for
 *   those attributes.
 *
 * @subcategory Props
 */
export type WithDataAttrs<T extends Record<string, unknown>> = {
  [K in keyof T as `data-${K & string}`]: T[K];
};

/**
 * Extracts the data attributes from the given type.
 *
 * @category Utilities
 *
 * @example
 *
 * ```ts
 * type Props = ExtractDataAttrs<{
 *   "data-author-id": string;
 *   "data-bool": boolean;
 * }>;
 * // Result: { authorId: string; bool: boolean }
 * ```
 *
 * @template T The type to extract the data attributes from.
 *
 * @subcategory Props
 *
 * @see {@link WithDataAttrs} for adding data attributes to a type.
 */
export type ExtractDataAttrs<T> = T extends WithDataAttrs<infer U> ? U : never;
````

## Class Documentation Examples

````ts
/**
 * Builder for managing props objects with fluent API.
 *
 * @category Utilities
 *
 * @template TProps - The original props object shape.
 * @template TUsed - Keys that have been consumed (tracked in types).
 *
 * @subcategory Props
 *
 * @see {@link usePropsBuilder} for building props objects with transformations using fluent API.
 */
class PropsBuilder<
  TProps extends Record<string, any>,
  TUsed extends PropertyKey = never,
> {
  /**
   * Runtime tracker to avoid duplicates when building "rest()".
   */
  readonly #usedKeys = new Set<PropertyKey>(["class"]);

  /**
   * Constructor for the PropsBuilder.
   *
   * @param props - The props object to build.
   */
  constructor(readonly props: TProps) {
    Object.assign(this, props);
  }

  /**
   * Mark a key as used at runtime.
   *
   * @param key - The key to mark as used.
   */
  #markUsedRuntime(key: PropertyKey): void {
    this.#usedKeys.add(key);
  }

  /**
   * Merge classes and mark "class" as used.
   *
   * @example
   *
   * ```ts
   * const builder = new PropsBuilder({
   *   class: "flex items-center gap-2 text-sm"
   * });
   * const merged = builder.withClassMerge("text-sm");
   * // Result: { class: "flex items-center gap-2 text-sm" }
   * ```
   *
   * @param classNames - The classes to merge.
   *
   * @returns A new PropsBuilder with the merged classes.
   */
  withClassMerge(
    ...classNames: (string | string[] | null | undefined)[]
  ): PropsBuilder<TProps & { class: string }, TUsed | "class"> &
    (TProps & { class: string }) {
    // runtime: mark "class" as used
    this.#markUsedRuntime("class");

    const currentClass = (this.props as any).class ?? "";
    const flattened = classNames.flat().filter(Boolean) as string[];
    const merged = mergeClassNames(currentClass, ...flattened);

    const next = {
      ...this.props,
      class: merged,
    } as TProps & { class: string };

    return Object.assign(new PropsBuilder(next), next) as any;
  }

  /**
   * Instantiate a prop value and mark the key as used.
   *
   * @example
   *
   * ```ts
   * const builder = new PropsBuilder({ foo: "bar" });
   * const instantiated = builder.withInstantiate("foo", (v) => v + "baz");
   * // Result: { foo: "barbaz" }
   * ```
   *
   * @param key - The key to instantiate.
   * @param factory - The factory function to instantiate the prop value.
   *
   * @returns A new PropsBuilder with the instantiated prop value.
   */
  withInstantiate<K extends keyof TProps, R>(
    key: K,
    factory: (v: TProps[K]) => R,
  ): PropsBuilder<Omit<TProps, K> & { [P in K]: R }, TUsed | K> &
    (Omit<TProps, K> & { [P in K]: R }) {
    // runtime: mark the key as used
    this.#markUsedRuntime(key);

    const value = factory(this.props[key]);
    const nextProps = { ...this.props, [key]: value } as Omit<TProps, K> & {
      [P in K]: R;
    };

    return Object.assign(new PropsBuilder(nextProps), nextProps) as any;
  }

  /**
   * Instantiate multiple named builders from a factory map. Runtime marks any
   * keys found in produced `.props` so rest() won't duplicate them.
   *
   * @example
   *
   * ```ts
   * const builder = new PropsBuilder({ foo: "bar" });
   * const instantiated = builder.withInstantiates({
   *   foo: (props) => new PropsBuilder(props)
   * });
   * // Result: { foo: { foo: "bar" } }
   * ```
   *
   * @param methods - The methods to instantiate.
   *
   * @returns A new PropsBuilder with the instantiated methods.
   */
  withInstantiates<
    TMethods extends Record<string, (props: TProps) => PropsBuilder<any>>,
  >(methods: TMethods): PropsBuilder<TProps, TUsed> & TMethods {
    // runtime: mark the keys as used
    for (const key in methods) {
      this.#markUsedRuntime(key);
    }

    const builtProps: Record<string, any> = {};
    const newMethods: Record<string, any> = {};

    for (const key in methods) {
      const built = methods[key](this.props);
      builtProps[key] = built;
      if ((built as any).props) Object.assign(builtProps, (built as any).props);

      // runtime: mark keys found in built.props so rest() won't duplicate them
      if ((built as any).props) {
        for (const k of Object.keys((built as any).props)) {
          this.#markUsedRuntime(k);
        }
      }

      newMethods[key] = built;
    }

    return Object.assign(
      new PropsBuilder(builtProps as any),
      newMethods,
    ) as any;
  }

  /**
   * Apply defaults and mark the defaulted keys as used.
   *
   * @example
   *
   * ```ts
   * const builder = new PropsBuilder({ foo: "bar" });
   * const defaults = builder.withDefaults({ foo: "baz" });
   * // Result: { foo: "baz" }
   * ```
   *
   * @param defaults - The defaults to apply.
   *
   * @returns A new PropsBuilder with the applied defaults.
   */
  withDefaults<K extends keyof TProps>(
    defaults: Pick<TProps, K>,
  ): PropsBuilder<Omit<TProps, K> & Required<Pick<TProps, K>>, TUsed | K> &
    (Omit<TProps, K> & Required<Pick<TProps, K>>) {
    // runtime: mark each default key as used
    for (const k of Object.keys(defaults) as K[]) {
      this.#markUsedRuntime(k);
    }

    const next = { ...defaults, ...this.props } as Omit<TProps, K> &
      Required<Pick<TProps, K>>;
    return Object.assign(new PropsBuilder(next), next) as any;
  }

  /**
   * Add data attributes (e.g. {foo: 'bar'} -> data-foo="bar"). Marks the
   * original short keys as used at runtime so rest() won't duplicate them.
   *
   * @example
   *
   * ```ts
   * const builder = new PropsBuilder({ foo: "bar" });
   * const dataAttrs = builder.withDataAttrs({ foo: "bar" });
   * // Result: { foo: "bar" }
   * ```
   *
   * @param attrs - The data attributes to add.
   *
   * @returns A new PropsBuilder with the added data attributes.
   */
  withDataAttrs(attrs: ExtractDataAttrs<TProps>): PropsBuilder<
    TProps & WithDataAttrs<ExtractDataAttrs<TProps>>,
    TUsed
  > & {
    dataAttrs: ExtractDataAttrs<TProps>;
  } {
    const dataAttrsObj = Object.fromEntries(
      Object.entries(attrs).map(([key, value]) => [`data-${key}`, value]),
    ) as WithDataAttrs<ExtractDataAttrs<TProps>>;

    // runtime: mark original attr keys as used (so rest() doesn't duplicate them)
    for (const k of Object.keys(attrs)) {
      this.#markUsedRuntime(k);
    }

    const nextProps = {
      ...this.props,
      ...dataAttrsObj,
    } as TProps & WithDataAttrs<ExtractDataAttrs<TProps>>;

    const nextBuilder = new PropsBuilder(nextProps) as PropsBuilder<
      TProps & WithDataAttrs<ExtractDataAttrs<TProps>>,
      TUsed
    > & { dataAttrs: ExtractDataAttrs<TProps> };

    (nextBuilder as any).dataAttrs = attrs;

    return nextBuilder;
  }

  /**
   * Explicitly mark any prop keys as used (runtime). Useful when you perform
   * ad-hoc consumption and want rest() to omit keys.
   *
   * @example
   *
   * ```ts
   * const builder = new PropsBuilder({ foo: "bar" });
   * const used = builder.useKeys("foo");
   * // Result: { foo: "bar" }
   * ```
   *
   * @param keys - The keys to mark as used.
   *
   * @returns A new PropsBuilder with the marked keys as used.
   */
  useKeys<KS extends keyof TProps>(
    ...keys: KS[]
  ): PropsBuilder<TProps, TUsed | KS> {
    for (const k of keys) this.#markUsedRuntime(k);
    return this as unknown as PropsBuilder<TProps, TUsed | KS>;
  }

  /**
   * Return an object with the props that have NOT been consumed.
   *
   * - Runtime: filters out keys in #usedKeys.
   * - Type: returns Omit<TProps, TUsed>.
   *
   * @example
   *
   * ```ts
   * const builder = new PropsBuilder({ foo: "bar" });
   * const omitted = builder.rest();
   * // Result: { foo: "bar" }
   * ```
   *
   * @returns A new PropsBuilder with the omitted keys.
   */
  rest(): Omit<TProps, TUsed> {
    const result: Partial<TProps> = {};
    for (const key in this.props) {
      if (!this.#usedKeys.has(key)) {
        result[key as keyof TProps] = this.props[key as keyof TProps];
      }
    }
    return result as Omit<TProps, TUsed>;
  }
}
````
