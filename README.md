# Power BI standard report agent

A GitHub Copilot custom agent that organizes and documents Power BI semantic models stored as Power BI Project (PBIP) files using TMDL. It groups measures and columns in meaningful display folders and adds descriptions for measures, calculated columns, and calculated tables without intentionally changing their behavior.

## Get started

1. In Power BI Desktop, save your report as a Power BI Project (`.pbip`) and use TMDL format for its semantic model. Back up your work before making changes.
2. Put the PBIP project and its associated report and semantic model folders in a GitHub repository. Do not commit credentials or sensitive data.
3. Copy [the agent profile](.github/agents/power-bi-standardization.agent.md) into `.github/agents/` in that repository's default branch. The agent in this repository is not automatically available in your other repositories.
4. Open that repository in a supported GitHub Copilot environment, select **Power BI Standardization**, and give it a task. For Copilot on GitHub, assign an issue to Copilot and select the agent. Availability depends on your Copilot access and environment.

Example request:

> Review the PBIP semantic model in this repository. Organize measures and calculated columns into meaningful display folders and add descriptions to all measures, calculated columns, and calculated tables. Preserve existing behavior and explain anything that needs my confirmation.

Review the changes, then open the project in Power BI Desktop and check the model, refresh, and representative report visuals before publishing. The agent cannot guarantee correctness without access to the actual data and Power BI runtime.

## What it does

- Inspects the model, existing naming patterns, dependencies, and available business context before changing metadata.
- Applies meaningful, consistent display folders where supported and writes descriptions based on the actual expressions and context.
- Preserves calculations, security, relationships, and report bindings. It flags uncertain business meanings or potentially breaking changes for review.
- Summarizes changes, assumptions, and validation that still needs to be performed.

This agent edits project files; it does not directly edit a `.pbix` file, deploy a report, or access a Power BI tenant. To work with an existing `.pbix`, open it in Power BI Desktop and save a separate PBIP copy first. If your model uses a different serialization format, ask the agent to explain the limitation rather than assuming it can convert the model safely.

For details on custom agents, see [GitHub's custom agent documentation](https://docs.github.com/en/copilot/reference/custom-agents-configuration).
