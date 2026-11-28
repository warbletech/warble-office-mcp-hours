# Security Policy

## Supported versions

Security fixes are accepted for the latest commit on `master` of this repository and for released versions of Starling EX documented in `starling-ex/`.

## Reporting a vulnerability

Please **do not** open a public GitHub issue for security vulnerabilities.

Email **security@warblecloud.com** (or use the GitHub Security Advisories flow on this repository when enabled) with:

- A description of the issue
- Steps to reproduce
- Affected component (`assets/demo`, `starling-ex` operator MCP path, etc.)
- Your preferred contact handle

We aim to acknowledge reports within 5 business days.

## Scope notes

- Demo servers under `assets/demo/` are **reference / teaching** code. Do not expose them to the public internet without auth and network controls.
- Operator MCP write tools must remain behind Shadow Mode / OPA and API keys in any shared cluster.
