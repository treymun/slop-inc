> Earlier development record. For the current Windows build see [Slop Inc 8.0](REMASTER.md).

# Clade Zero — Development Backlog

Prioritized roadmap for post-v1.0 expansion:

1. **Windows Code Signing Pipeline** *(High)*: Sign `builds/win64/CladeZero.exe` with an Authenticode certificate so Windows Smart App Control / WDAC permits direct double-click launch on locked-down enterprise/consumer desktops.
2. **Additional Playable Archetypes** *(Medium)*: Data-driven schema in `data/archetypes/archetypes.json` and `evolution_tree.json` (`archetype_only` field) already supports drop-in archetypes — strong next candidates: *Parasite* (Symbiotic Camouflage) and *Prion* (Delayed Cascade / Neural Fog).
3. **Interactive World Events & Dilemmas** *(Medium)*: Periodic timed strategic choice modals (e.g., *Global Bio-Summit* or *Deep-Sea Cable Disruption*) offering risk/reward choices during midgame.
4. **Adaptive Multi-Stem Music Crossfader** *(Low)*: Smoothly crossfade between `menu_ambient`, `gameplay_tension`, and `endgame_crisis` based on real-time Research % and Stage transitions.
5. **Custom Scenario Editor & Mod Loader** *(Low)*: Expose user-editable JSON overrides from `user://scenarios/` directly in the Main Menu Scenarios tab.
6. **Localization Framework** *(Low)*: Extract UI strings and `news_templates.json` into Godot `.csv`/`.po` translation tables.
