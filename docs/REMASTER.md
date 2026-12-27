# Slop Inc 7.0 for Windows

This is the current engineering guide. [Story campaigns](STORY_CAMPAIGNS.md) explains choices, locations and share codes. The older [handoff](HANDOFF.md) retains the original development history.

## Source and builds

Use Godot 4.8 stable with the matching Windows x86_64 release template. The project uses Forward+. The source tree needs the game assets but can omit the Blender sources for a normal build. From the repository root in PowerShell, run the following with Godot on PATH.

```powershell
New-Item -ItemType Directory -Force builds/win64
godot --headless --path . --import
godot --headless --path . --export-release "Windows Desktop" builds/win64/SlopInc.exe
```

The application name stays Slop Inc to preserve the user data directory. The release is one unsigned EXE containing its own PCK. Set the product version in project.godot and both four-part versions in the Windows preset. The menu reads project settings.

## Where things live

| Area | Entry point | Behaviour |
|---|---|---|
| Simulation | SimEngine, SimFlavor, StoryCampaign | Story decisions and rewards change the saved simulation. Only the UI pauses the clock. |
| Story writing | data/events/story_campaigns.json | Eight starting stories and an alternate opening. Keep IDs stable for existing saves. |
| Community tools | ScenarioWorkshop, ChallengeCode | Validated text and JSON with a SLOP1 share format. The authoring tool runs locally. |
| Play session | GameSession, MapDashboard | The session owns the clock, controls and overlay state. The dashboard draws meters, counters, legends and other map components. |
| Footage | EventTapeFeed, TapeMonitor, BulletinDesk | A shot is filed against its original day before autoplay settings, queue capacity or playback are checked. |
| Broadcasts | LiveRundown, LiveChannel, ChannelStage | The running order is built from the selected world. Each era uses a different stage. Playback stays independent of simulated time. |
| Map | WorldMapView, GlobeView, CountryInspector, CityWindow | The city window draws a stylized panorama from the current region and its condition. |
| Evolution | EvolutionScreen, TraitGraph, SpecimenViewer | The viewer renders the selected procedural mesh in an isolated viewport. Right-click toggles the illustrated slide. |
| Audio | AudioManager | Interaction cues use the effects volume. Dialogue and tape playback lower the score while active. |
| Endings and replay | CampaignResultScreen, WorldDossier, WorldLibrary | A story ending concludes its chapter. A simulation ending archives the world. A branch starts a separate run from an actual checkpoint. |

## Saves

Game data normally lives in `%APPDATA%/Godot/app_userdata/Slop Inc`. Keep the whole folder when moving a profile. New campaigns and tutorials use separate files under `user://saves/worlds`. Branch points live under `user://saves/checkpoints`. Older autosave.json files are recognized in place. SaveManager reads formats 1 through 3. The third format uses a JSON header and compressed state, with temporary writes and backup recovery. Keep the original profile if you intend to return to a 6.x executable.

The rolling feed is deliberately short. The library retains the full reports and joins them with the story history and footage IDs. The videos are installed once with the game. A pre-7.0 save can only recover reports that the old version kept.

Ordinary autosaves occur every 35 simulated days. Long-term branch points become less frequent over time. Story decisions have their own bookmarks. Loading an active save pauses play and presents any outstanding choice immediately.

## Regression checks

Use a dedicated PowerShell process with a temporary profile. These commands can create campaigns and write career progress.

```powershell
$env:APPDATA = Join-Path $env:TEMP ("SlopFixture-" + [guid]::NewGuid())
New-Item -ItemType Directory -Force $env:APPDATA
$env:SLOP_FIXTURE = "1"
godot --headless --path . --script res://tests/test_sim_smoke.gd
godot --headless --path . --script res://tests/test_world_library.gd
godot --headless --path . --script res://tests/test_archive_ui.gd
godot --headless --path . --script res://tests/test_stories.gd
godot --headless --path . --script res://tests/test_live_channel.gd
godot --headless --path . res://tools/remaster_probe.tscn
godot --headless --path . --script res://tests/run_balance_and_qa.gd -- --isolated
```

For graphics checks, pass an existing output folder, optional UI scale and optional `reduced` flag after `--` to `res://tools/remaster_probe.tscn` without `--headless`. The probe visits setup, a paused choice, the bulletin desk, the news programme, evolution, country view and journal. The optics probe renders all six models side by side. Check the output for shader or layout errors even if Godot returns success. Use a normal profile for export so the editor can find the templates.

## 7.0 release checks

The four campaign checks covered victory, defeat, reopening a route and resuming a save with pending events. All 320 automated runs completed without a timeout. The bots won 40 of 40 Casual games, 111 of 160 Normal games, 13 of 80 Brutal games and 2 of 40 Mega-Brutal games. These results describe scripted players with fixed strategies. The sweep ran before the final interface pass.

After polish, all five test scripts and the remaster probe passed. The story suite visited 36 authored paths and four extended custom endings. The media audit verified 72 camcorder tapes and 67 films, with 19,160 decoded frames and 25,322,606 audio samples. The Windows release booted with Vulkan on an AMD GPU. Loading the EXE as a Godot resource pack separately verified all 139 video streams, nine voice recordings, the opening menu and campaign navigation through a save and reload. Automated audio playback checks used the dummy audio driver.

## Rebuilding the footage

Use Blender 5.3.1 with the original models, character animation, textures and era sets under art_src/tapes. Install Python, PyAV, NumPy, OpenCV, Pillow and imageio-ffmpeg. A complete copy of the old assets/tapes and assets/tapes_1919 folders is the reference for source timing and sound. Keep this copy outside the project.

```powershell
python tools/tapes/batch_remaster.py --blender blender --negatives builds/negatives
python tools/tapes/finish_remaster.py builds/negatives --audio-root ../old-assets
python tools/tapes/audit_remaster.py --original ../old-assets
godot --headless --path . --import
```

The batch driver bounds Blender memory by starting a new process for each large cast and small groups of portraits. It skips completed negatives. The finishing script can also run alongside it with `--watch`. Use a new empty negatives folder when changing render settings. Remove only the affected shot's .conformed marker to redo its finishing pass.

The scene generator retains the original rig, timing, sets and camera path. The remaster preserves the source geometry and increases texture detail. Soft lighting, a filmic view transform and reduced camera shake precede the final grade. The default renders one 640×480 frame per two source ticks and interpolates between adjacent exposures. For a full 30 Hz negative set `TAPE_STEP=1` in the render environment. The release clips keep the original length and play at 30 fps or 18 fps. Theora picture is re-encoded, Vorbis audio is copied, and the thumbnail is selected from the finished shot. The audit decodes every video and checks its poster, dimensions, cadence, frame count and decoded audio against the source.

## Shipping a Windows update

Smoke-test the exported file in isolation. Check the main menu, one new world, a save round trip, map interaction and actual video playback. Record file size and SHA-256. Keep the asset name `SlopInc.exe` for the existing download link. Publish a versioned release only after the asset upload is verified. The site and browser build have a separate release process. A push to master touching tapes normally triggers Pages, so use a skip directive on a Windows-only release commit.
