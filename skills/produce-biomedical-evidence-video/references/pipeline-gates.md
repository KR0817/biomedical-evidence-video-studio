# Pipeline gates

## Contents

1. Evidence gate
2. Script gate
3. Asset gate
4. Audio gate
5. Visual gate
6. Release gate

## 1. Evidence gate

Inputs:

- evidence dossier;
- study matrix;
- query and exclusion log;
- figure-license ledger.

Pass conditions:

- central claim has primary-source support;
- the main counterargument is represented;
- numerical claims include comparison, age or time point, and endpoint definition;
- causal language matches study design;
- exact model identity is known.

Output: `claim-source-map.csv`.

## 2. Script gate

Pass conditions:

- opening establishes the problem within 8 seconds;
- every sentence has one evidence or narrative purpose;
- no screen citation is expected to repair an overstatement in narration;
- specialist terms are pronounceable and defined by context;
- final recommendation follows from the evidence;
- temporary TTS falls within the requested duration.

Output: `narration-script.md` plus timed caption JSON.

## 3. Asset gate

Pass conditions:

- each paper figure has a stable source and license decision;
- third-party panels are identified;
- non-open figures are redrawn or cited without reproduction;
- generated imagery carries no experimental measurement;
- code-native charts use numbers from the claim-source map.

Output: approved asset list and `figure-license-ledger.md`.

## 4. Audio gate

Pass conditions:

- voice selected from auditions;
- pronunciation checked for strains, genes, cytokines, symbols, and abbreviations;
- pauses align with visual emphasis;
- final duration is fixed;
- captions are generated from the same final audio.

Output: narration WAV or high-quality audio, caption JSON, optional SRT.

## 5. Visual gate

Pass conditions:

- each shot adds information that narration does not already carry;
- semantic colors remain stable;
- citations do not collide with subtitles;
- data and association diagrams remain readable on a phone;
- transitions are calmer than the scenes they connect;
- keyframes and boundaries have been visually inspected.

Output: review preview.

## 6. Release gate

Pass conditions:

- timestamped review notes resolved;
- no internal labels remain;
- final render passes media checks;
- cover remains legible at thumbnail size;
- references and figure credits are complete;
- disclaimer is present;
- final filenames are versioned and descriptive.

Output: publication video and release package.
