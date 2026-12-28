# Sub-prompt: Types module

Build the `types` module: every persisted model, every enum, and the workflow transition rules. The module depends only on GORM and the identifier library, so any service can import it.

## Options

| Option             | Source                                                                                                                       |
| ------------------ | ---------------------------------------------------------------------------------------------------------------------------- |
| Module path        | `{{MODULE_PREFIX}}-types`                                                                                                    |
| Application models | `models` in `{{APP_SPEC}}`: fields, enums, relations, `owner_field`, `sequence_field`, `preloads`                            |
| Workflow rules     | `workflows` in `{{APP_SPEC}}`: `enum`, `initial`, `transitions`                                                              |
| Audit trail        | `audit` in `{{APP_SPEC}}`: adds the `Log` model, the `Logs` relation on each subject, and the child log kinds                |
| Attachments        | `attachments` in `{{APP_SPEC}}`: adds the `Attachment` model with its `flags`, and the `Attachments` relation on each parent |
| TypeScript output  | `{{FEATURES}}` contains `ts-types`                                                                                           |

## Needs

`workspace-scaffold`.

## Read first

In `requirements.md`: "GORM and the PostgreSQL driver", "bcrypt and cuid", "Built-in models", "Application specification", "Models", "Status workflow", "Audit log", "File attachments".

## Files you own

- `types/go.mod`, `types/go.sum`
- `types/user.go`, `types/role.go`, `types/session.go`
- `types/log.go` when the audit section exists
- `types/attachment.go` when the attachments section exists
- `types/<model>.go` for each model in the specification, with its enums
- `types/*_test.go`
- `types/tygo.yaml` and a `types/makefile` with the target `dist`, when `ts-types` is selected

## Functionality

The package is `types`, at the module root.

**Every model**

- Follows the rules under "Built-in models": `TableName()`, explicit column tags, snake-case JSON names, string primary key, `BeforeCreate` that assigns `cuid.New()` when the id is empty.
- Maps a field with `json: hidden` to `json:"-"`.
- Applies `unique`, `index`, `not_null`, and `default` from the specification.
- Declares a `belongs_to` relation as a struct field with `foreignKey` and `references`, and a `has_many` relation as a slice with `omitempty` in its JSON tag.
- Uses `constraint:OnUpdate:CASCADE,OnDelete:CASCADE` for `cascade` and `constraint:-` for `none`.

**Built-in models**

- `User`, `Role`, `Permission`, `UserRole`, `Session` exactly as under "Built-in models", with `User.HasRole` and `User.HasPermission`.

**Enums**

- A named string type with one constant per value and a `Valid() bool` method.

**Workflows**

- For each workflow entry: a package variable `<Enum>Transitions map[<Enum>][]<Enum>` and the method `CanTransition(to <Enum>) bool`. A value with no entry in the map is final.
- The model's `BeforeCreate` assigns `initial` when the field is empty.

**Sequence field**

- The model's `BeforeCreate` fills the field from a PostgreSQL sequence when it is zero, with the two statements under "Models". Run both on the `tx` handle the hook receives.

**Audit trail**

- `Log` and the `LogKind` constants as under "Audit log", including one set of `<CHILD>_CREATED`, `<CHILD>_UPDATED`, `<CHILD>_DELETED` constants per child model.
- Each subject model gets `Logs []Log` with the tag `polymorphic:Subject`.

**Attachments**

- `Attachment` as under "File attachments", with one boolean field per flag.
- Each parent model gets `Attachments []Attachment` with the tag `polymorphic:Parent`.

**TypeScript output**

- `tygo.yaml` maps the package to `dist/types.ts` and maps `time.Time` to a string type. `make dist` installs `tygo` when it is missing and runs `tygo generate`.

**Tests**

- Each enum: `Valid` accepts every value and rejects an unknown value and the empty string.
- Each workflow: `CanTransition` for the full matrix of values, allowed and not allowed, and for each final value.
- `User.HasRole` and `User.HasPermission` with zero, one, and several roles.
- `BeforeCreate` assigns an id when it is empty and keeps an id that is set.
- A hidden field does not appear in the marshaled JSON.

## Acceptance checks

Run from `{{OUTPUT_DIR}}/types`.

- `gofmt -l .` prints nothing.
- `go vet ./...` and `go test ./...` pass.
- Every model and enum in the specification has a Go type with the same name: `go doc . <Model>` succeeds for each.
- When `ts-types` is selected: `make dist` writes `dist/types.ts`.

## Out of scope

Database connection, migration, queries, and HTTP request structs.
