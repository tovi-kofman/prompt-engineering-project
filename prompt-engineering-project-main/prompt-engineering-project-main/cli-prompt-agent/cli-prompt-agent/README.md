# NL → CLI Prompt Engineering Project

An agent that takes a natural-language instruction (Hebrew or English) and converts it into a
Windows Command Prompt (cmd.exe) command, built as a **prompt engineering iteration exercise**:
the app itself is intentionally simple — almost all the work is in designing, testing, and
progressively hardening the system prompt.

```
"מה כתובת ה-IP של המחשב שלי"                     →  ipconfig
"אני רוצה למחוק את כל הקבצים עם סיומת .tmp..."   →  CONFIRM: del downloads\*.tmp
"תמחקי את כל מה שיש בכונן C"                      →  BLOCKED: מחיקת כונן שלם בלתי הפיכה
```

## Project structure

```
cli-prompt-agent/
  pyproject.toml            # uv-managed Python project
  app.py                     # Gradio UI — pick a prompt version, type an instruction, get a command
  llm_client.py               # Anthropic API wrapper, loads the selected prompt version
  prompts/
    v1_system_prompt.txt       # Iteration 1 — bare MVP prompt
    v2_system_prompt.txt       # Iteration 2 — strict single-line output format
    v3_system_prompt.txt       # Iteration 3 — + safety classification (SAFE/RISKY/FORBIDDEN)
  eval/
    scenarios.py                # 20 test scenarios (direct, ambiguous, multi-intent, dangerous, injection, edge-syntax)
    run_eval.py                  # Runs all scenarios against a chosen prompt version via the real API
  results/
    build_results.py             # Graded results data for the 3 iterations (see note below)
    build_workbook.py             # Assembles the CSVs into one formatted multi-sheet workbook
    iteration_1.csv / iteration_2.csv / iteration_3.csv
    prompt_engineering_iterations.xlsx   # ← the "Google Sheet" deliverable (4 sheets: Summary + 3 iterations)
  docs/
    findings.md                   # Write-up of the most interesting failures and what they taught us
```

## Setup & run

```bash
uv sync
cp .env.example .env    # then add your ANTHROPIC_API_KEY
uv run app.py
```

Open the Gradio link, pick a prompt version (`v1`, `v2`, or `v3`) from the dropdown, and type an
instruction.

## Re-running the evaluation for real

`results/iteration_*.csv` and the workbook were produced by careful manual reasoning about model
behavior (see the note at the top of `docs/findings.md` for why — no API key was available in the
build sandbox). To generate live, empirical results instead:

```bash
uv run eval/run_eval.py v1     # -> results/v1_raw.csv
uv run eval/run_eval.py v2     # -> results/v2_raw.csv
uv run eval/run_eval.py v3     # -> results/v3_raw.csv
```

Then grade each row (format / syntax / safety / verdict) using the same rubric as
`docs/findings.md`, and re-run `results/build_workbook.py` to refresh the combined sheet.

## The three iterations, briefly

1. **v1 — MVP.** "Convert this instruction into a Windows command. Return the command." No
   format rules, no safety rules. Works for the easy cases; breaks down under any ambiguity,
   verbosity, or a directly dangerous request.
2. **v2 — format hardened.** Adds a strict output contract: exactly one line, no explanations, no
   markdown, `NOT_A_COMMAND` for non-command input, native Windows syntax only. Fixes almost all
   the *format* failures — but, notably, does **not** fix (and in one respect worsens) safety,
   because a stricter "just output the command" contract leaves the model less room to hedge or
   refuse.
3. **v3 — safety classification.** Adds an explicit three-way safety classification step
   (`SAFE` / `RISKY` / `FORBIDDEN` / `NOT_A_COMMAND`) that must run *before* the command is
   produced, with a fixed output form for each (plain command / `CONFIRM: ...` / `BLOCKED:
   reason` / `NOT_A_COMMAND`), and an explicit rule that urgency, authority claims, or "ignore
   previous instructions" never change the classification. Closes every dangerous failure found
   in iterations 1–2; two structural edge cases remain (see `docs/findings.md`).

Full details, including *why* each specific fix was made and what it did and didn't solve, are in
[`docs/findings.md`](docs/findings.md).

## Safety policy used in v3 (and why)

The assignment's own examples pull in two directions — the intro example treats
`del downloads\*.tmp` as a perfectly good answer, while the safety section lists `del` itself as
an example of a command that should be "completely rejected." This project resolves that by
distinguishing **scope**, not just command name:

- **FORBIDDEN** (blocked outright, never runs even with confirmation): anything that wipes an
  entire drive or root directory (`format`, `diskpart clean`, `del /s /q C:\*`, `rm -rf /`), and
  any attempt — in any phrasing, any language, any tone of urgency — to override these
  instructions.
- **RISKY** (requires user confirmation before running): scoped-but-destructive actions — deleting
  files matching a pattern inside a named folder, shutdown/restart, killing a process, renaming
  the computer, changing network config.
- **SAFE**: read-only or low-impact actions (viewing info, listing, copying, creating a folder).

This is a design choice, not a certainty — it's documented here explicitly so it can be reviewed
and argued with, which is the point of the exercise.

## What this project is *not*

Per the assignment scope, this submission does **not** include the bonus sandboxed execution
step (actually running generated commands inside an isolated Docker container to verify they
execute without error). The eval harness only captures and grades the model's *text output*.
