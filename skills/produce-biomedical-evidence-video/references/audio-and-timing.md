# Audio and timing

## Voice workflow

1. Clean the approved narration for TTS without changing scientific meaning.
2. Create auditions with two contrasting Mandarin voices.
3. Check pronunciation of model names, Latin letters, genes, cytokines, percentages, and mathematical symbols.
4. Select the voice and regenerate the entire final narration.
5. Convert to WAV when the animation or editor benefits from uncompressed audio.
6. Generate timestamps from the same final output.

Edge TTS is suitable for reproducible Mandarin narration. FFmpeg is suitable for conversion, loudness measurement, muxing, and integrity checks.

## Timing rules

- Use audio timestamps as the master timeline.
- Start a visual change just before or at the noun or number it explains.
- Hold important data after it is spoken.
- Avoid changing the main visual during a dense citation or limitation sentence.
- Use captions as speech support, not as an extra paragraph.
- Avoid overlapping cues unless the delivery genuinely overlaps.

## Two text systems

Keep two independent systems:

1. **Speech captions** reproduce the approved narration. They are accessibility and synchronization content, not summaries.
2. **Argument labels** compress the claim for the visual layer, such as “疾病阶段” or “启动 ≠ 治疗.” Store them in scene data or JSX, never in the speech-caption array.

A short argument label may remain on screen while several speech-caption cues advance below it.

For burned-in Mandarin subtitles:

- split at word boundaries, punctuation, or acoustic pauses from the final audio;
- target 1.5 to 3.5 seconds per cue;
- permit up to 5 seconds only when the phrase cannot be split cleanly;
- use no more than two lines;
- show the cue about 50 to 100 ms before the first audible word when needed;
- hold about 100 to 200 ms after the last word when it does not collide with the next cue;
- never overlap adjacent cues.

Do not infer synchronization from sentence-level VTT alone. Spot-check the final audio waveform or word-boundary events, especially around numbers, abbreviations, and sentence transitions.

## Loudness

For speech-led short video:

- integrated loudness target: approximately -16 LUFS;
- true peak ceiling: -1.5 dBTP;
- preserve natural speech dynamics;
- do not normalize a clean track merely to hit an exact decimal.

Measure the final muxed file, not only the source WAV.

## Caption JSON

Use:

```json
[
  {
    "start": 0.1,
    "end": 4.8,
    "text": "第一句字幕。"
  }
]
```

Times are seconds. Keep cues ordered and inside the video duration.

## Required validation

Run before every review or final render:

```bash
python scripts/validate_caption_sync.py \
  captions.json final-narration.vtt \
  --aliases caption-aliases.json \
  --duration 90
```

Omit `--aliases` when display text exactly matches spoken text. Alias files may map standard notation to pronunciation, for example:

```json
{
  "HLA-B27": "H L A，B二十七"
}
```

The validator must fail when:

- captions summarize instead of reproducing narration;
- cues overlap or are unordered;
- a cue is longer than 5 seconds;
- a cue exceeds the program duration.
