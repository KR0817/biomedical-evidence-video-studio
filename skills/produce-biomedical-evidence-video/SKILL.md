---
name: produce-biomedical-evidence-video
description: Turn a biomedical evidence dossier, seed paper, or validated research conclusion into a cited Chinese animated explainer video and complete publication package. Use when creating or continuing medical research videos that require scientific claim mapping, a timed narration script, paper-figure licensing, optional Dreamina CLI conceptual illustration, Chinese TTS, Remotion animation, captions, keyframe review, audio and video QA, cover design, platform copy, references, and a medical disclaimer. Supports 60 to 180 second vertical evidence explainers and revision from timestamped review notes.
---

# Produce biomedical evidence video

Convert evidence into a publishable video without letting visual polish outrun scientific support. Use the evidence dossier as the source of truth and keep every numerical or mechanistic claim traceable.

## Entry modes

Choose one:

- `full-pipeline`: evidence pack to final release package;
- `continue-project`: inspect existing script, audio, Remotion source, and outputs before changing anything;
- `revision`: apply timestamped review notes, render a new version, and preserve prior approved work;
- `publication-only`: create cover, title, description, references, subtitles, and disclaimer from an approved final video.

If no adequate evidence pack exists, invoke `$find-animal-model-confounders` first. Do not silently replace literature review with a few convenient search results.

## Required deliverables

For a full pipeline, produce:

1. `project-brief.md`
2. `claim-source-map.csv`
3. `narration-script.md`
4. `storyboard.md`
5. `figure-license-ledger.md`
6. final narration audio and captions
7. Remotion source
8. review preview
9. final 1080 by 1920 video
10. cover image
11. platform copy, references, and disclaimer
12. external SRT subtitles

When generated illustration is used, also produce `generated-asset-ledger.csv` and versioned prompt or task records that preserve provider, operation, model, real session ID, `submit_id`, actual credit count, authorization mode, allowance submission number, local path, output SHA-256, AI-label inspection, and review decision.

Use `scripts/init_video_pack.py` to create a working pack and Remotion starter.

## Six quality gates

Do not skip a gate. Record approval or a concrete pass condition before continuing.

### Gate 1: evidence

Read the evidence dossier, study matrix, query log, and figure-license ledger. Build `claim-source-map.csv` with one row per spoken or displayed claim.

Require:

- exact strain, vendor, sex, age, intervention, comparator, and endpoint where relevant;
- primary-source support for every number;
- explicit separation of association, causal evidence, and hypothesis;
- counterevidence and animal-to-human limits.

If a claim changes during production, update the map and all downstream assets.

### Gate 2: script

Write for speech, not a manuscript abstract.

- Give each 5 to 9 second segment one cognitive job.
- Put the central caveat early.
- State the strongest number with its comparison group and time window.
- Preserve uncertainty in the spoken sentence, not only in footnotes.
- End with a concrete research or reporting recommendation.

Estimate duration, then generate temporary TTS and measure it. Audio duration, not character count, defines the timeline.

Create speech captions from the approved narration. Burned-in and external subtitles must reproduce the spoken wording; allow only explicit display-to-speech aliases such as `HLA-B27` for “H L A，B二十七.” Keep concise argument labels, scene titles, and takeaway phrases in a separate visual-label system. Never replace speech captions with summaries.

Do not revise spoken wording after animation timing without regenerating audio and timestamps.

### Gate 3: citations and assets

Read `references/citations-and-licensing.md`.

Use three visual layers:

- `Canvas`: code-native diagrams, data, labels, timelines, and causal structure;
- `Artifact`: paper figures and approved external assets;
- `Cinema`: restrained texture, depth, and transitions.

Use paper figures as evidence only when the license permits the intended reuse. Preserve authors, year, figure number, and license on screen or in release credits.

Use generated medical imagery only for conceptual illustration. Never present it as histology, experimental evidence, or anatomical ground truth. Prefer code-native charts for numerical findings.

When using the locally authenticated Dreamina CLI, read `references/dreamina-cli.md` and use `scripts/dreamina_adapter.py`. Run its no-cost preflight first and omit `--approve-spend` for the dry-run plan. Each independent video project or video pack has a standing allowance of four point-consuming submissions with one image per submission; the director may add `--approve-spend` without asking while the dry-run reports `default_allowance_eligible: true`. Every actual submission counts regardless of status. Preflight, dry-run, query, and download do not count. If the dry-run reports `extra_approval_required: true`, stop and ask the user before adding `--approve-extra-spend`; never add that flag silently. Never resubmit automatically after failure, and record actual credits rather than claiming a guaranteed pre-submit point cap. Keep generated art in the `Cinema` or clearly conceptual `Canvas` layer; it never satisfies a literature-figure or evidence gate.

### Gate 4: narration and timeline

Read `references/audio-and-timing.md`.

For Chinese TTS:

1. generate at least two voice auditions;
2. select the voice before final timing;
3. export a final high-quality audio file and timed caption data;
4. normalize only when needed.

Target final program loudness near -16 LUFS and true peak at or below -1.5 dBTP. Preserve a clean existing recording when it is already in a safe range.

Build shot boundaries from the final audio timestamps. Split burned-in speech captions at word boundaries or real acoustic pauses, normally into 1.5 to 3.5 second cues and never longer than 5 seconds without a documented reason. Do not overlap cues. Allow short J-cuts or L-cuts when they improve continuity, but keep captions synchronized to the spoken words.

Before rendering, run `scripts/validate_caption_sync.py` against the final caption JSON and the approved transcript generated from the same final audio. The command must pass. Use an alias JSON only for deliberate notation differences, not paraphrases.

### Gate 5: visual and motion

Read `references/visual-and-motion.md`. Invoke `$video-content-strategy` for visual translation and `$video-motion-references` for Remotion implementation when available.

Default specifications:

- 1080 by 1920;
- 30 fps;
- semantic colors that do not change meaning;
- readable subtitles inside the lower safe area;
- citations separated from subtitles;
- subtle transitions and no full-screen flashing wipes;
- one signature motion for the central claim, with the rest restrained.

Render low-cost stills at shot starts, middles, ends, and transition boundaries. Inspect them visually before full rendering.

### Gate 6: release

Read `references/release-qa.md`.

Render:

1. a 540 by 960 review preview;
2. a 1080 by 1920 final candidate after timestamped review;
3. a clean publication version without candidate or prototype labels.

Validate type checking, duration, resolution, frame rate, video stream, audio stream, packet readability, and loudness. Use `scripts/validate_video.py`.

Validate subtitle integrity separately: transcript equivalence, cue ordering, zero overlap, maximum cue duration, and program-duration bounds. Use `scripts/validate_caption_sync.py`; media validation alone cannot detect semantically mismatched subtitles.

Create:

- vertical cover;
- recommended title and alternatives;
- natural platform description;
- complete references;
- figure credits and licenses;
- medical disclaimer;
- external SRT using `scripts/captions_to_srt.py`.

## Revision protocol

When the user gives timestamped feedback:

1. preserve approved scenes and audio;
2. map each note to a shot, caption cue, or global system;
3. change the smallest scope that solves the problem;
4. render affected boundary and midpoint stills;
5. render a new versioned preview;
6. promote it to publication only after approval.

Do not treat "more animation" as "more motion." Add state change, comparison, or evidence progression. Reduce motion when it competes with comprehension.

## Versioning

Keep prior approved files. Use increasing version numbers:

```text
TOPIC_审片版_v2.mp4
TOPIC_正式发布版_1080x1920_v3.mp4
TOPIC_发布封面_1080x1920_v3.png
TOPIC_发布字幕_v3.srt
TOPIC_v3_发布文案.md
```

## Completion checklist

Before handoff, confirm:

- no draft, candidate, prototype, or internal label remains;
- all displayed numbers match the claim-source map;
- figure credits match the license ledger;
- generated art is clearly conceptual;
- every generated asset appears in `generated-asset-ledger.csv` with prompt provenance, real `submit_id`, actual credit count, local path, output SHA-256, AI-label inspection, and review decision;
- no generated asset is described as literature evidence, histology, patient photography, experimental output, or anatomical ground truth;
- every point-consuming Dreamina submission records its allowance number and authorization mode; submissions 1 through 4 contain one image each under the standing project allowance, while the fifth or any multi-image submission has a new explicit approval, and failed tasks are not automatically resubmitted;
- captions match final audio;
- burned-in speech captions reproduce the approved narration rather than summarizing it;
- argument labels and scene titles are stored separately from speech captions;
- caption-sync validation passes with zero overlap;
- transitions do not flash or obscure evidence;
- final video passes media validation;
- title and description do not overstate causality;
- disclaimer distinguishes animal evidence from patient care.

## Bundled resources

- `scripts/init_video_pack.py`: create templates and a Remotion starter.
- `scripts/captions_to_srt.py`: convert caption JSON to SRT.
- `scripts/validate_caption_sync.py`: reject caption summaries, overlap, excessive cue duration, and transcript drift.
- `scripts/validate_video.py`: validate streams, dimensions, duration, packets, and optional loudness.
- `scripts/dreamina_adapter.py`: safely preflight, dry-run, submit, query, download, and audit Dreamina conceptual artwork.
- `references/pipeline-gates.md`: detailed artifacts and pass conditions.
- `references/audio-and-timing.md`: TTS, timestamps, and loudness.
- `references/visual-and-motion.md`: evidence-led scene construction.
- `references/citations-and-licensing.md`: figure reuse and attribution.
- `references/release-qa.md`: preview, render, and publication checks.
- `references/dreamina-cli.md`: Dreamina authorization, spend boundary, prompt contract, session handling, provenance, and biomedical review rules.
- `assets/generated-asset-ledger-template.csv`: provenance and review ledger for generated conceptual assets.
- `assets/remotion-template/`: reusable vertical-video starter.
