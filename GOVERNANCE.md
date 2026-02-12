# Governance

SupplyChain-Integrity is maintained as an open collaboration with clear roles, decision processes, and accountability.

## Roles
- **Maintainers:** Own technical direction, review and merge contributions, cut releases.
- **Contributors:** Submit Issues and Pull Requests, improve docs, report bugs, and propose features.
- **Users:** Consume releases and provide feedback through Issues.

## Decision Making
- **Lazy consensus:** Changes proceed unless a maintainer raises a blocking concern within a reasonable time.
- **Escalation:** Unresolved blockers are discussed in Issues with a summary and proposed resolution path.
- **Security-sensitive changes:** Require maintainer review from at least two maintainers when modifying cryptography, policy evaluation, or signing logic.

## Release Process
- Per-module semantic versioning with tags scoped to each module directory.
- CHANGELOG entries are required for user-impacting changes.
- Releases must include: updated CHANGELOG, passing tests, and security review for critical paths.

## Code Ownership
- The canonical ownership is defined in [CODEOWNERS](CODEOWNERS); default owner: **@navinBRuas**.

## Communication
- Issues are the primary async channel for questions, proposals, and tracking work.
- Security reports follow [SECURITY.md](SECURITY.md).

## Amendments
Governance changes follow the same process as code changes: open a PR with rationale, allow for community review, and merge with maintainer approval.
