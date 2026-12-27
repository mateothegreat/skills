# Sub-prompt: OpenAPI and Swagger UI

Generate the OpenAPI document from the handler annotations, serve it with Swagger UI, and prove that the document matches the routes that the service really registers.

## Options

| Option                   | Source                                                                                                         |
| ------------------------ | -------------------------------------------------------------------------------------------------------------- |
| Title, description, host | `{{API_TITLE}}`, `{{API_DESCRIPTION}}`, `localhost:{{HTTP_PORT}}` in the general annotations of `rest/main.go` |
| Security definition      | `BearerAuth`: API key in the header `Authorization`                                                            |
| Generator flags          | `--generalInfo main.go --output ./docs --parseDependency --parseInternal`                                      |

## Needs

Every sub-prompt that adds a route.

## Read first

In `requirements.md`: "swag and http-swagger", "OpenAPI annotations", "OpenAPI document", "Responses and status codes".

## Files you own

- `rest/docs/docs.go`, `rest/docs/swagger.json`, `rest/docs/swagger.yaml` (generated; never edit them by hand)
- `rest/http/openapi_test.go`
- In `rest/http/echo.go`: one blank import of the `docs` package and one route, `GET /swagger/*`
- Comment blocks above handlers in any package, when an annotation is missing or wrong. Change comments only, not code.
- `rest/go.mod`, `rest/go.sum` (swag and http-swagger)

## Functionality

**Generate**

1. Install the generator at the pinned version: `go install github.com/swaggo/swag/cmd/swag@v1.16.6`. This sub-prompt may install this one tool.
2. Review every handler. Each one has the full comment block under "OpenAPI annotations". Correct a block that does not describe the real behavior:
   - The `@Router` path uses braces for parameters: `/things/{id}`.
   - A multipart upload has `@Accept multipart/form-data` and `formData` parameters.
   - A file download has `@Produce application/octet-stream` and `@Success 200 {file} binary`.
   - A plain-string error is `{string} string`. A message-object error is `{object} util.ResponseError`.
   - A redirect documents the status 302.
   - A public route has no `@Security` line.
3. Run `make swagger` in `rest`.

**Serve**

- Register `GET /swagger/*` with `echo.WrapHandler(httpSwagger.Handler(httpSwagger.URL("/swagger/doc.json")))`.
- The blank import of the `docs` package registers the document.
- The route is public.

**Prove the match**

`rest/http/openapi_test.go` builds the router with `NewEcho`, lists the registered routes with `e.Router().Routes()`, and loads `docs/swagger.json`. It fails when:

- A registered route has no operation with the same method and path in the document. Convert `:id` to `{id}` for the comparison. Ignore the health probes and `/swagger/*`.
- The document has an operation that no route serves.
- An operation with `BearerAuth` security responds with a status other than 401 to a request without a token. Replace each path parameter with a placeholder value for the request.
- An operation without security responds 401 to a request without a token. This check skips when `TEST_DATABASE_URI` is empty, because a public handler can reach the database.

## Acceptance checks

Run from `{{OUTPUT_DIR}}/rest`.

- The quality gates pass for the whole module.
- `make swagger` exits with 0 and leaves no difference on a second run (`git diff --exit-code docs`, when the directory is a git repository).
- `go test ./http/... -run OpenAPI -v` passes.
- With the server running: `curl -s localhost:{{HTTP_PORT}}/swagger/doc.json` returns JSON whose `info.title` is `{{API_TITLE}}`, and `curl -s -o /dev/null -w '%{http_code}' localhost:{{HTTP_PORT}}/swagger/index.html` prints `200`.

## Out of scope

Changes to handler behavior. When an annotation cannot be made true without a code change, report it as an open question.
