# Changelog

All notable changes to this project are documented here. The format is based on
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project aims
to follow [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.0] - First tagged release

### Added
- Sound-event detection (`detect_events`) from short-time RMS energy, used to
  resolve label targets like `delete "bark" near 3s`.
- Evaluation metrics: preserved-region SNR, seam discontinuity and event
  precision/recall/F1, wrapped up by `evaluate_edit` / `EditReport`.
- A command-line interface: `apply`, `render`, `detect`, `evaluate`, `info` and
  `list-voices`.
- `mm:ss` and bare-second time forms, and `#` comments in scripts.
- Docs: architecture, design notes, DSL and API references; runnable examples.

### Changed
- `load_wav` now rejects multi-channel input unless `allow_downmix=True`.
- Renamed the internal `dsl.grammar` module to `dsl.timespec`.

## [0.0.2] - Editing core

### Added
- `AudioClip` operations: slicing, concatenation, gain, fades and a silence
  factory.
- 16-bit PCM WAV `load_wav` / `write_wav`.
- Signal generators (`synth`) and a named sound `palette`.
- The instruction language: tokenizer, time grammar and parser.
- `Editor` and `apply_script` for insert / delete / replace with click-free
  crossfades, plus an `EditManifest` describing the result.

## [0.0.1] - Initial scaffold

### Added
- `AudioClip`, the mono float32 clip container.
- `SoundEvent`, a labelled time-aligned region.
- Package scaffold, tooling and CI.

[Unreleased]: https://github.com/fayevans/sonoscript/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/fayevans/sonoscript/compare/v0.0.2...v0.1.0
[0.0.2]: https://github.com/fayevans/sonoscript/compare/v0.0.1...v0.0.2
[0.0.1]: https://github.com/fayevans/sonoscript/releases/tag/v0.0.1
