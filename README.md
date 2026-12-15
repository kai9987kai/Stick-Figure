# Stick Figure Alive — Evolution Studio v4.0

A self-contained, browser-based 2D character rig, procedural motion authoring and kinematic animation research workbench. Built with HTML, CSS, JavaScript and Canvas 2D. No runtime dependencies, API keys or installation.

**[Open the application source](index.html)** · **[Standalone v4 HTML](StickFigureAlive-EvolutionStudio-v4.html)** · [Previous v3 baseline](evolution-v4/baseline-v3.html)

## Features

- Original rig, two-bone IK, idle/walk/custom clips, playback and scrubbing, possession, foot planting, terrain, COM/balance, trails, beat reactor, pose mirroring, recording and v2 timeline JSON.
- Visual keyframe editor, undo/redo, pose library, eight seeded motion templates, interpolation, playback modes, motion layers and baking.
- Optional articulated IK, joint constraints, character scaling, adaptive pelvis, live rig diagnostics.
- v4 motion library (32 assets), sequence composer (24 shots), crossfades, preview and sequence baking.
- Motion smoothing, reversal, anatomical mirroring, resampling and deterministic candidate optimisation.
- Trajectory graphs, fidelity and discrete curvature metrics, root choreography and solved-joint telemetry.
- Full project JSON, compatible v3 export, target-motion CSV, solved-joint CSV, PNG and browser-supported video export.

## Quick start

```bash
git clone https://github.com/kai9987kai/Stick-Figure.git
cd Stick-Figure
python -m http.server 8000
```

Open http://localhost:8000/ or open `index.html` directly in a modern browser. Clipboard/video support depends on browser permissions and capabilities.

## Controls

Space: play/pause · R: reset · K: keyframe · P: possess · M: mirror · B: beat · C: COM · G: style clip. Drag hands, feet and head in possession mode; hold Shift while dragging feet to snap to terrain.

## Workflows and architecture

## New workflows
1. Select an existing clip or generate one with the v3 motion synthesizer. Open Motion library & sequence composer, name it and Store active motion. Set shot duration and requested crossfade, then Add selected clip. Repeat for other assets; reorder or remove shots as needed. Crossfades are capped at 45% of each adjacent shot's duration to prevent triple overlaps. Preview does not modify the original custom track; Exit preview restores the previous time and duration, paused. Bake sequence samples the composition at about 30 Hz (up to 2,000 keys), using linear interpolation. Undo restores previous custom keyframes, not playback settings or library edits.
2. Motion processing & trajectory analysis: select an operation, sample count (8–240) and strength. Analyze previews the processed coordinates and metrics without changing the active clip. Apply to custom track commits the result; the legacy custom-key undo/redo is available. For looped clips, sampling omits the duplicated endpoint; nonlooped clips include both endpoints. The analysis reports discrete second differences, coordinate fidelity RMS, and endpoint difference (not continuous acceleration or physical jerk).
3. Root motion & live telemetry: enable root choreography for a shuttle, jump arc or one-way trajectory. The kinematic root controller is smoothed, so the displayed body can lag the analytic path. Legacy walk foot locks are disabled while root choreography or sequence preview is active to avoid stale locks. This is not a physics simulation, and root trajectories are not baked into target-only clips. Enable solved-joint telemetry, play or step, then export CSV. The trace stores at most 3,600 samples; recorded time measures enabled simulation steps, not wall time. It contains 16 joints in canvas coordinates and five rig metrics, sampled at up to 30 Hz.
4. Save project JSON now includes an optional `evolution4` extension to the v3 project schema. Open project loads both v3 and extended files. Save v3-compatible project omits the extension. Original v2 timeline import/export, the old `StickFigureStudio` API and the two automation hooks remain supported. New API: `StickFigureEvolution` (`getProject`, `loadProject`, `sampleSequence`, `getAnalysis`, `getTelemetry`, `rootOffset`). The legacy `StickFigureStudio.getProject()` intentionally returns the old schema; use the new API for complete projects. Telemetry and temporary preview state are not persisted. Library limit: 32 clips, 12,000 total library keys, 24 shots, 60 seconds per sequence.


## Validation evidence

The supplied Chromium/Playwright results record 56 legacy checks, 43 new checks, 24 direct baseline scenarios and 96 identical public motion-state snapshots. The legacy suite also exercises 11 built-in solver checks. No uncaught browser exceptions were recorded in those runs.

- [Legacy regression results](evolution-v4/test-results.json)
- [v4 feature results](evolution-v4/v4-results.json)
- [v3/v4 parity results](evolution-v4/parity-results.json)

These are recorded local test results, not GitHub Actions results. Exact public-state comparisons are not proof of pixel-level parity or universal regression freedom. Root choreography is kinematic; the optimiser is a numerical candidate search, not a trained model.

### Reproduce locally

Install Python 3, Chromium (the scripts default to `/usr/bin/chromium`), Playwright and BeautifulSoup4.

```bash
python -m pip install playwright beautifulsoup4
python evolution-v4/build.py
python evolution-v4/test_v3_compat.py
python evolution-v4/test_v4.py
python evolution-v4/test_parity.py
```

The build script writes the standalone HTML in the repository root. The browser tests regenerate the three result JSON files and desktop, mobile and motion-analysis screenshots inside `evolution-v4/`. The original screenshots and distribution ZIP are not included in this source publication. The published source and original recorded results are byte-verified against the local v4 package.

## Repository layout

- `index.html` — primary v4 application and static entry point.
- `StickFigureAlive-EvolutionStudio-v4.html` — identical standalone v4 artifact.
- `evolution-v4/` — original upload, v3 baseline, v4 extension sources, documentation and test evidence.
- `actions-beat.json`, `actions-test.json` — existing automation input examples.
- `output/` — existing output artifacts.
- `LICENSE`, `CODE_OF_CONDUCT.md`, `SECURITY.md` — existing project policies.

## Automation

The legacy `advanceTime(ms)` and `render_game_to_text()` hooks remain available. The `StickFigureStudio` API maintains its prior project schema; `StickFigureEvolution` exposes extended project, sequence, analysis and telemetry APIs.

The existing input macros describe symbolic buttons and frame counts, with optional mouse coordinates; see [actions-test.json](actions-test.json) and [actions-beat.json](actions-beat.json).

## License and contributions

MIT; see [LICENSE](LICENSE). Contributions are welcome, particularly improved locomotion/contact constraints, richer animation tooling, reproducible motion metrics and cross-browser validation. Please follow the [Code of Conduct](CODE_OF_CONDUCT.md).

[Original repository README (archived)](evolution-v4/repository-readme-before-v4.md) · [Original v4 package notes](evolution-v4/README.md)
