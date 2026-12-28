# Slop Inc 8.0 • Windows engineering guide

See [the player guide](STORY_CAMPAIGNS.md) and [case files](CASE_FILES.md) for controls and player-facing rules. Earlier handoffs are historical records. The Windows game is the release target for this edition.

## Reproduce a build

Use Godot 4.8 stable, standard build, Forward+ and matching Windows x86_64 release templates. A normal compile uses the checked-in game assets. It does not need Blender, production inputs, Python or a network connection. The Windows preset embeds the PCK and excludes source art, development tools, tests, documentation and the site. Check the application version in `project.godot` and the two Windows resource versions in `export_presets.cfg` together.

Run in PowerShell from a clean checkout with the console build of Godot on PATH as `godot`. Install export templates in the usual user profile. Keep that profile for the import and export.

```powershell
New-Item -ItemType Directory -Force builds/win64 | Out-Null
godot --headless --path . --import
if ($LASTEXITCODE) { throw "Import failed" }
godot --headless --path . --export-release "Windows Desktop" builds/win64/SlopInc.exe
if ($LASTEXITCODE) { throw "Windows export failed" }
Get-FileHash -Algorithm SHA256 -LiteralPath builds/win64/SlopInc.exe
```

Inspect both logs for script errors even if the process returns zero. Test the standalone binary outside the project with a fresh profile. An editor session has an import cache and can hide an absent resource. The final EXE is unsigned. Its SHA-256 identifies one particular export.

## Data flow

| Responsibility | Entry points | Constraints |
| --- | --- | --- |
| Lifecycle | `src/scenes/GameSession.gd`, `src/core/SessionClock.gd`, `Orders.gd`, `ExitController.gd` | Six ticks per day. Stop dispatch on a blocking choice, focus pause or ending. Resume without a backlog. |
| Saved world | `src/sim/SimState.gd`, `SimEngine.gd`, `CampaignRecord.gd` | Keep the save independent of nodes. Order reports by publication and source sequence. Two reports can share a tick. |
| District work | `CivicOffice`, `CivicNetwork`, `CivicRules`, `FieldRoutes`, `FieldCrews`, `FieldCouncil` | The six-site network and the twelve paired routes have distinct duties. Resolve the same pending ID exactly once. A proposal, an arrival and a hearing can disagree. |
| Case work | `CaseCatalogue`, `CaseArc`, `CaseDesk`, `CaseInquiry`, `CaseRoutes`, `PrivatePost`, `data/events/cases` | Keep the working copy, filed copy, listener and evidence source distinct. Older cases retain their old schedule through `StoryCampaign`. |
| On air | `StationClock`, `SignalEdition`, `SignalDesk`, `SignalInterview`, `BulletinDesk`, `LiveChannel`, `LiveRundown`, `src/broadcast` | Build a frozen edition from public filings at the selected time. Seeking or replaying cannot publish information, advance the world or award credit. A story may be interrupted, held and resumed. |
| Campaign history | `WorldLibrary`, `CampaignMemory`, `WorldDossier`, `CareerLedger`, `AwardJournal` | Date reconstructed views and distinguish them from recorded footage. Branch from a checked state. Completing or reopening the same record must not duplicate a reward. |
| Presentation | `Print`, `Preferences`, `MapBindings`, `PadCursor`, `EvolutionScreen`, `TapeMonitor` | Controls in an open reader own their inputs. Return focus when it closes. Give time-dependent evidence an equivalent reading path. |
| Sound | `AudioManager`, `src/audio/ProgrammeScore.gd`, `ScorePlan.gd`, `LocationMix.gd` | Two gain ramps allow the score to change at a phrase boundary. Respect silence, local volume, background mute, transport hold and dialogue ducking independently. |

## Save compatibility

When an open campaign finds a newer verified save for the same slot, it preserves that slot and writes its session to a recovered copy. This check does not lock simultaneous file writes or merge career profiles from two running copies of the game. Use one running instance per profile.

The application name fixes the path at `%APPDATA%\Godot\app_userdata\Slop Inc`. Copy the entire folder while the game is closed before downgrading. On a first run with no current profile generations, the game can copy an earlier Clade Zero profile and autosave. A later launch must never resurrect that autosave after a finish.

- `profile.json` uses schema 2. The campaign envelope is 4, the simulation state is 3 and the record is 1. SaveManager reads campaign versions 1 through 4. An old world retains the records its original release actually stored.
- `saves/worlds` contains the runs. A completed run becomes its archive in the same slot. `saves/checkpoints` holds the source states for branches. Legacy `saves/autosave.json` is recognised in place. Photos are written to `photos`.
- `GenerationStore` checks the primary, backup and staged generations. Reading leaves the files intact. A damaged generation may fall back to a checked copy. A newer format or unreadable primary blocks writes. The campaign library can export the available copies to a fresh recovery directory.
- Ordinary automatic saves are spaced 35 simulated days apart. Decisions, service orders and exit have additional writes. Only offer a branch when its source world, decision and saved state agree. A completed archive precedes career credit. Retrying the award after an interrupted save uses its recorded receipt.

## Checks

The Python runner creates separate temporary profiles and captures the output of seventeen integrated probes. Run the complete set after a fresh import. To narrow a failure, supply probe names such as `writer field_live station case_recordings recovery audio`.

```powershell
python tests/run_foundations.py --godot (Get-Command godot).Source
```

Run these additional tests in a **separate PowerShell process**. They create test campaigns and exercise settings, save recovery, notifications and shutdown. Close that shell after the checks so APPDATA returns to the normal profile.

```powershell
$env:APPDATA = Join-Path $env:TEMP ("SlopFixture-" + [guid]::NewGuid())
New-Item -ItemType Directory -Force $env:APPDATA | Out-Null
$env:SLOP_FIXTURE = "1"
$checks = "sim_smoke","stories","cases","city_atlas","atlas_window","map_keys","studio","live_channel","plate","archive_ui","world_library","local_works"
foreach ($check in $checks) {
    godot --headless --path . --script "res://tests/test_${check}.gd"
    if ($LASTEXITCODE) { throw "Failed $check" }
}
godot --headless --path . --script res://tests/test_cases.gd -- branches
godot --headless --path . --script res://tests/test_cases.gd -- natural
godot --headless --path . --script res://tools/build_atlas_grid.gd -- --verify
godot --headless --path . --script res://tools/street_grain.gd -- --verify
godot --path . --audio-driver Dummy --script res://tests/test_live_channel.gd
```

The natural run advances the actual world clock. The branch run exercises reachable author decisions. The two checks complement a manual playthrough. A literal position comparison in the city test ignores labels and colours. Inspect the pictures from **both** cameras as well. In the live channel check, test a rapid open, dismissal during loading, held frames, an interruption, guide navigation and loss of transmission.

## Runtime and performance

See [Windows measurements and coverage](CHECKS_8.md) for one set of results and its limitations.

The release includes the application data. The city builder, edition, tape transport and studio all run locally. Static map data lives in `assets/map`. Use `tools/build_atlas_grid.gd` after changing region order, click geometry or rank rasters. The RG8 identifiers and boundary distances and R8 spread ranks reduce residency. Changing region order requires rebuilding both atlases. `tools/build_habitat.gd` lists its raster, checksum, channel order and invocation. `tools/street_grain.gd` generates the shared seamless street and sky sample.

- `AtlasWindow` bounds the part of the flat atlas visible through the globe. `CityNames` shares placement across projections. Test the date line, poles, viewport changes and the move to a selected country. A compressed day/night cycle is a lighting effect. Use the filing time for reports.
- `CityAtlas` chooses a place. `Streets` composes value arrays in a worker. `StreetScene` attaches the geometry on the scene thread. Ignore stale jobs after switching places. The two cameras observe one district. Country street targets shrink after closing. A broadcast illustration uses only the public location and conditions at filing time.
- `StudioLibrary` staggers the two BC7 presenter uploads while a reader is looking at a bulletin. The studio, lights and camera are mounted for the programme and released on close. Match each threaded resource request with a get, even on an early exit.
- A paused decoder can retain an exact frame while an interruption uses another player. Stop both on dismissal. Keep the ending and archive paths in tests when changing the decoder, audio focus or caption clock.

For a live sampling pass use the disposable profile above and an active renderer. Use a new profile for each resolution. The driver exercises both street cameras, closing and reopening, globe, evolution and broadcast.

```powershell
$env:SLOP_EDIT = "modern"
$env:SLOP_INSPECT_PASS = "high"
godot --path . --resolution 1920x1080 --audio-driver Dummy --script res://tests/performance.gd
```

Use `low` with `e1919` at 1280×720 and `med` with `e2019` at 1600×900 for the other passes. The log prints the actual window size. The frame intervals include presentation, CPU work, loading and vsync. Report peaks and transition time as well as the steady rate. Texture memory is the renderer's estimate. Compare like-for-like sessions on one machine. A user's first launch can also compile driver pipelines.

## Picture and sound

The 8.0 release has **84** video sources in `assets/tapes` and **68** film sources in `assets/tapes_1919`. The 139 original files, posters and catalogue entries are retained from 7.0. The thirteen new sources add 119.4 seconds of recording. They can be verified separately using the `case_recordings` probe.

| Production stage | Inputs and output |
| --- | --- |
| Adult cast | `tools/tapes/get_cast8.py` records sources and checksums. Keep `SLOP_HUMANS` outside the game. `cast_geo8.py` fits the bodies. `tools/station/cast.py` and `build_studio_cast.gd` create the six in-game studio roles using the exported meshes, textures, pose and facial channels. |
| Camera | `tools/tapes/stage8.py` directs Blender 5.3. `evidence8.py` dispatches the twelve additional shots. The separate Berlin inventory was made from a new ward take. Its case ID is `ns_berlin`. Preserve the independent evolution ID `ab_risen`. |
| Exposures | `expose8.py` queues one camera at a time outside the project under `SLOP_EXPOSURES`. Use a new take for revisions. `PLATE_TEST` selects review frames. The production transfer uses rendered frames with source-specific cadence. |
| Transfer | `field8.py` in the tapes folder and the scene sound modules mix original effects. `transfer8.py` adds the recording medium and encodes Theora and Vorbis. `cut8.py proof` produces a review copy. `print` and `check` validate a delivery and poster. Review the entire moving shot with sound before installing its receipt. |
| Music and location beds | `tools/audio/mix8.py` and `tools/audio/field8.py` use the production WAV takes and FFmpeg. Raw session files are outside the repository. The release uses the mixed Ogg recordings. The audio direction test checks the transport and settings. Listen separately for a clipped fade or a doubled bed. |
| Speech | `tools/station/beat_sheet.py` and `data/events/station_beats.json` provide timing. Never infer a recorded voice from a line of copy. Caption-only cues are intentional fallbacks. Verify the on-air caption and the written route for every piece of evidence. |

The artwork, final scores, videos and human data have separate provenance. See [asset credits](ASSET_CREDITS.md). A normal game build uses the installed masters and requires none of the private sound takes or intermediate renders.

## Release check

Verify a product build from committed source. Exercise the EXE by itself, including a new profile, a return to an existing campaign, the Night Shift inventory, a street, a programme and a clean window close. Keep captures and diagnostic saves outside the shipping project. Recheck all three eras, selected settings and the file library. Confirm the exact commit of the master branch and tag, include the Windows notes and checksum, publish the signed-off asset as `SlopInc.exe` and download it again through the public release link. Compare the byte count and SHA-256 with the tested build.

The site is maintained separately. For a Windows-only push affecting the Pages paths, keep the workflow skip directive on the tip commit. The historical [7.0 engineering notes](REMASTER_7.md) describe the earlier recording pipeline.

