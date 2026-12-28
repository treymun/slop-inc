# Save, civic and replay checks

Run these checks from an imported Godot 4.8 project. They use headless mode and temporary profile directories. The runner looks for Godot on PATH or in the standard local Windows installation. A GODOT environment variable or the --godot option can also point to the executable.

```text
python tests/run_foundations.py
python tests/run_foundations.py writer clock record
python tests/run_foundations.py office live field field_live
python tests/run_foundations.py workshop memory replay stats
python tests/run_foundations.py wire station
```

The civic clock tests isolate service permissions from world mechanics. Field tests run an extended calendar with constant external conditions through 44 different hearings. The live tests run the complete simulation on comparable seeds in every edition. They compare public filings, open routes, changes to later decisions, fallback availability, day gaps and the world random state. Simulation fixtures turn off personal cases to isolate these effects.

The writer tests cover generation recovery, malformed campaigns and idempotent completion receipts. The memory test builds a long personal record with a recovery on day 844, an absence, an afterword and simultaneous events. It checks that private testimony stays out of the public edition and that a chapter cannot show a map from its future. A replay must leave the player’s record and simulation unchanged. Observer campaigns are checked separately.

The workshop test exercises the SLOP1 import boundary, all authored starts, a long signed seed, editable follow-up dates, delayed and reward-free terms, incomplete drafts, read-through and separate saved versions. For a manual round trip, keep an unfinished draft and save a valid copy with evidence. Load and change that copy, save it again, then restore the unfinished one. Check that the original and changed versions remain playable. Imported Tape 02 handovers must leave the original discovery untouched.

The replay test uses staged campaign endings and a disposable archive to exercise the three result surfaces, the recording inspector, current and earlier service conditions, comparison, calendar jumps and documentary return focus at 130% scaling. It checks controls and state, not rendered pixels or actual sound. Also review the output on a graphics device using the game’s accessibility and volume options.

The wire test reads the day-zero editions of all 19 cases and sweeps 80 seeds for each of 439 starting locations across the three eras. It checks period language, street settings, alternates, private names, datelines, closure notices and investigator handovers. It also closes, silences and restores a civic service before attempting a public filing. A save round trip verifies the order of newspaper stories and the world random state. For a manual check, open Night Shift before editing a single line. Compare the hospital notice in the paper with the sealed document and check what a reprint can disclose.

The station test checks 18 scheduled editions across the three eras, every script cue, reading permissions, on-record answers, archived footage, temporary outages, a lost bureau, observer playback and the final sign-off. It injects an unissued correction, future bulletin and private attachment, then checks that none is aired. A real asset is optional for each new voice line. The caption and transcript checks run independently of playback.

The stats test exercises each World report page in every edition. It checks true spacing across thinned snapshots, publication delays, private letters, no-history saves, controller focus, chart magnification, roster sorting, search, links from a decision to the corresponding service at its actual date, and return to the original filing. For a visual check, review a late campaign at 130% text scale. Open the local service from a distant decision, move back to opening day, return to the filing, then locate it on the world map. The same person’s office should be visible in the list at both dates.

