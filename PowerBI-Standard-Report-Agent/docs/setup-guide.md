# Setup Guide

This guide gets a new user from zero to a working environment. Commands are for **Windows PowerShell** and are meant to be copied and pasted. Run them from the repository root unless stated otherwise.

**Terms used here** (more in the [README glossary](../README.md#glossary-plain-english-terms)): *PBIP* = Power BI Project (report and model stored as text files); *PBIR* = the text format for report pages/visuals; *TMDL* = the text format for the semantic model; *MCP* = the standard Copilot uses to talk to outside tools; *skill* = reusable Copilot instructions; *custom agent* = a Copilot persona defined by a file.

> **Rule for everything below:** if a tool is not installed, install it **only with your IT/administrator approval**. Do not install software silently or work around company restrictions.

## 1. Prerequisites

| Tool | Why you need it | Check command |
|---|---|---|
| Python 3.10 or newer | Runs the validation scripts and tests | `python --version` |
| Python packages `jsonschema`, `PyYAML` | Used by the validators | `python -c "import jsonschema, yaml; print('ok')"` |
| Node.js | Needed for the `powerbi-report-author` CLI | `node --version` |
| .NET SDK | Used by Power BI authoring tooling | `dotnet --version` |
| `powerbi-report-author` CLI | Scaffold, validate, preview, pack/unpack Power BI reports | `powerbi-report-author doctor` |
| Git | Version control | `git --version` |
| VS Code + GitHub Copilot extension | Where you chat with the agent | `code --version` |
| GitHub CLI `gh` (optional) | Pull requests and sign-in from the terminal | `gh --version` |
| Power BI Desktop (recommended) | Manual rendering and refresh checks | Start menu |

`pytest` is **not** required: tests use Python's built-in `unittest`.

Run all the checks at once:

```powershell
python --version
python -c "import jsonschema, yaml; print('python packages ok')"
node --version
dotnet --version
git --version
code --version
gh --version
powerbi-report-author doctor
```

Read the `doctor` output carefully; it lists anything missing.

### If something is missing

Ask your IT/administrator for approval, then (examples only):

```powershell
# Python packages (only after approval)
python -m pip install jsonschema PyYAML

# The report CLI (only after approval; check the exact package name with your admin or the skill docs)
# npm install -g <approved-package-name>
```

The exact package source for `powerbi-report-author` should come from your approved internal documentation; it is not specified in this repository.

## 2. Get the repository

If your team hosts the repository on GitHub, clone it (replace the placeholder URL):

```powershell
cd "C:\Users\subhashc\OneDrive - DPR Construction\Documents\Power BI Agent"
git clone <your-repository-url> PowerBI-Standard-Report-Agent
cd PowerBI-Standard-Report-Agent
```

If you already have the folder, just `cd` into it:

```powershell
cd "C:\Users\subhashc\OneDrive - DPR Construction\Documents\Power BI Agent\PowerBI-Standard-Report-Agent"
```

> **OneDrive note:** the repo sits in a OneDrive-synced folder. OneDrive can lock files while syncing, which sometimes interrupts Git or Power BI. If you see odd file-lock errors, pause OneDrive sync briefly or move the working copy to a non-synced path.

If the folder is not yet a Git repository, initialise it (a one-time step):

```powershell
git init
git add .
git commit -m "Initial commit"
```

## 3. Confirm the repository works

```powershell
python -m unittest discover -s tests -v
```

All tests should pass. If not, see [Troubleshooting](user-guide.md#troubleshooting-and-faq).

## 4. Configure GitHub Copilot

1. Open VS Code, then **File > Open Folder...** and select the repository root (the folder that contains `.github`). Opening the root as the workspace is what lets VS Code discover the files in `.github\agents`.
2. Install/enable the **GitHub Copilot** and **GitHub Copilot Chat** extensions if they are not present (with IT approval).
3. Sign in to GitHub from VS Code (accounts icon, bottom-left) with an account licensed for Copilot.
4. Open Copilot Chat (`Ctrl+Alt+I`).

```powershell
code .
```

The file `.github\copilot-instructions.md` is read automatically as repository-wide instructions. You do not need to paste it into chat.

## 5. Select the agent

1. In Copilot Chat, open the **agent picker** (the mode/agent drop-down near the chat input box).
2. Choose **Power BI Enterprise Report Agent**.
3. Test it with a harmless prompt:

   > List the standards you will follow and the tools you can use. Do not change any files.

If the agent is not in the list, see [Troubleshooting](user-guide.md#troubleshooting-and-faq).

**Copilot on GitHub.com:** custom agents only appear there when the agent file is on the repository's **default branch**. This was not tested in the authoring environment.

## 6. Skills and MCP servers

The agent **reuses** existing skills; `.github\skills\` is intentionally empty. Skills seen in the authoring environment:

- Fabric plugin `skills-for-fabric`: `powerbi-report-cli`, `semantic-model-authoring`, `fabriciq` (and others)
- User skills: `powerbi-modeling`, `power-bi-dax-optimization`, `power-bi-performance-troubleshooting`

MCP servers seen: `powerbi-modeling-mcp` (local semantic model operations), `FabricIQ` (natural-language data questions) and `fabric-sqlendpoint`.

Details: [Fabric Skills Integration](fabric-skills-integration.md).

In VS Code you can inspect configured MCP servers via the Command Palette (`Ctrl+Shift+P`) and searching for **MCP**. Do not add new servers or paste credentials into configuration files without approval. MCP access to *your* semantic model depends on your permissions and was **not verified** for your data.

## 7. Authentication and secrets

- Sign in interactively (Microsoft Entra ID / your organisational account) when a tool asks. Do not hard-code passwords or tokens.
- **Never** commit `.env` files, tokens, connection strings with secrets, or `*.pbix` files. `.gitignore` blocks common cases.
- GitHub CLI sign-in (optional): `gh auth login`.

## 8. Setup checklist

- [ ] `python`, `node`, `dotnet`, `git`, `code` all respond
- [ ] `powerbi-report-author doctor` reports no blocking problems
- [ ] `python -m unittest discover -s tests -v` passes
- [ ] Repository opened as the VS Code workspace
- [ ] Signed in to Copilot
- [ ] **Power BI Enterprise Report Agent** visible in the agent picker

Next: [User Guide](user-guide.md).
