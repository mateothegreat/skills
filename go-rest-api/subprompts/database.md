# Sub-prompt: Database

Build the `database` package: the single GORM handle of the service, schema migration at connect time, and a liveness ping.

## Options

| Option            | Source                                                                                                                                    |
| ----------------- | ----------------------------------------------------------------------------------------------------------------------------------------- |
| Models to migrate | The built-in models, every model in `{{APP_SPEC}}`, `Log` when the audit section exists, `Attachment` when the attachments section exists |
| Connection string | `database.uri` from the configuration                                                                                                     |

## Needs

`types-module`, `service-core`.

## Read first

In `requirements.md`: "GORM and the PostgreSQL driver", "Startup sequence", "Package dependencies", "Queries".

## Files you own

- `rest/database/database.go`
- `rest/database/database_test.go`
- `rest/go.mod`, `rest/go.sum` (GORM and the driver)

## Functionality

```go
var DB *gorm.DB                  // nil until a connection is open
func Open(uri string) error      // connects and migrates
func Connect(uri string)         // calls Open; a failure is fatal
func Disconnect()
func Ping(ctx context.Context) error
```

- `Open` opens PostgreSQL with `gorm.Open(postgres.Open(uri), &gorm.Config{})`, stores the handle in `DB`, and runs `AutoMigrate` for every model in one call.
- List the models so that a referenced table comes before the table that references it.
- `Open` returns a wrapped error that says which step failed. It returns an error for an empty `uri` without dialing.
- `Connect` calls `Open`. On an error it calls `multilog.Fatal` with the group `database`. On success it writes a `Debug` log. No log contains the connection string.
- `Disconnect` closes the underlying pool. It does nothing when `DB` is nil.
- `Ping` returns the error `database: not connected` when `DB` is nil. Otherwise it calls `PingContext` on the underlying pool.
- The pool keeps the driver defaults.
- No other package opens a connection. Every package uses `database.DB`.

**Tests**

- `Ping` returns an error when `DB` is nil.
- `Open("")` returns an error.
- With `TEST_DATABASE_URI`: `Open` succeeds, every model's table exists (`DB.Migrator().HasTable`), `Ping` succeeds, and a second `Open` is safe.
- With `TEST_DATABASE_URI`, for a model that has a `sequence_field`: two inserts receive two different non-zero numbers.

## Acceptance checks

Run from `{{OUTPUT_DIR}}/rest`.

- The quality gates pass for `./database/...`.
- With the local database running: `TEST_DATABASE_URI={{DATABASE_URI}} go test ./database/... -run . -v` reports no skipped test.

## Out of scope

Queries of any feature, role seeding, and migration files.
