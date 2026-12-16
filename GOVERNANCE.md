# Fyrvakt governance

This document describes how Fyrvakt is run: who can do what, how decisions
are made, and how people take on or hand back responsibility.

Fyrvakt is a small project. The rules below are kept short on purpose and
will grow with the project.

## Roles

**Contributors** are everyone who opens issues, reviews pull requests,
improves documentation, or submits code. No permission is needed to
contribute. See [CONTRIBUTING.md](CONTRIBUTING.md).

**Reviewers** are contributors who regularly review pull requests in an area
of the project they know well. Their approval counts towards merging, but the
final merge is done by a maintainer. Reviewers are listed in
[MAINTAINERS.md](MAINTAINERS.md) once there are any.

**Maintainers** are responsible for the project as a whole. They:

- review and merge pull requests,
- triage issues and plan releases,
- publish releases and handle security reports (see [SECURITY.md](SECURITY.md)),
- enforce the [Code of Conduct](CODE_OF_CONDUCT.md),
- keep this document and [MAINTAINERS.md](MAINTAINERS.md) up to date.

The current maintainers are listed in [MAINTAINERS.md](MAINTAINERS.md).

## Making decisions

Most decisions happen in the open on GitHub issues and pull requests, using
lazy consensus: a proposal goes ahead if no maintainer objects within a
reasonable time, normally five working days. Small changes such as bug fixes
and documentation need no waiting period and can be merged after one
maintainer approval.

If maintainers cannot agree, any maintainer can call a vote on the issue or
pull request. A vote passes with a simple majority of all maintainers and
stays open for at least five working days or until every maintainer has
voted. While the project has only two maintainers, both must agree.

The following always require a vote:

- adding or removing a maintainer,
- changing this document,
- changing the license or moving the project to another organization.

Fyrvakt aims to be vendor-neutral. Maintainers act in the interest of the
project, not of their employer, and we want maintainers from more than one
organization.

## Becoming a maintainer

There is no fixed checklist. A contributor is usually a good candidate after
they have made several meaningful contributions over a few months, reviewed
other people's work, and shown that they understand the project's rules,
especially that compatibility claims need official evidence.

Any maintainer can nominate a contributor by opening a pull request that adds
them to [MAINTAINERS.md](MAINTAINERS.md). The nominee confirms in the pull
request that they want the role, and the maintainers vote as described above.

## Stepping down

Maintainers can step down at any time by opening a pull request that moves
them to an "Emeritus maintainers" section in [MAINTAINERS.md](MAINTAINERS.md).

A maintainer who has not been active for six months will be asked whether
they want to stay. If there is no answer within a month, the other
maintainers can move them to emeritus by vote. A maintainer can also be
removed by vote for repeated violations of the Code of Conduct.

Emeritus maintainers are welcome back. They return through the normal
nomination process.

## Changing this document

Changes to this document are made by pull request and need a maintainer vote
as described above.
