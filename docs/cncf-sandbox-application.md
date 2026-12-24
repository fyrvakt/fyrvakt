# CNCF Sandbox application (draft)

This is our draft for the
[CNCF Sandbox application form](https://github.com/cncf/sandbox/blob/main/.github/ISSUE_TEMPLATE/application.yml).
The sections follow the order of the form so the answers can be copied over
when we submit. Review happens in pull requests like any other change.

Items marked **TODO** need a decision or personal details from the
maintainers. Progress on everything else is tracked in
[#1](https://github.com/fyrvakt/fyrvakt/issues/1).

The sandbox bot closes applications for repositories younger than six months.
The first commit was on 2026-11-06, so we can submit from 2027-05-06 on.

## Basic project information

### Project summary

Fyrvakt discovers what runs in a Kubernetes cluster and checks it against
official upstream compatibility statements, so upgrades are planned on
evidence instead of guesswork.

### Project description

Fyrvakt tells cluster operators which of their components are compatible with
the Kubernetes version they run today, or with the one they plan to upgrade
to, and shows the official upstream document behind every answer.

Before a Kubernetes upgrade, teams usually check by hand: the version skew
policy, the release notes of the container runtime and CNI, and the support
matrix of every operator and chart in the cluster. This information is spread
over many project pages in different formats, and it changes. Mistakes show up
as failed upgrades or as unsupported combinations nobody noticed.

Fyrvakt runs inside the cluster with read-only RBAC. It discovers the control
plane, nodes, container runtimes, workloads, images and CRDs by itself, so
nobody has to maintain an inventory file. It fetches compatibility statements
from official sources, for example the Kubernetes version skew policy,
containerd, CloudNativePG, Argo CD, Prometheus Operator, Talos and the
Kubernetes CSI sidecars, and stores each one with its URL, checksum and
retrieval time. Every detected component is then checked against the observed
Kubernetes version or a proposed one.

When there is no official evidence, or the evidence is too old, the result is
`unknown` or `stale`, never "supported". Results are available in a web
dashboard, a JSON API and as Prometheus metrics, so they fit into existing
dashboards and alerting.

### Project vs reference architecture

Fyrvakt is a reusable tool that any organization can install with Helm or
Kustomize. It is not a reference architecture. (Check the box.)

## Project details

| Field | Answer |
| --- | --- |
| Org repo URL | https://github.com/fyrvakt |
| Project repo URL | https://github.com/fyrvakt/fyrvakt |
| Additional repos | none |
| Website | https://github.com/fyrvakt/fyrvakt (**TODO:** replace if [#18](https://github.com/fyrvakt/fyrvakt/issues/18) gives us a website) |
| Roadmap | https://github.com/fyrvakt/fyrvakt/blob/main/ROADMAP.md |
| Contributing guide | https://github.com/fyrvakt/fyrvakt/blob/main/CONTRIBUTING.md |
| Code of Conduct | https://github.com/fyrvakt/fyrvakt/blob/main/CODE_OF_CONDUCT.md |
| Adopters | https://github.com/fyrvakt/fyrvakt/blob/main/ADOPTERS.md |
| Maintainers file | https://github.com/fyrvakt/fyrvakt/blob/main/MAINTAINERS.md |
| Security policy | https://github.com/fyrvakt/fyrvakt/blob/main/SECURITY.md |

**TODO:** ADOPTERS.md is still empty. The TOC looks at adoption, so we should
ask current users to add themselves before we submit.

### Roadmap context

The main piece of work is a versioned compatibility evidence feed
([design](https://github.com/fyrvakt/fyrvakt/blob/main/docs/evidence-feed.md)).
Today each Fyrvakt installation fetches and parses upstream pages itself. The
feed stores the exact source documents and the rules derived from them as
immutable, content-addressed revisions, so a scan stays reproducible when an
upstream page changes or is offline. Official upstream documents stay the
authority; the feed only makes them reproducible.

After that we want more providers (Cilium and Kasten are next), production
readiness work (high availability, database backup and restore) and a feed
that other tools can consume too.

### Standard or specification?

N/A. The feed format has a JSON Schema, but it is an internal contract, not a
standard we propose to others.

### Business product or service to project separation

**TODO:** Luis and Yanick to confirm. Suggested answer if it is true for both
employers: "This project is unrelated to any product or service."

### Dependency on paid cloud, community, and SaaS services

N/A. CI runs on GitHub Actions and images are published to GitHub Container
Registry, both free for public repositories.

## Cloud native context

### Why CNCF?

Fyrvakt only works if people trust where its answers come from. A neutral home
with open governance makes it easier for operators to rely on it, and for
other projects to help keep their entry correct.

Most of the projects Fyrvakt checks are CNCF projects. Being in the same
foundation gives us a direct line to their maintainers, for example to ask
them to publish compatibility information in a form that tools can read,
instead of us scraping documentation pages.

The project is young and has two maintainers. The CNCF would help us find
adopters and contributors. Each provider is small and self-contained, which
makes it a good first contribution for someone who knows a particular project
well.

### Benefit to the landscape

There are good tools that find deprecated APIs or outdated Helm charts. What
is missing is a tool that answers "is the combination I am running actually
supported, according to the projects themselves?" and shows the source for
every answer. Fyrvakt fills that gap and treats missing evidence as unknown
instead of guessing.

In the long run, the evidence feed could give the ecosystem a shared,
reproducible record of compatibility statements that other tools can build on.

### Cloud native 'fit'

Fyrvakt is a Kubernetes-native workload. It ships as a non-root container
image with a Helm chart and a Kustomize base, uses a read-only ClusterRole,
is configured declaratively, and exposes health endpoints and Prometheus
metrics. The chart includes a ServiceMonitor, a PrometheusRule and a Grafana
dashboard.

We see it in the Observability and Analysis area of the landscape, next to
tools that report on cluster state.

### Cloud native 'integration'

- **Kubernetes:** the only hard dependency. Fyrvakt reads inventory from the
  Kubernetes API and uses Kubernetes as the central compatibility axis.
- **Helm:** the recommended installation method.
- **Prometheus:** scrapes Fyrvakt's `/metrics`; alerts come with the chart.
- **Argo CD:** optional; Fyrvakt reads `Application` resources to group
  components by the application that deployed them.
- **CloudNativePG:** optional database for users, sessions and scan history.
- **Checked by Fyrvakt:** Kubernetes, containerd, CoreDNS, Argo CD,
  CloudNativePG, the OpenTelemetry Operator and Collector, and others,
  each against its official compatibility statement.

### Cloud native overlap

We do not know of a CNCF project that checks component compatibility against
upstream evidence. The closest is Kubescape, which scans clusters for
security and compliance issues but not for version compatibility.

Fyrvakt can also show security findings from Trivy Operator reports. Those
views only display what Trivy found; Fyrvakt does no scanning of its own. We
are discussing how much of this belongs in Fyrvakt in
[#15](https://github.com/fyrvakt/fyrvakt/issues/15).

### Similar projects

- [Pluto](https://github.com/FairwindsOps/pluto) and
  [kube-no-trouble](https://github.com/doitintl/kube-no-trouble) find
  deprecated or removed Kubernetes APIs in manifests and clusters. Fyrvakt
  does not look at API versions; it checks whether the installed components
  support a Kubernetes version.
- [Nova](https://github.com/FairwindsOps/nova) reports Helm charts with newer
  versions available. That tells you something is old, not whether it is
  compatible.
- [compatibility.fyi](https://compatibility.fyi) collects compatibility
  information on a website. Fyrvakt can use it as a fallback source when it
  links to official evidence, but it adds automatic discovery of what is
  actually installed.
- [Renovate](https://github.com/renovatebot/renovate) proposes version updates
  in Git. It does not know what runs in the cluster or whether the result is
  supported.

### Landscape

Not yet. We plan to add Fyrvakt once we have a proper logo
([#16](https://github.com/fyrvakt/fyrvakt/issues/16)).

### Insights

No.

## CNCF policies

- **Trademark and accounts, IP policy, project naming:** we agree (check all
  three boxes). The project was renamed from Kubit to Fyrvakt before applying
  so that it does not use the "kube" prefix
  ([#2](https://github.com/fyrvakt/fyrvakt/issues/2)).
- **Name uses "kube", "k8s" or another project's prefix or suffix:** N/A.
- **License exception:** N/A, the project is Apache-2.0.
- **Dependencies outside the allowlist:** **TODO:** N/A once
  [#35](https://github.com/fyrvakt/fyrvakt/pull/35) replaces psycopg
  (LGPL-3.0-only) with pg8000 (BSD-3-Clause). See
  [#6](https://github.com/fyrvakt/fyrvakt/issues/6).
- **Domain Technical Review:** **TODO:** link the Day 0 self-assessment from
  [#19](https://github.com/fyrvakt/fyrvakt/issues/19) when it is done.

## Contact information

**TODO:** application contact emails and the signatory table for the
Contribution Agreement. Decide whether we sign as individuals or whether an
employer sponsors the project. Personal details go into the form only, not
into this file.

## Additional information

### CNCF contacts

**TODO:** none yet.

### Additional information

The repository started as `lcontreras48/kubit` and moved to the `fyrvakt`
organization when the project was renamed. It is not a subproject of another
project. The maintainers work for two different organizations, as listed in
MAINTAINERS.md.
