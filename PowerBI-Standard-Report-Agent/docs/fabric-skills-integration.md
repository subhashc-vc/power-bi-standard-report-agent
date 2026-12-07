# Fabric Skills and Tool Integration

This document records which existing skills, tools and MCP servers the **Power BI Enterprise Report Agent** reuses, what each can really do, and what was verified. No skill is duplicated in this repository: `.github/skills/` is intentionally empty so the agent always uses the installed originals.

> **Skill instructions are not execution capabilities.** A skill is a Markdown guide that tells Copilot how to do work. Work is only done by tools: a command-line program, an MCP server, a REST API or a script. Each section below separates the two.

## How verification was done

Inspected on the author's machine on 2026-12-07. "Verified" means a command ran and returned the stated result. "Not verified" means the item is documented by its skill or present in the tool list but was not exercised.

| Item | Status | Evidence |
|---|---|---|
| `powerbi-report-author doctor` | Verified | Returned ok with 57 visual types and 16 visual container objects |
| `powerbi-report-author scaffold --offline` | Verified | Created a minimal PBIP shell that self-validated with 0 errors |
| `powerbi-report-author validate` | Verified | Passed a valid test report and failed reports with an unsupported object (see `tests/test_validators.py`) |
| `powerbi-report-author catalog` and `formatting` | Verified | Used to confirm every property name in `config/visual-standards.json` |
| `powerbi-report-author preview` (Desktop or service) and screenshots | Not verified | Needs Power BI Desktop or a Fabric workspace; not exercised |
| Publish, upload, download (`management` mode) | Not verified, prerequisites missing | The skill uses `az rest` (or `fab`); Azure CLI was not found on this machine and GitHub CLI is not logged in |
| `powerbi-modeling-mcp`, `powerbi-authoring-local` MCP servers | Not verified | Tools are listed; they need a running Desktop model or a loaded project |
| `FabricIQ` MCP server | Not verified | Tools are listed; they need Fabric authentication and an existing published model |

## Skills and tools

### 1. `powerbi-report-cli` (Fabric plugin `skills-for-fabric`)

| Item | Detail |
|---|---|
| Location | `%USERPROFILE%\.vscode\agent-plugins\github.com\microsoft\skills-for-fabric\skills\powerbi-report-cli\SKILL.md` and its `references\` folder |
| Purpose | Report lifecycle: planning, design, authoring, preview and Fabric management of PBIR/PBIP reports |
| Required tools | The `powerbi-report-author` CLI (npm global, verified installed); for preview Power BI Desktop or a Fabric workspace; for management `az` or `fab` |
| Required permissions | Local files: none beyond the workspace. Fabric management: permission to read and write report items in the target workspace |
| Authentication | Local authoring: none. Fabric calls: `az login` with the Fabric API audience (`https://api.fabric.microsoft.com`) |
| Supported operations | `planning` (requirements, spec, approval gate), `design` (design brief), `authoring` (edit and validate PBIR, themes, filters, bookmarks, screenshots), `management` (upload, download, publish, rebind) |
| Verified executable operations | `scaffold`, `validate`, `catalog`, `formatting`, `expr`, `theme`, `preview-visuals`, `preview-pages` were available; `doctor`, `scaffold`, `validate`, `catalog` and `formatting` were run |
| Unsupported or unverified | Rendering previews and publishing were not verified here. It does not author semantic models or DAX. Legacy PBIR-Legacy reports are not supported for packing |
| How the custom agent uses it | Stage 3 planning and Stage 4 development. The agent loads the skill, reads the selected mode reference, and uses the CLI to discover properties and validate. It never enters `management` mode without explicit approval to publish |

### 2. `semantic-model-authoring` (Fabric plugin `skills-for-fabric`)

| Item | Detail |
|---|---|
| Location | `%USERPROFILE%\.vscode\agent-plugins\github.com\microsoft\skills-for-fabric\skills\semantic-model-authoring\SKILL.md` and `references\` |
| Purpose | Create, inspect and modify semantic models (DAX, metadata, AI readiness, reviews, refresh, permissions, deployment) in Fabric, Desktop or PBIP/TMDL |
| Required tools | A Power BI modeling MCP server for live or offline modes (`powerbi-modeling-mcp` is available), or direct TMDL file editing; `az` or `fab` for service APIs |
| Required permissions | Read for inspection; write on the model for changes; workspace permission for deployment |
| Authentication | MCP against Desktop: none. Fabric: Entra ID via `az login` for the Fabric or Power BI audience |
| Supported operations | Workflows: create-model, modify-model, review-model, optimize-for-ai, test-model, optimize-performance, manage-model. Display folders, descriptions, format strings, measures and relationships through the modeling tools or TMDL |
| Unsupported or unverified | The skill says it cannot edit a local Desktop model through REST, and that hidden objects are not security. Modeling MCP calls were not exercised in this session |
| How the custom agent uses it | Stages 2 and 5. The agent loads it before any model operation, inspects first, and changes the model only when authorized. Any change to RLS, relationships or business logic needs explicit approval |

### 3. `fabriciq` and the `FabricIQ` MCP server

| Item | Detail |
|---|---|
| Location | `%USERPROFILE%\.vscode\agent-plugins\github.com\microsoft\skills-for-fabric\skills\fabriciq\SKILL.md` |
| Purpose | Answer natural-language data questions over published reports and semantic models |
| Required tools | MCP tools `DiscoverArtifacts`, `ResolveFabricItem`, `GetReportMetadata`, `GetSemanticModelSchema`, `ValueSearch`, `ExecuteQuery` |
| Authentication and permissions | Fabric sign-in with read access to the report or model (build permission to query) |
| Supported operations | Discover artifacts, read report metadata and model schema, resolve entity values, run read-only DAX |
| Unsupported | Authoring measures, editing models, editing reports |
| How the custom agent uses it | Stage 1 and 2 only to learn what an existing published model or report contains and to sanity-check values. Results are never written into the model as definitions |

### 4. User skills in `%USERPROFILE%\.copilot\skills`

| Skill | Purpose | Execution capability | How the agent uses it |
|---|---|---|---|
| `powerbi-modeling` | Semantic modeling guidance (star schema, naming, relationships, RLS, descriptions) | Requires the Power BI Modeling MCP server for model access | Reference for Stage 2 and 5 together with `semantic-model-authoring` |
| `power-bi-dax-optimization` | DAX readability and performance guidance | None by itself (guidance) | Used when a measure needs optimization; results must not change |
| `power-bi-performance-troubleshooting` | Performance diagnosis guidance | None by itself; Performance Analyzer is run by a person in Desktop | Used for Stage 6 and performance standards |

### 5. MCP servers seen in this environment

| Server | Tools (names only, from the tool list) | Notes |
|---|---|---|
| `powerbi-modeling-mcp`, `powerbi-authoring-local` | `table_operations`, `column_operations`, `measure_operations`, `relationship_operations`, `dax_query_operations`, `security_role_operations`, `database_operations`, `connection_operations`, `model_operations`, `transaction_operations` and others | Both expose the same operation names. Read each tool's schema before calling. Treat `security_role_operations` as approval-required |
| `FabricIQ` | Listed in item 3 | Read-only data questions |
| `fabric-sqlendpoint` | `execute_query` | Not used by the agent |

The agent profile lists `powerbi-modeling-mcp/*` and `FabricIQ/*` in `tools`. Per GitHub's custom agent documentation, unrecognized tool names are ignored, so the profile still works where those servers are absent.

### 6. Other installed Fabric skills that may help (not integrated by default)

| Skill | Use only when the user asks for it |
|---|---|
| `git-integration-operations-cli` | Connecting a workspace to Git and syncing |
| `deployment-pipelines-authoring-cli` | Promoting between Dev, Test and Prod |
| `search-consumption-cli` | Finding items across workspaces when the workspace is unknown |
| `onelake-catalog-cli` | Governance and catalog curation |

## Capability map

| Capability | Skill (guidance) | Tool that executes | Verified here |
|---|---|---|---|
| Semantic model discovery and inspection | `semantic-model-authoring`, `powerbi-modeling` | `powerbi-modeling-mcp`, or reading TMDL files | TMDL parsing by `validate-semantic-model.py` was tested; MCP not |
| DAX development, measure creation | `semantic-model-authoring`, `power-bi-dax-optimization` | Modeling MCP or TMDL edits | Not exercised |
| Measure and table descriptions, display folders | `semantic-model-authoring` (optimize-for-ai) | Modeling MCP or TMDL edits | Checked by `validate-semantic-model.py` |
| PBIP creation | `powerbi-report-cli` | `powerbi-report-author scaffold` | Yes |
| PBIR editing, page and visual creation and formatting | `powerbi-report-cli` | File edits guided by `powerbi-report-author catalog` and `formatting` | Property lookup yes |
| TMDL editing | `semantic-model-authoring` (tmdl reference) | File edits | Parser tested |
| Report validation | `powerbi-report-cli` | `powerbi-report-author validate`, `scripts/validate-report.py` | Yes |
| Preview and screenshots | `powerbi-report-cli` | `powerbi-report-author preview` | No |
| Fabric workspace operations and publishing | `powerbi-report-cli` (management), `semantic-model-authoring` (manage-model) | `az rest` or `fab` | No; `az` not installed |

## How the agent invokes them

1. The agent profile instructs it to load the relevant skill by name before each stage. A skill must be read in full before its first command.
2. Execution goes through the shell (`powerbi-report-author`, `python scripts/...`), file edits, or MCP tools.
3. Every skill-based change is followed by `powerbi-report-author validate` and the repository validators.
4. Anything outside the verified list is reported as "not verified" in the delivery summary.

## Required approvals

Publishing, overwriting a report, changing a shared semantic model, changing security roles and changing business logic always need explicit approval. This follows the skills' own guardrails and `.github/copilot-instructions.md`.
