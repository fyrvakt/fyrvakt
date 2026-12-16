# Roadmap

This roadmap shows what maintainers are working on now, what comes next, and
what is planned later. It has no dates; priorities can change. Detailed
implementation state lives in
[`docs/DEVELOPMENT_STATUS.md`](docs/DEVELOPMENT_STATUS.md), and work is tracked
in [GitHub issues](https://github.com/fyrvakt/fyrvakt/issues).

## Now

- **Versioned compatibility evidence feed**
  ([#4](https://github.com/fyrvakt/fyrvakt/issues/4),
  [design](docs/evidence-feed.md)). The feed schema v1, canonical encoding, and
  content-addressed raw document store are in place. Current work connects
  ingestion to the raw document store and keeps multiple provider snapshot
  generations without changing runtime behavior.
- **CNCF Sandbox readiness**
  ([#1](https://github.com/fyrvakt/fyrvakt/issues/1)): governance, community,
  and application documents.

## Next

- Build deterministic candidate feed revisions with golden and
  semantic-regression tests.
- Introduce the `FeedReader` boundary and run the feed in shadow mode next to the
  direct providers, reporting differences without changing results.
- Administrator decisions for source proposals and a source-specific parser gate,
  so that a stored URL alone can never create a compatibility result.
- Direct Kubernetes compatibility coverage for Cilium and Kasten, backed by
  official evidence.

## Later

- Controlled cutover to the evidence feed with a direct-provider rollback path.
- Feed publication: scheduled generation, approval-based promotion, OCI
  publication, verification, retention, and rollback procedures.
- Production readiness: high availability, PostgreSQL backup, restore, and
  upgrade design, resource sizing, and a migration plan for pre-1.6
  deployments.

## Open questions

- Scope of the Trivy security views
  ([#15](https://github.com/fyrvakt/fyrvakt/issues/15)).
- Feed decisions that need maintainer approval, listed under
  [Open decisions](docs/evidence-feed.md#open-decisions) in the feed design.
