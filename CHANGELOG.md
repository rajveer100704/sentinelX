# Changelog: SentinelX Core

All notable changes to this project will be documented in this file.

## [0.2.0] - 2026-04-22 (Product Stable)
### Added
- **Product-Grade SDK**: High-level `SentinelX` wrapper for simple `.chat()` usage.
- **CLI Tool**: New `sentinelx` command for terminal-based chat and health checks.
- **Zero-Config Mode**: Modular architecture now supports operation without Redis or Ollama.
- **Real-World Examples**: Added `/examples` for Slack bots and Support Agents.
- **Benchmark Proofs**: Documented 37x reduction in safety incidents via the Control Plane.

### Changed
- **Modular Restructuring**: Moved core logic to `sentinelx.core` and infra to `sentinelx.infra`.
- **Packaging**: Migrated to PEP 517 standard (`pyproject.toml`).

## [0.1.2] - 2026-04-21 (Hardened)
### Added
- **Dual-View Safety**: Separated PII detection (raw) from Adversarial detection (normalized).
- **Graceful Fallback**: Implemented OpenAI -> Ollama failover logic.
- **Strict API Contract**: Enforced `timeout_budget_ms` and `status` in all traces.

### Fixed
- Character-corruption bug during PII normalization.
- Late-binding mock conflicts in the test suite.

## [0.1.0] - 2026-04-18 (Initial Core)
- **Initial MVP**: Basic Gateway, Router, and Prometheus metrics.
- **Policy Engine**: YAML DSL for simple rule enforcement.
