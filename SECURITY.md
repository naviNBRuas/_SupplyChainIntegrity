# Security Policy

## Reporting vulnerabilities
Please report security issues privately to the maintainers via [email/issue tracker].

Do not disclose vulnerabilities publicly until a fix is available.

## Scope
- Cryptographic primitives and signature verification
- Input validation and injection risks
- Dependency vulnerabilities in pinned packages
- Supply chain integrity of build/release artifacts

## Response
- Acknowledgment within 48 hours
- Fix and release timeline communicated
- CVE assignment if warranted

## Secure development practices
- All crypto uses well-audited libraries (cryptography, ed25519)
- Constant-time comparisons for signature verification
- Input validation on all external data
- Dependency scanning in CI
- Signed releases with attestations
