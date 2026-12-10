# Fyrvakt Helm chart

This chart installs Fyrvakt with cluster-wide, read-only discovery permissions.
The default installation creates only native Kubernetes resources. Prometheus
Operator, Grafana sidecar discovery, Ingress, and CloudNativePG resources are
opt-in so the chart does not assume which operators exist in the cluster.

## Install

The chart defaults to the matching release image published by this repository:

```bash
helm upgrade --install fyrvakt ./charts/fyrvakt \
  --namespace fyrvakt --create-namespace \
  --set config.clusterName=my-cluster
```

Inspect all generated resources before applying them:

```bash
helm template fyrvakt ./charts/fyrvakt --namespace fyrvakt \
  --set config.clusterName=my-cluster
```

## Common configurations

Optional API readers and their RBAC rules can be disabled together:

```yaml
integrations:
  argocd:
    enabled: false
  trivyOperator:
    enabled: false
```

Prometheus is an output integration: it scrapes Fyrvakt. Enable the following
resources only when the Prometheus Operator CRDs exist in the target cluster.

Enable resources consumed by Prometheus Operator and a Grafana dashboard
sidecar:

```yaml
serviceMonitor:
  enabled: true
  labels:
    release: prometheus
prometheusRule:
  enabled: true
  labels:
    release: prometheus
grafanaDashboard:
  enabled: true
```

Use an existing PostgreSQL connection Secret:

```yaml
database:
  enabled: true
  existingSecret: fyrvakt-database
  existingSecretKey: database-url
  bootstrapAdmin:
    username: admin
    existingSecret: fyrvakt-bootstrap-admin
```

The `database-url` value must be a PostgreSQL connection URI with a user name,
for example `postgresql://fyrvakt:<password>@db.example:5432/fyrvakt?sslmode=verify-full`.
Fyrvakt accepts the `sslmode` (`disable`, `prefer`, `require`, `verify-full`)
and `sslrootcert` query parameters and rejects any other. The bootstrap
Secret must contain `bootstrap-admin-password` with at least 12 characters.
Credentials should never be committed to a values file.

To create a database through an already-installed CloudNativePG operator, use
`examples/values-cnpg.yaml`. CloudNativePG, backup policy, recovery tests, and
the required Secrets remain the cluster operator's responsibility.

## Upgrade and validation

```bash
helm lint ./charts/fyrvakt
helm upgrade fyrvakt ./charts/fyrvakt --namespace fyrvakt --reuse-values
helm test fyrvakt --namespace fyrvakt
```

Fyrvakt releases use SemVer tags in the form `vMAJOR.MINOR.PATCH`. The application
and chart versions remain aligned. Pushing a release tag validates the project
and publishes the packaged chart as a GitHub Release asset.

Important defaults and all application environment controls are documented in
`values.yaml`. Arbitrary Kubernetes `EnvVar` entries can be appended with
`extraEnv`, and `values.schema.json` catches common type and range errors before
an install.

Trivy report collection requests bounded Kubernetes list pages through
`config.securityReportPageSize`. Complete SBOM package browsing decodes only
the selected live report and is bounded by
`config.securitySbomLookupConcurrency`; the main report and retained scan
history continue to store only the bounded summary.

The default cache volume is `ReadWriteOnce`, so keep `replicaCount: 1` unless
you disable persistence or supply a storage class/access mode that supports all
replicas. The chart therefore defaults to `deploymentStrategy: Recreate` to
avoid multi-attach deadlocks during upgrades. Set it to `RollingUpdate` only
when the storage configuration permits the old and new Pods to mount at the
same time.

