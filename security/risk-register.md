# GestureFlow AI — Security Risk Register

## Assessment information

- Assessment date: December 5, 2026
- Scanner: Trivy 0.77.0
- Operating system: Debian 13.8
- Python version: 3.14.10
- Assessed image: gestureflow-ai:runtime-hardened
- Image scope: Headless computer vision inference and automated testing

## Security remediation summary

| Metric | Baseline | Current |
|---|---:|---:|
| Total findings | 349 | 299 |
| Critical | 1 | 1 |
| High | 74 | 62 |
| Medium | 123 | 103 |
| Low | 132 | 114 |
| Unknown | 19 | 19 |
| Python findings | 8 | 0 |

- Net findings removed: 50
- Overall findings reduction: 14.33%
- Python findings reduction: 100%
- Automated regression tests: 18/18 passed
- Restricted execution tests: 18/18 passed

## Risk GF-SEC-001 — libxml2 vulnerability

### Identification

- Vulnerability ID: CVE-2026-6653
- Package: libxml2
- Installed version: 2.12.7+dfsg+really2.9.14-2.1+deb13u3
- Scanner severity: Critical
- Reported NVD CVSS score: 9.8
- Vulnerability class: Use-after-free
- Status: Affected
- Risk status: Open — remediation deferred pending compatible fix
- Risk acceptance: Pending project owner approval

### Dependency investigation

The libxml2 package is required by libllvm19, which is part of the installed native graphics dependency infrastructure.

A simulated package removal demonstrated that removing libxml2 would also remove nine additional packages, including essential OpenGL and EGL libraries.

Direct removal is therefore unsuitable for the current architecture.

### Vendor assessment

The Debian Security Tracker classifies the issue as minor for Debian Trixie and indicates that no dedicated security advisory is planned for this release.

The configured stable repositories currently provide no newer candidate package.

### Compensating security controls

- Non-root container execution
- Read-only root filesystem during restricted execution
- Disabled network access during restricted execution
- All Linux capabilities dropped
- No-new-privileges enforcement
- Temporary writable filesystem
- Removal of pip and ensurepip from the active runtime filesystem
- Automated regression testing

### Residual risk

The affected native library remains installed. The intended headless testing workload does not require user-supplied XML processing, but complete vulnerability reachability has not been established.

Compensating controls reduce exposure but do not constitute a vulnerability fix.

### Remediation plan

1. Monitor official Debian security updates.
2. Evaluate compatible patched packages when available.
3. Investigate alternative native dependency architectures.
4. Rebuild and rescan the image following remediation.
5. Repeat automated and restricted execution tests.
6. Update this risk register with verified results.

### Review policy

Review weekly and before any public or commercial container release.

### References

- https://security-tracker.debian.org/tracker/CVE-2026-6653
- https://nvd.nist.gov/vuln/detail/CVE-2026-6653
- https://access.redhat.com/security/cve/CVE-2026-6653

## Assessment limitations

- Vulnerability findings are scanner-dependent and do not necessarily represent unique vulnerabilities.
- Zero detected Python findings does not establish complete Python security.
- Automated tests cover the implemented test cases, not every possible application behavior.
- Deleted package installers may remain in historical Docker image layers.
- The remaining operating system findings require continued monitoring and prioritization.
