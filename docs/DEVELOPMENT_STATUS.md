# Fyrvakt development status

Last updated: 2026-12-24

This document is the handoff point for Fyrvakt application development. The
public GitHub repository is the single source of truth for source, tests,
container builds, reusable manifests, the Helm chart, releases, and development
continuity. Private environment deployment state belongs in the corresponding
deployment repository.

## Current objective

Implement the versioned compatibility evidence feed described in
[`docs/evidence-feed.md`](evidence-feed.md). Official upstream documents remain
the authority, while Fyrvakt stores their exact bytes and normalized rules as
immutable, content-addressed revisions. Compatibility evaluation must always
consume a validated local revision so a mutable page, markup change, or
temporary upstream outage cannot break a cluster scan.

The version 1 contract defines the JSON Schema, canonical encoding, revision
digest, and validation. The local raw document store preserves exact source
bytes by SHA-256 and verifies them on read. Runtime providers still use their
existing snapshots. Runtime cutover comes later through a `FeedReader`,
shadow comparison, and controlled promotion. The direct-provider path remains
the rollback until equivalence is proven.

Kubernetes is the central compatibility axis. Fyrvakt first validates observable
control-plane, node, runtime, and networking components, then evaluates every
detected platform application against the observed or proposed Kubernetes
version. Missing, unverifiable, or stale evidence remains `unknown` or `stale`;
it never becomes an inferred supported result.

## Repository ownership

| Repository | Responsibility |
| --- | --- |
| this repository | Application source, tests, Dockerfile, GHCR image, Helm chart, generic Kustomize resources, and releases |
| private deployment repositories | Environment-specific values, release pins, secrets integration, ingress, storage, and monitoring labels |
| Argo CD repository | Parent Applications and cluster reconciliation |

The former ESS image-publishing repository is not part of the release path for
new versions. Release tags in this repository build multi-architecture images,
publish immutable semantic-version tags to GHCR, package the chart, and create
the GitHub Release.

## Current source version

The current source version is `1.6.0`.

Version `1.6.0` completes the Fyrvakt identity migration across:

- the Python package and CLI, HTTP metadata, cookies, environment variables,
  PostgreSQL objects, API report fields, and Prometheus metric names;
- Kubernetes and Kustomize resources, the Helm chart, container image metadata,
  release automation, and the Grafana dashboard;
- the application shell, login, documentation, tests, and architecture artifact;
- a new lighthouse mark, favicon, page title, and brand copy based on the
  approved Fyrvakt visual reference.

The automatic inventory, evidence-backed compatibility behavior, upgrade
simulation, authentication, security views, and optional persistence remain
functionally unchanged.

Unreleased: the PostgreSQL driver is pg8000 (BSD-3-Clause) instead of psycopg
(LGPL-3.0-only), so every runtime dependency is on the CNCF allowed
third-party license list. Database URLs accept only the `sslmode` and
`sslrootcert` query parameters; anything else fails at startup.
The package metadata declares the `Apache-2.0` license expression.

## Validation baseline

The `1.6.0` source passed:

- 95 Python unit and regression tests, with the loopback HTTP suite skipped by
  the local sandbox policy;
- release-version consistency checks;
- Grafana dashboard JSON validation;
- generic, monitoring, and PostgreSQL Kustomize renders;
- Helm lint and template checks for default, observability, and CloudNativePG
  configurations;
- repository-wide checks that no previous product-name reference remains.

Local development checks:

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
python3 scripts/set_version.py --check
python3 -m json.tool components/monitoring/dashboard.json >/dev/null
kubectl kustomize base >/dev/null
helm lint charts/fyrvakt
helm template fyrvakt charts/fyrvakt --namespace fyrvakt >/dev/null
docker build -t fyrvakt:dev .
git diff --check
```

## Current risks

- Promotion granularity, retention, and trust policy still require explicit
  decisions. Do not cut the runtime over before schema validation, local
  last-known-good behavior, and shadow-mode equivalence are tested.
- A packaged bootstrap feed cannot remain green indefinitely. Expired local or
  bootstrap evidence must expose `stale` and stop creating new supported claims
  even when it is the only available revision.
- Direct Kubernetes compatibility coverage is still missing for Cilium and
  Kasten. Components without verified official evidence must remain unknown.
- Elasticsearch compatibility must not be inferred unless ECK ownership and an
  applicable official relationship are established.
- An on-demand SBOM request still decodes one selected Kubernetes object because
  arrays nested inside a custom resource cannot be paginated by the Kubernetes
  API. Concurrency and response data remain bounded, but transient memory should
  be measured with unusually large reports.
- The optional PostgreSQL component requires an explicit HA, backup, restore,
  and upgrade design before production use.
- Version 1.6 changes public resource, metric, environment, package, cookie,
  API-field, and database-object names. Existing pre-1.6 deployments need an
  explicit migration plan before rollout; the application does not infer or
  silently reuse legacy identities.
- CSRF tokens are derived from the session token, so `fyrvakt_sessions.csrf_hash`
  is written but no longer read. Drop the column with the first versioned schema
  migration; until then it keeps a rollback to `1.6.0` working.
- Source proposals remain non-operational candidates until administrator
  decisions and a source-specific parser gate are implemented. A stored URL
  alone can never create a compatibility result.

## Decisions

| Date | Decision | Reason |
| --- | --- | --- |
| 2026-12-16 | Adopt `GOVERNANCE.md` with lazy consensus, majority votes, and unanimity while there are two maintainers. | The CNCF Sandbox application needs a documented decision and maintainer process. |
| 2026-12-10 | Use pg8000 instead of psycopg as the PostgreSQL driver. | psycopg is LGPL-3.0-only, which the CNCF third-party license allowlist does not cover; pg8000 and its dependencies are BSD-3-Clause, MIT, MIT-0, or Apache-2.0. |
| 2026-12-07 | Use English throughout the repository, including the interactive integration diagram. | Give contributors and users a consistent language across source, documentation, and interfaces. |
| 2026-12-07 | Adopt Fyrvakt as the sole product and runtime identity and use the lighthouse mark across the application. | Keep user-facing branding, package names, deployment resources, observability contracts, and release artifacts consistent. |
| 2026-11-30 | Require DCO sign-off on new commits using `git commit -s`. | Record each contributor's certification that they have the right to submit their contribution. |
| 2026-11-24 | Define feed schema v1 with integer-only canonical JSON and a digest over the normalized envelope excluding `feed_revision`. | Keep revision generation deterministic across languages and avoid a self-referential digest while leaving publication policy independent. |
| 2026-11-24 | Make a validated immutable local feed revision the runtime source of truth. | Cluster scans must remain reproducible and available when upstream pages change layout or become unavailable, while every rule retains official provenance and freshness. |
| 2026-11-24 | Make this GitHub repository the single application-development source. | Keep code, tests, generic packaging, releases, and development continuity together while private repositories only consume releases. |
| 2026-11-24 | Keep private operational state out of this public status document. | Cluster names, Vault details, runtime findings, and environment configuration belong to private deployment repositories. |
| 2026-11-18 | Supersede `1.5.0` with `1.5.1` without deploying `1.5.0`. | Reused Helm values exposed unsafe zero-valued defaults; the patch release preserves explicit bounds. |
| 2026-11-17 | Page Trivy lists and browse complete SBOM packages on demand. | Keep scan history and the main report bounded while allowing package-level inspection. |
| 2026-10-27 | Treat Kubernetes as the central compatibility axis and unknown evidence as non-green. | Compatibility claims must be evidence-backed and must not be inferred from absence. |

## Next concrete step

Connect ingestion to the raw document store and preserve multiple provider
snapshot generations while keeping the current runtime behavior. Then build
candidate revisions with semantic-regression tests and introduce the
`FeedReader` boundary and shadow comparison before controlled cutover.
Administrator proposal decisions and new Cilium or Kasten providers remain
follow-up work.
