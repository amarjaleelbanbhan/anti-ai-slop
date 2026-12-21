# Installing the Agent Skill

The skill is a folder, `skills/anti-ai-slop/`, with a `SKILL.md` and reference files. It has no scripts and no
dependencies.

## What was tested (2026-11-30, Windows 11)

| Check | Result |
|---|---|
| `python tools/skill/validate_skill.py skills/anti-ai-slop` (rules from Anthropic's docs: name, description, portable frontmatter keys, length, link depth, no scripts) | PASS, 0 warnings |
| `claude plugin validate .` (Claude Code 2.1.270, plugin manifest) | "Validation passed" (re-run 2026-12-01: passed) |
| Loading the skill in a live Claude Code session | **Not tested** |
| `claude plugin eval . --case "aas-*"` | **Not run**: the CLI was not logged in (`claude auth status`: `loggedIn: false`, checked again 2026-12-01). A different, agent-arm method was used for smoke tests; see `docs/EVALUATION-REPORT.md` |
| claude.ai upload, Skills API, other agents | **Not tested** |

## Install with the skills CLI

The [skills CLI](https://www.skills.sh/docs/cli) can discover the skill from this public repository. To preview the available skills without installing them:

```sh
npx skills add amarjaleelbanbhan/anti-ai-slop --list
```

To install this skill only, run:

```sh
npx skills add amarjaleelbanbhan/anti-ai-slop --skill anti-ai-slop
```

Choose the agent and install scope in the CLI prompts. The [skills.sh leaderboard](https://www.skills.sh/docs/faq) discovers skills through aggregate install telemetry; a working install command does not guarantee a listing. These are distribution instructions, not evidence that this skill improves an agent's output.

## Claude Code: personal (all projects)

```bash
git clone https://github.com/amarjaleelbanbhan/anti-ai-slop.git
# macOS / Linux
cp -r anti-ai-slop/skills/anti-ai-slop ~/.claude/skills/
```

```powershell
Copy-Item -Recurse anti-ai-slop\skills\anti-ai-slop $HOME\.claude\skills\
```

## Claude Code: one project
Copy the folder to `<your-project>/.claude/skills/anti-ai-slop/` and commit it.

## Claude Code: as a plugin

Install from this project's GitHub-hosted marketplace (Claude Code 2.1.292 or newer for the single command):

```sh
claude plugin install anti-ai-slop --marketplace amarjaleelbanbhan/anti-ai-slop
```

Alternatively:

```sh
claude plugin marketplace add amarjaleelbanbhan/anti-ai-slop
claude plugin install anti-ai-slop@amarjaleelbanbhan-tools
```

This is the project's own marketplace, not a listing in Anthropic's curated directory. See the [Claude Code publishing guide](https://code.claude.com/docs/en/plugins/create-marketplace) for how marketplace updates work.

## claude.ai (unverified)
Anthropic's docs say custom skills are uploaded as a zip in settings on paid plans with code execution enabled.
Zip the `anti-ai-slop` folder itself. The frontmatter uses only the keys documented as accepted outside Claude
Code (`name`, `description`, `license`, `metadata`).

## Other agents
The skill is plain Markdown with standard Agent Skills frontmatter. Agents that support the Agent Skills format
may load it, but **this has not been tested with any agent other than Claude Code's validator**, and no
compatibility is claimed. For an agent without skill support, you can paste `SKILL.md` into its instructions and
lose progressive disclosure.

## Running the skill's evals
Evals start real Claude sessions and use your plan or API credits. Record results in `docs/EVALUATION-REPORT.md`.

```bash
claude auth login            # once, in your own terminal
claude plugin eval . --case "aas-*" --runs 1 --trust-plugin --max-cost-usd 4 --json evals/reports/<date>-runs1.json
```

The `--case "aas-*"` filter matters. Without it, the runner also discovers the eval cases of the separate
`academic-writing-plugin/` plugin. To run those, see that plugin's `README.md`.

## Installing the academic-writing plugin
The separate `academic-writing-plugin/` plugin installs on its own, as its README describes:
`claude plugin install ./academic-writing-plugin` from a clone. This is not tested here.
