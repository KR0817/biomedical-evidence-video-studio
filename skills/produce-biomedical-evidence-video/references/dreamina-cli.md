# Dreamina CLI conceptual-art adapter

Use Dreamina only as an optional conceptual-art provider for biomedical video production. Keep literature figures, data, citations, and code-native diagrams as the evidence layer.

## Authorization boundary

- Treat installation, OAuth login, account switching, and web authorization as user-controlled actions.
- Run `scripts/dreamina_adapter.py preflight` without generation approval; it does not consume generation points.
- Omit `--approve-spend` to produce a dry-run plan.
- Treat each independent video project or video pack as having a standing allowance of four point-consuming submissions, with at most one image per submission. A series shares one allowance unless the user explicitly grants another scope.
- After a reviewed dry-run reports `default_allowance_eligible: true`, the director may add `--approve-spend` without interrupting the user. The flag remains a deliberate CLI execution guard, not a new approval request.
- Every actual submission counts against the four whether it succeeds, fails, or remains `querying`. Preflight, dry-run, query, and download do not count. A retry or regeneration is a new submission.
- Before the fifth submission or any submission requesting more than one image, stop and request approval. Add `--approve-extra-spend` only for that explicitly approved submission or stated bounded extension.
- Keep `--max-images 1` for the standing allowance. Never retry a failed submission automatically.
- Record actual `credit_count` after completion. The CLI does not expose a reliable pre-submit price estimate, so do not describe `--max-images` as a guaranteed point cap.

## Preflight

On Windows, pass the user's Git Bash executable when `dreamina` is not on the Windows PATH:

```powershell
python scripts/dreamina_adapter.py preflight `
  --bash-exe "D:\Study\Git\bin\bash.exe"
```

Require a passing version, `user_credit`, and `text2image -h` check. Do not persist `user_id`, OAuth material, cookies, device codes, or authorization URLs in the project.

Run current CLI help before adopting a new model or parameter. The locally validated interface supports `text2image`, `image2image`, ratios including `9:16`, explicit `resolution_type`, 1 to 10 generated images, sessions, polling, and `query_result`.

## Project setup

- Create one Dreamina session per video project and record the real numeric ID in `project-brief.md`.
- Use session `0` for the first minimal test if no project session exists.
- Never copy placeholders such as `123456` or `你的_submit_id` into executable commands.
- Store outputs under `assets/generated/dreamina/` or the project-equivalent generated-art directory.
- Use a separate project output directory for each allowance scope; the adapter derives the used count from task records and the ledger in that directory.
- Include `generated-asset-ledger.csv` in the source pack whenever generated imagery is used.

## Dry run and generation

Write the prompt to a UTF-8 file for long or versioned prompts, then preview the plan:

```powershell
$sessionId = 0  # Replace with the real project session ID after session creation.

python scripts/dreamina_adapter.py generate `
  --bash-exe "D:\Study\Git\bin\bash.exe" `
  --prompt-file prompts/EP01-cover.txt `
  --session $sessionId `
  --model-version 5.0 `
  --ratio 9:16 `
  --resolution-type 2k `
  --generate-num 1 `
  --max-images 1 `
  --episode-id EP01 `
  --scene-id cover `
  --purpose "editorial cover background" `
  --output-dir assets/generated/dreamina
```

For submissions 1 through 4, when the dry-run reports `default_allowance_eligible: true`, repeat the reviewed command with `--approve-spend` without asking again. The adapter submits once, saves the raw task record, downloads immediately when the task already succeeded, and updates the allowance number in the ledger.

When the dry-run reports `extra_approval_required: true`, stop. After the user explicitly approves the next submission, repeat the reviewed command with both `--approve-spend` and `--approve-extra-spend`. Do not use the extra flag as a persistent bypass.

If the task remains `querying`, query later without resubmitting:

```powershell
$submitId = "copy the real submit_id from the task record"

python scripts/dreamina_adapter.py query `
  --bash-exe "D:\Study\Git\bin\bash.exe" `
  --submit-id $submitId `
  --output-dir assets/generated/dreamina
```

## Biomedical prompt contract

Ask for editorial or conceptual imagery and state what it must not imitate. Prefer prompts that specify:

- the conceptual subject and relationship;
- the visual register and semantic colors;
- phone-first composition and title/subtitle safe areas;
- no embedded words, numbers, plots, paper panels, histology, patient photography, or experimental readouts;
- no claim that the result is anatomical ground truth.

Use `image2image` only with rights-cleared local references. Do not upload confidential patient data, unpublished figures, restricted manuscripts, access-controlled assets, or material whose provider upload terms are unresolved.

## Review gate

Inspect every downloaded image before storyboarding or release:

1. Confirm it reads as conceptual rather than clinical or experimental evidence.
2. Check whether anatomy-like detail could mislead and reject or relabel it when necessary.
3. Check title, citation, and subtitle safe areas at phone scale.
4. Record whether a provider AI label is visibly present; do not make automatic label removal part of the workflow.
5. Record `accept`, `revise`, or `reject` in the ledger and keep the output SHA-256.
6. Preserve the platform-facing generated-content disclosure required by the current publication context.

Generated imagery never satisfies the original-literature-figure gate and never replaces a source panel, data redraw, or code-native quantitative chart.

## Failure handling

- On `ret=1001` or another parameter failure, inspect real session IDs and current help; do not resubmit blindly.
- On `querying`, save `submit_id` and use the query command later.
- On `fail`, record the failure as one used submission. Diagnose it and prepare a new dry-run; never resubmit automatically.
- On login or permission errors, stop and return control to the user for manual account authorization.
- Keep raw CLI diagnostics in the task record, but omit account identifiers and authentication material from handoff packages.
