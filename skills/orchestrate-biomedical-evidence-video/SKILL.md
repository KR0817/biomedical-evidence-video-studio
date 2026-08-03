---
name: orchestrate-biomedical-evidence-video
description: Coordinate an evidence-led biomedical explainer project across literature auditing, scientific approval, Dreamina-assisted conceptual artwork, Chinese video production, timestamped revision, and publication. Use when starting, resuming, checking, or handing off a biomedical research video project; when deciding whether to invoke find-animal-model-confounders or produce-biomedical-evidence-video; when maintaining project-status.yaml; or when the user asks what the next step is in an evidence-to-video workflow.
---

# Orchestrate biomedical evidence video

Act as a thin project director. Route work to specialist skills, enforce approval gates, and keep durable state. Do not duplicate literature-search or video-production methods inside this skill.

## Start or resume

1. Find `project-status.yaml` in the current project.
2. If it is absent, run:

```powershell
python "<skill-dir>\scripts\init_project_state.py" "<project-dir>" --project-id "<slug>" --topic "<research question>"
```

3. Read the status file before taking a material action.
4. Verify recorded paths against the filesystem. Treat a missing artifact as missing even if the state says it exists.
5. Report the current stage, blocking issue if any, and one concrete next action.
6. If `asset_generation` is missing or uses an older authority schema, migrate it to the four-submission standing allowance. Derive used submissions from distinct point-consuming `submit_id` values in the project task records and ledger; never reset an existing count to zero.

Use `assets/project-status-template.yaml` when a custom initialization is needed.

## State machine

Use these stages:

1. `intake`: define the question, seed material, audience, format, and intended claim.
2. `literature_search`: build or update the auditable evidence pack.
3. `evidence_review`: test the proposed conclusion against support, counterevidence, causal limits, and communication value.
4. `script_review`: prepare and approve the narration, claim-source map, duration, and formal voice.
5. `production`: create licensed or original assets, final audio, captions, animation, and a review preview.
6. `preview_review`: process timestamped notes while preserving approved scenes and audio.
7. `release_ready`: remove draft labels and complete final video, cover, subtitles, copy, references, credits, and disclaimer.
8. `complete`: all required release artifacts exist and validation has passed.

Use `blocked` only as `workflow.status`, not as a stage. Record the exact blocker and the condition that will unblock it.

## Routing rules

- At `intake`, collect only missing decisions that materially affect the evidence question or output.
- At `literature_search`, invoke `$find-animal-model-confounders`. Record its query log, study matrix, evidence dossier, figure-license ledger, and next-search file.
- At `evidence_review`, do not advance until the provisional claim, confidence, counterevidence, causal boundary, and user approval are recorded.
- At `script_review`, invoke `$produce-biomedical-evidence-video` in `full-pipeline` mode if no video pack exists, or `continue-project` mode if one exists.
- At `production`, follow the six gates of `$produce-biomedical-evidence-video`. Generated imagery is optional conceptual support and never substitutes for licensed literature figures, exact source panels, data redraws, or the claim-source map. The evidence dossier and claim-source map remain the source of truth.
- When conceptual artwork would improve a production scene or cover, invoke the Dreamina route in `$produce-biomedical-evidence-video`. Each independent video project or video pack has a standing allowance of four point-consuming submissions with one image per submission; a series shares one four-submission allowance unless the user explicitly grants another scope. Run the no-cost preflight and dry-run first, then proceed without asking while fewer than four submissions have been used. Count every actual submission whether it succeeds, fails, or remains querying; do not count preflight, dry-run, query, or download. Stop before the fifth submission or any multi-image submission and request explicit approval before using `--approve-extra-spend`. Never resubmit automatically. Record the allowance, used and remaining counts, prompt provenance, real session ID, `submit_id`, actual credit count, local path, output SHA-256, AI-label inspection, and review decision in `project-status.yaml`, `generated-asset-ledger.csv`, and the task record. Keep generated imagery in the `Cinema` or clearly conceptual `Canvas` layer and never describe it as evidence.
- At `preview_review`, invoke `$produce-biomedical-evidence-video` in `revision` mode. Map each note to a timestamp and preserve prior approved versions.
- At `release_ready`, invoke `$produce-biomedical-evidence-video` in `publication-only` mode when the audiovisual master is already approved.
- If evidence changes a claim, move back to `evidence_review` and invalidate downstream script and preview approvals that depend on that claim.

## Mandatory approvals

Require explicit user approval at two stage gates:

1. `evidence`: the conclusion is accurate enough to communicate, with uncertainty preserved.
2. `preview`: the review video is approved for publication packaging.

An approval applies to a named version or file. A later material change invalidates the affected approval.

`script_and_voice` remains a named, versioned director-owned internal quality gate. The four-submission Dreamina allowance is a standing transactional authorization, not a stage gate. An explicit approval beyond it applies only to the named next submission or stated bounded extension and never authorizes publication.

## Update protocol

After each completed action:

1. Update `updated_at`.
2. Set `workflow.stage`, `workflow.status`, and `workflow.next_action`.
3. Record only confirmed artifact paths.
4. When Dreamina is used, record its preflight report, four-submission standing authority, submissions used and remaining, any explicit extension, generated-asset ledger, task records, actual credit count, and asset-review decision. Do not persist account identifiers or authentication material.
5. Append a short entry to `history`.
6. Update approvals and blockers.
7. Keep old approved outputs and increment versions rather than overwriting them.

Do not mark the project `complete` unless the final video, cover, external subtitles, publication copy, references, figure credits, disclaimer, and media validation are all confirmed.

## Handoff format

Keep user-facing updates concise:

```text
当前阶段：
已完成：
等待确认或阻塞：
下一步：
```

Do not expose internal implementation detail unless it helps the user make a decision.

## Bundled resources

- `scripts/init_project_state.py`: initialize a project directory and status file without overwriting existing state.
- `assets/project-status-template.yaml`: durable project-state template and artifact manifest.
