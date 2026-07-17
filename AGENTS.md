# MyClaw — Agent instructions

## Project

A LangChain-based CLI agent (agent mode) + QQ bot (gateway mode). Entry: `main.py`.

## Setup

- Requires Python 3.13.3+ (`.python-version`)
- Package manager: `uv` (has `uv.lock`; `pyproject.toml` is the source)
- Deps install: `uv sync`
- Configuration file: `config.json` at repo root (gitignored). Template:
  ```json
  {"openai": {"api_key": "", "base_url": "", "model": ""}, "qq": {"appid": "", "secret": ""}}
  ```
- `config.py` resolves all paths relative to its own directory (`BASE_DIR`). Do not change CWD assumptions.
- On Windows, `config.py` runs `chcp 65001` and wraps stdio with `utf-8` TextIOWrapper.

## Running

```powershell
# Interactive CLI mode:
uv run python main.py agent

# QQ bot gateway mode:
uv run python main.py gateway
```

## Architecture

| File | Role |
|------|------|
| `main.py` | Entrypoint; dispatches to `agent_mode` or `gateway_mode` based on CLI arg |
| `agent.py` | `MyClaw` class: wires `ChatOpenAI` + tools + `SkillManager` into a LangChain agent |
| `tools.py` | 4 tools: `read_file`, `write_file`, `list_dir`, `execute_shell` |
| `skills.py` | `SkillManager`: scans `skills/*/SKILL.md` for YAML front matter, injects into system prompt |
| `config.py` | Color codes, config loader, UTF-8 fixes |
| `test_cf_ai_gateway.py` | Standalone Cloudflare AI Gateway test (uses `openai` SDK, not part of app) |

## Skills

- Place custom skills under `skills/<name>/SKILL.md` with YAML front matter (`name`, `description`).
- The agent loads skills at startup and includes them in the system prompt as a markdown table.
- Skill scripts go in `skills/<name>/scripts/`. The agent must `cd` into the skill directory before executing.
- Bundled skill: `skills/qweather/` (weather via QWeather API; needs `QWEATHER_API_KEY` and `QWEATHER_BASE_URL` env vars).

## Tools (LangChain `@tool`)

- `read_file(path)` - UTF-8 only
- `write_file(path, content)` - creates parent dirs automatically
- `list_dir(path)` - prefix `[DIR]`/`[FILE]`
- `execute_shell(command, timeout=30)` - Windows shell, utf-8, returns stdout+stderr. Default 30s timeout.

## Agent quirk

- `agent.chat()` appends to `self.messages` across calls. Call `agent.reset()` to clear context.
- Uses `langchain.agents.create_agent` (not the legacy `initialize_agent`). System prompt is baked into `create_agent`.
- Response handling in `main.py` checks `list`, `dict`, `None`, and raw string types separately.

## Notes

- No test runner configured; there are no formal tests in the project.
- `.gitignore` includes `config.json` — never commit credentials.
- `test_cf_ai_gateway.py` is a standalone script (not part of the app). Run with `uv run python test_cf_ai_gateway.py`.
- The project uses `qq-botpy` for QQ bot integration (gateway mode only).