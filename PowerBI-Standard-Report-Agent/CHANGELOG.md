# Changelog

All notable changes to this repository are documented here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses [Semantic Versioning](https://semver.org/):

- **MAJOR** - a standard changes in a way that can make previously compliant reports fail.
- **MINOR** - new standards, templates or checks are added.
- **PATCH** - fixes and clarifications that do not change pass/fail outcomes.

See the [Governance Guide](docs/governance-guide.md) for the change-control process (pull request + changelog entry + version bump in `config\`).

## [Unreleased]

## [1.0.0] - 2026-12-07

Initial release.

### Added

- **Custom agent** `Power BI Enterprise Report Agent` in [.github/agents/power-bi-report.agent.md](.github/agents/power-bi-report.agent.md).
- **Repository-wide Copilot instructions** in [.github/copilot-instructions.md](.github/copilot-instructions.md).
- **Standards** `standards\01` to `standards\12` (Markdown) describing the enterprise report standards. See [standards/](standards/).
- **Machine-readable configuration** in [config/](config/):
  - `design-tokens.json` (colours, typography, spacing, validation thresholds)
  - `visual-standards.json`
  - `data-format-standards.json`
  - `approved-exceptions.json` (register of approved, expiring exceptions)
- **Power BI theme** `themes\enterprise-powerbi-theme.json` plus a local copy of the official report theme schema (`themes\schema\reportThemeSchema-2.160.json`).
- **Layout templates** (layout specifications, not complete PBIP projects), each with `layout.json` and `README.md`:
  `executive-dashboard`, `operational-dashboard`, `detailed-analysis`, `visual-component-library`.
- **Validation scripts** (Python):
  - `scripts\validate-report.py` - checks a PBIP/PBIR report against the standards.
  - `scripts\validate-semantic-model.py` - checks a TMDL semantic model.
  - `scripts\generate-compliance-report.py` - combines result files into `compliance-report.md` / `.json`.
  - Result statuses: PASS, FAIL, WARNING, NOT VERIFIED, NOT APPLICABLE. Compliance score uses only verified, applicable checks; coverage is reported separately.
- **Automated tests** in `tests\` using Python `unittest`.
- **Documentation**: README, [setup guide](docs/setup-guide.md), [user guide](docs/user-guide.md), [deployment guide](docs/deployment-guide.md), [governance guide](docs/governance-guide.md) and [Fabric skills integration](docs/fabric-skills-integration.md).
- **Placeholder folders** `reports\`, `mockups\`, `validation-results\` and `.github\skills\` (kept in Git with `.gitkeep`). `.github\skills\` is intentionally empty: existing Fabric and user skills are reused, not duplicated.
- `.gitignore` for Python caches, validation outputs, Power BI local cache files, `*.pbix`, secrets and OS/editor files.

### Known limitations

- Power BI Desktop rendering, publishing to Fabric and MCP semantic model access were not verified in the authoring environment and must be checked manually. See the "Verified vs assumed" section in the [README](README.md).

[Unreleased]: #unreleased
[1.0.0]: #100---2026-12-07
