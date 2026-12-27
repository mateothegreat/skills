# Sub-prompt: Container and deployment

Build the container image definition, the Kubernetes manifests, and the build workflow for the service.

## Options

| Option           | Source                                                  |
| ---------------- | ------------------------------------------------------- |
| Image name       | `{{IMAGE_REPOSITORY}}`                                  |
| Namespace        | `{{K8S_NAMESPACE}}`                                     |
| Replicas         | `{{K8S_REPLICAS}}`                                      |
| Public host name | `{{PUBLIC_HOSTNAME}}`; empty omits the HTTPRoute        |
| Parent gateway   | `{{K8S_GATEWAY}}`, as `<namespace>/<name>`              |
| Storage class    | `{{K8S_STORAGE_CLASS}}`; empty uses the cluster default |
| Port             | `{{HTTP_PORT}}`                                         |
| Environment name | `{{CONFIG_ENVIRONMENT}}`                                |
| Storage volume   | Included when `{{APP_SPEC}}` has `attachments`          |

## Needs

`http-server`.

## Read first

In `requirements.md`: "Container and deployment", "Repository layout", "Files and precedence", "Health probes", "Secrets", and "File attachments" for the storage root.

## Files you own

- `rest/Dockerfile`
- `rest/.deploy/manifest.yaml`, `rest/.deploy/kustomization.yaml`
- `.github/workflows/build.yaml`

## Functionality

**Image**

- The build context is the repository root, because the `rest` module replaces its two sibling modules with local paths. State the build command in a comment at the top of the Dockerfile.
- Build stage, `golang:1.26-alpine`:
  1. Copy `go.work`, `go.work.sum`, and each module's `go.mod` and `go.sum`.
  2. Run `go mod download` with cache mounts. This layer stays cached until a dependency changes.
  3. Copy the three module directories.
  4. Build with `CGO_ENABLED=0 GOOS=linux go build -trimpath -ldflags="-s -w"`.
- Runtime stage, `gcr.io/distroless/static-debian12:nonroot`: copy the binary to `/app`, set the working directory to `/app`, run as the non-root user, expose `{{HTTP_PORT}}`.
- The image contains no `.env` file. The configuration arrives at run time, as files mounted into `/app` or as environment variables.

**Manifests**

All resources carry the label `app: {{PROJECT_NAME}}-rest` and live in `{{K8S_NAMESPACE}}`.

- **Deployment**: `{{K8S_REPLICAS}}` replicas; container port `{{HTTP_PORT}}` named `http`; CPU and memory requests and limits.
- **Probes**, all on the port `http`:
  - `startupProbe` on `/startupz`. Its failure threshold times its period covers the slowest expected start.
  - `readinessProbe` on `/readyz`. A failure removes the pod from the Service and does not restart it.
  - `livenessProbe` on `/livez`. It ignores dependencies, so a database outage does not restart pods.
- **Configuration**: the two files `.env.{{CONFIG_ENVIRONMENT}}.base.yaml` and `.env.{{CONFIG_ENVIRONMENT}}.yaml` are mounted into `/app` from a Secret named `{{PROJECT_NAME}}-rest-config`. The manifest references the Secret and does not contain it. An optional Secret `{{PROJECT_NAME}}-rest-env` supplies environment variables.
- **Storage**, when attachments are selected: a PersistentVolumeClaim mounted at the storage root, with `STORAGE_DIR` set to the mount path. With more than one replica the access mode is `ReadWriteMany`, so that every pod sees every file. Set the pod `fsGroup` so that the non-root user can write.
- **Service**: `ClusterIP` on the port `{{HTTP_PORT}}`.
- **PodDisruptionBudget**: `minAvailable` 1 when there are two or more replicas. Omit it for one replica.
- **HTTPRoute**, when `{{PUBLIC_HOSTNAME}}` is set: host `{{PUBLIC_HOSTNAME}}`, parent `{{K8S_GATEWAY}}`, backend the Service.
- `kustomization.yaml` lists the manifest and an `images` entry for `{{IMAGE_REPOSITORY}}` so that a deployment can set the tag.

**Workflow**

- Triggers: a pushed tag, and manual dispatch.
- Job `build-and-push`: check out; log in to the registry of `{{IMAGE_REPOSITORY}}`; derive tags from the git tag and the commit; build with the context `.` and the file `rest/Dockerfile`; push; use the build cache of the workflow runner.
- Job `deploy`, after the build: write the kubeconfig from a repository secret; set the image tag with `kustomize edit set image`; `kubectl apply -k rest/.deploy`; wait for the rollout.
- Every credential comes from a repository secret. The workflow file contains none.

## Acceptance checks

Run from `{{OUTPUT_DIR}}`. When a tool is not installed, report the check as skipped, not as failed.

- `docker build -f rest/Dockerfile -t {{PROJECT_NAME}}-rest:check .` succeeds.
- `docker run --rm --entrypoint="" {{PROJECT_NAME}}-rest:check /app/rest 2>&1 | head -5` shows that the process starts and stops with a configuration error. This proves that the image holds no configuration.
- `docker history --no-trunc {{PROJECT_NAME}}-rest:check | grep -c '\.env'` prints `0`.
- `kubectl kustomize rest/.deploy` renders without an error. The output contains the three probes, the Secret mounts, and, when attachments are selected, the volume claim.
- The workflow file is valid YAML and contains no literal credential.

## Out of scope

Creating the Secrets, the cluster, the gateway, the database, and DNS. Report the Secret names and keys that an operator must create.
