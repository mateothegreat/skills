# Sub-prompt: Observability

Build the `monitoring` package: the OpenTelemetry tracing pipeline, the request tracing middleware, and the health probes.

## Options

| Option              | Source                                                                                                |
| ------------------- | ----------------------------------------------------------------------------------------------------- |
| Collector endpoint  | `OTEL_EXPORTER_OTLP_ENDPOINT`; empty disables tracing                                                 |
| Export headers      | `OTEL_EXPORTER_OTLP_HEADERS`                                                                          |
| Resource attributes | `OTEL_SERVICE_NAME`, `OTEL_RESOURCE_ATTRIBUTES`; the service name defaults to `{{PROJECT_NAME}}-rest` |
| Probe timeout       | Constant, 2 seconds                                                                                   |

## Needs

`database`.

## Read first

In `requirements.md`: "OpenTelemetry", "Echo", "Tracing", "OpenTelemetry variables", "Health probes".

## Files you own

- `rest/monitoring/otel.go`
- `rest/monitoring/health.go`
- `rest/monitoring/*_test.go`
- `rest/go.mod`, `rest/go.sum` (OpenTelemetry modules)

## Functionality

```go
var Tracer trace.Tracer                                   // otel.Tracer("rest.http")
func InitTracer() (shutdown func(context.Context) error, err error)
func OtelMiddleware(next echo.HandlerFunc) echo.HandlerFunc
func HealthRouter(e *echo.Echo)
```

**`InitTracer`**

- When the endpoint variable is empty: write a `Debug` log that tracing is disabled and return a shutdown function that does nothing. Create no exporter.
- Otherwise parse the endpoint. Remove the scheme. The part before the first `/` is the host for `WithEndpoint`. The rest, without a trailing `/`, is a path prefix; the export path is `<prefix>/v1/traces`. Use `WithInsecure` when the scheme is `http`.
- Parse the headers variable as comma-separated `key=value` pairs. Trim spaces. Skip a pair without `=`.
- Build the resource with the host name and the default service name, then `resource.WithFromEnv()` so that the environment overrides the default.
- Create the provider with a batch span processor and the sampler `AlwaysSample`. Set it as the global provider. Set the propagator to `propagation.TraceContext{}`.
- Return the provider's `Shutdown`. Return a wrapped error when the exporter or the resource cannot be created.
- Never log a header value.

**`OtelMiddleware`**

1. Extract the incoming trace context from the request headers with the global propagator.
2. Start a span named with the route pattern `c.Path()`, with the kind server.
3. Replace the request with one that carries the span context: `c.SetRequest(c.Request().WithContext(ctx))`.
4. Call `next`. When it returns an error, record the error on the span and set the status to error.
5. End the span and return the result of `next`.

**Health probes**

- Register `GET /livez`, `GET /readyz`, and `GET /startupz` directly on `e`, without session middleware.
- Implement the bodies and status codes under "Health probes". `/readyz` and `/startupz` share one handler that calls `database.Ping` with the probe timeout.

**Tests**

- Header parsing: several pairs, spaces, a pair without `=`, an empty string.
- Endpoint parsing, as a table: host only, host and port, `https` URL, `http` URL, URL with a path prefix, trailing slash.
- `InitTracer` with an empty endpoint returns no error, and its shutdown function returns no error.
- With a recording provider (`sdk/trace/tracetest`): the middleware creates one span named with the route pattern; a span started inside the handler from the request context is its child; an incoming `traceparent` header sets the trace id.
- `/livez` responds 200. `/readyz` responds 503 with the unavailable body when `database.DB` is nil.
- With `TEST_DATABASE_URI`: `/readyz` and `/startupz` respond 200 with the ok body.

## Acceptance checks

Run from `{{OUTPUT_DIR}}/rest`.

- The quality gates pass for `./monitoring/...`.
- `grep -rn 'os.Getenv' --include='*.go' . | grep -v _test.go` lists only lines in `monitoring/otel.go`.

## Out of scope

Metrics, log shipping, and spans inside feature code. Each feature adds its own spans.
