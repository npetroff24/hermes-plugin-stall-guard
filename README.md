# stall-guard

A [Hermes Agent](https://github.com/NousResearch/hermes-agent) plugin: **keeps a turn going when the model announces its next step and then stops.**

```
model:  "Timings are closed. I am writing REPORT.md now."   ← zero tool calls
without the plugin: the turn ends, the agent looks "done but idle", you have to type "continue"
with the plugin:    Hermes replies "continue", and the model issues the tool call
```

## Why

Weaker and free models routinely end a turn on a narration line instead of a tool call. Measured on a real session (`muse-ember-1.1-free`, 2026-12-09):

| | value |
|---|---|
| turns that died on a narration | **5 of 21** live replays (24 %), matching the database estimate (17–18 %) |
| what the provider returned | a normal completion: `finish_reason=stop`, 36–41 output tokens, no errors, no stream cut |
| Hermes' built-in stall guard | **0 hits** — its pattern is English-only (`let me now`, `I will now`) and breaks on a dot inside a filename (`REPORT.md`) |
| the "continue" nudge turning narration into a tool call | **5 of 5** |

The mechanism already exists in Hermes; what was missing is recognising non-English narration.

## How it decides

A local rule, no models, no network, nothing leaves the machine:

1. the reply is shorter than 400 characters;
2. its **last sentence** (so a dot in `REPORT.md` cannot break the match) contains a first-person action verb — "I will now write", «пишу», «собираю», «escribo», «作成します»;
3. the reply does not end with a question and contains no instruction to the user ("tell me", "send", "press", «скажи», «скинь», «если»).

## Languages

| status | languages |
|---|---|
| **verified against real session data** (26 live and historical narrations + 29 genuine answers) | `ru`, `en` |
| beta: table and smoke tests ship, disabled by default | `uk`, `es`, `pt`, `fr`, `de`, `it`, `nl`, `pl`, `cs`, `ro`, `el`, `sv`, `tr`, `ar`, `he`, `fa`, `hi`, `vi`, `th`, `id`, `zh`, `ja`, `ko` |

**25 language tables** in total; only the verified pair is enabled out of the box (`languages: ru,en`). Beta languages are validated on the smoke examples in the test suite only — enable them one at a time and watch `agent.log` for false positives. Adding a language is one block in `rules.py`: a trigger list plus a list of user-directed words.

## Settings

| key | default | meaning |
|---|---|---|
| `languages` | `ru,en` | comma-separated language codes |
| `max_nudges` | `5` | absolute cap on consecutive nudges per session chain |
| `max_idle_nudges` | `2` | how many nudges in a row may produce no tool calls before giving up |
| `mode` | `both` | `both` / `pre_verify` / `inject` — which seam to use |
| `nudge_text` | built-in | custom nudge text (the `[stall-guard]` prefix is added automatically) |

## How it nudges (two seams, both supported)

1. **`pre_verify`** — the sanctioned Hermes hook: return `{"action": "continue", "message": ...}` and the turn continues. No network, no permissions, no extra requests. Limitation: the hook only fires in turns where the agent **edited files** — measured at 57 % of such stalls.
2. **`post_llm_call` + `inject_message`** — covers the rest: it queues a "continue" message and the agent takes one more turn. On gateway/desktop sessions this needs permission:

```bash
hermes config set plugins.entries.stall-guard.allow_gateway_injection true
```

Both paths are bounded by `max_nudges`, and the plugin recognises its own nudge line, so a chain cannot loop.

## Install

```bash
hermes plugins install npetroff24/hermes-plugin-stall-guard
hermes plugins enable stall-guard
# gateway/desktop sessions: allow the second seam (see "How it nudges")
hermes config set plugins.entries.stall-guard.allow_gateway_injection true
```

Without the last line, Hermes refuses the extra "continue" turn on gateway/desktop sessions, so only stalls in turns that edited files get nudged. The plugin then logs one `WARNING` with this command. In Hermes 1.0.x the classic CLI also runs through a local gateway and needs it too.

To check it fired, look for `stall-guard: narrated next step with no tool call` in `~/.hermes/logs/agent.log`.

## What is verified

* `hermes plugins validate` — every gate, including "register() ran in isolation" and "declared hooks — matches registrations".
* 93 tests (`pytest tests`): real session strings, all beta languages, nudge caps, host refusal, malformed input.
* Wide corpus from `state.db`: the rule fires on 47 of 360 text stops after a tool result and on 17 of 535 ordinary answers — on inspection 15 of those 17 were genuine narrations too (real false-positive rate ≈ 0.4 %).
* Live runs on `muse-ember-1.1-free` (Hermes 1.0.0, two runs, file-writing tasks):

| run | nudges | what happened | result |
|---|---|---|---|
| 1 | 1 | "t02.txt is created — checking." → stop | continued, created all 5 files, 20 tool calls, 45 s |
| 2 | 2 | "b.md written — checking it with a separate terminal call." → stop; then the same for "c.md" | continued both times, created all 4 files, 18 tool calls, 34 s |

Such turns show up in the transcript as `finish_reason=verify_hook_continue`.

## Disclosure (what this plugin does with your data)

* **Network:** no network calls at all. Turn text never leaves the machine.
* **Files:** nothing is read or written outside the plugin's own directory; state lives in process memory.
* **Commands:** no shell commands are run.
* **Background processes:** none.
* **Credentials:** none are read or required.
* **Hermes surfaces:** public hooks only — `pre_verify` and `post_llm_call` (plus `ctx.inject_message` for the second seam). No core patching, no private methods.

## How it differs from `turn-completion-nudge`

The catalog already has a plugin with the same goal — `turn-completion-nudge` (ether-btc). It solves the problem with an **external scoring model**: turn text is sent to OpenRouter / Amos, it is dormant by default (`send_turn_text: false`) and needs an API key. `stall-guard` uses local language tables: zero network calls, zero cost per turn, works offline. These are different trade-offs, not a drop-in replacement.

## License

MIT.

---

Русская версия: [README.ru.md](README.ru.md)
