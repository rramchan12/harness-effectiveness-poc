# Real Agent Execution

`harness-poc/config/experiment.copilot.yaml` runs both PH and MH through GitHub Copilot CLI using:

- model `gpt-5.6-sol`;
- high reasoning effort;
- non-interactive autopilot mode;
- the CLI OS sandbox;
- the same restricted local coding-tool set for both harnesses;
- identical command permissions and budgets for both harnesses.

The runner passes the combined condition and task prompt through `.harness/PROMPT.md`, captures Copilot JSONL output, and requests a usage JSON file for token and AI-credit accounting.

Before a scored experiment:

1. Run `copilot login` if required.
2. Execute a one-repeat pilot.
3. Inspect `results/report.md` and each evidence folder.
4. Confirm hidden tests were unavailable to the agent.
5. Freeze the configuration and run the complete matrix.

The Minimal Harness remains **Freehand-inspired**, not Freehand: GitHub Copilot CLI still supplies its own built-in tools, system instructions, context management, and runtime behavior.
