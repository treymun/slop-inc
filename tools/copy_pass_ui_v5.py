"""v5 UI copy pass: plain labels for new players (one-off migration script, kept for reference).

Run from repo root:  PYTHONUTF8=1 python tools/copy_pass_ui_v5.py
"""

import io
import re

missing = []


def edit(path, pairs, optional=False):
    s = io.open(path, encoding="utf-8").read()
    for a, b in pairs:
        if a not in s:
            if not optional:
                missing.append((path, a[:60]))
            continue
        s = s.replace(a, b)
    io.open(path, "w", encoding="utf-8", newline="\n").write(s)


edit("src/scenes/CampaignSetup.gd", [
    ('make_section_header("DIFFICULTY PROTOCOL"', 'make_section_header("DIFFICULTY"'),
    ('make_section_header("STRAIN DESIGNATION"', 'make_section_header("NAME YOUR PLAGUE"'),
    ('placeholder_text = "Enter outbreak name..."', 'placeholder_text = "Give it a name"'),
    ('.text = "CAMPAIGN SEED"', '.text = "SEED"'),
    ('make_section_header("GENETIC MODIFIERS (UP TO 1 PER SLOT)"', 'make_section_header("GENES  ·  OPTIONAL, ONE PER ROW"'),
    ('.text = "HOVER OR SELECT A MODIFIER"', '.text = "PICK A GENE"'),
    ('"Equip up to three optional genetic modifiers to tailor Mutagen economy, transit vectors, or environmental resilience."', '"Genes give your plague a head start. Hover one to see what it does. Win games to unlock more."'),
    ('.text = "ACTIVE ARCHETYPE"', '.text = "SELECTED"'),
    ('"Cure Speed %.0f%%   •   Starting Bonus +%d MP   •   Score %.2f×"', '"Cure speed %.0f%%   ·   +%d starting DNA   ·   score ×%.2f"'),
])
edit("src/scenes/CampaignSetup.gd", [
    ('"CATALYST SLOT"', '"DNA"'), ('"VECTOR SLOT"', '"TRAVEL"'), ('"ADAPTATION SLOT"', '"SURVIVAL"'),
    ('"MUTATION"', '"MUTATION"'), ('"RESILIENCE"', '"TOUGHNESS"'),
], optional=True)

edit("src/scenes/GameSession.gd", [
    ('.text = "SELECT STARTING COUNTRY"', '.text = "WHERE DOES IT START?"'),
    ('"Click any nation on the globe to place Patient Zero, or pick from the directory below."', '"Click a country on the map, or pick one from the list."'),
    ('make_section_header("POPULAR ORIGINS"', 'make_section_header("POPULAR STARTS"'),
    ('placeholder_text = "Filter 182 countries..."', 'placeholder_text = "Search countries"'),
    ('.text = "CAMPAIGN PAUSED"', '.text = "PAUSED"'),
    ('.text = "RESUME CAMPAIGN"', '.text = "RESUME"'),
    ('.text = "SAVE PROGRESS"', '.text = "SAVE"'),
    ('.text = "OPTIONS & CONTROLS"', '.text = "OPTIONS"'),
    ('.text = "SAVE & EXIT TO MAIN MENU"', '.text = "SAVE AND QUIT TO MENU"'),
    ('.text = "POP ALL"', '.text = "GRAB ALL"'),
    ('sub.text = "Undetected"', 'sub.text = "Nobody has noticed yet"'),
    ('.text = "DEAD: 0"', '.text = "0 DEAD"'),
])

edit("src/scenes/CampaignResultScreen.gd", [
    ('.text = "MODIFIERS UNLOCKED:   "', '.text = "NEW GENES UNLOCKED   "'),
    ('.text = "CAMPAIGN REPLAY"', '.text = "REPLAY"'),
    ('make_section_header("CAMPAIGN MILESTONES"', 'make_section_header("HOW IT HAPPENED"'),
    ('"%s (%s • %s) — %s"', '"%s  ·  %s  ·  %s.  %s"'),
])

edit("src/scenes/MainMenu.gd", [
    ('make_section_header("ARCHETYPE RECORD"', 'make_section_header("BY PATHOGEN"'),
    ('make_section_header("SIMULATION & GEOGRAPHY"', 'make_section_header("MAP DATA"'),
    ('make_section_header("ARTWORK, AUDIO & TYPOGRAPHY"', 'make_section_header("ART, SOUND AND TYPE"'),
    ('"MUTAGEN HARVESTED"', '"DNA COLLECTED"'),
])

edit("src/ui/CountryInspector.gd", [
    ('.text = "GOVERNMENT RESPONSE"', '.text = "GOVERNMENT"'),
    ('make_section_header("INFECTION CURVE"', 'make_section_header("INFECTED OVER TIME"'),
    ('make_section_header("TRANSIT CORRIDORS"', 'make_section_header("CONNECTED TO"'),
])
edit("src/ui/CountryInspector.gd", [
    ('"HEALTH WATCH"', '"ON WATCH"'), ('"HYGIENE DRIVE"', '"HANDWASHING"'), ('"QUARANTINES"', '"QUARANTINE"'),
    ('"AIRPORTS SHUT"', '"AIRPORTS CLOSED"'), ('"PORTS SHUT"', '"PORTS CLOSED"'), ('"BORDERS SEALED"', '"BORDERS CLOSED"'),
    ('"Healthy: %s   •   Infected Share: %s"', '"%s healthy   ·   %s infected"'),
], optional=True)

edit("src/ui/EvolutionScreen.gd", [
    ('.text = "CURRENT OUTBREAK STATUS & ADAPTATIONS"', '.text = "WHERE THINGS STAND"'),
    ('"%s (Bacteria)  •  Adaptive Resonance Tier %d  •  75%% Devolve Refund"', '"%s  ·  Bacteria  ·  balance bonus %d  ·  removing a trait refunds 75%%"'),
    ('"%s (Virus)  •  Drift Flux %d%% (%d mutations)  •  Suppress costs %d"', '"%s  ·  Virus  ·  next mutation %d%%  ·  %d mutations so far  ·  removing costs %d DNA"'),
    ('"%s (Fungus)  •  Spore Burst: %d countries  •  Low Severity Dormancy"', '"%s  ·  Fungus  ·  Spore Burst hits %d countries"'),
    ('_mp_label.text = "%d MUTAGEN" % st.mp', '_mp_label.text = "%d DNA" % st.mp'),
    ('.text = "DEVOLVE"', '.text = "REMOVE"'),
    ('("DEVOLVE (+%d)" % delta) if delta >= 0 else ("SUPPRESS (-%d)" % abs(delta))', '("REMOVE  ·  +%d DNA" % delta) if delta >= 0 else ("REMOVE  ·  %d DNA" % abs(delta))'),
    ('"EVOLVE  (%d)" % cost', '"EVOLVE  ·  %d DNA" % cost'),
])
edit("src/ui/EvolutionScreen.gd", [
    ('"Cold %d%%  |  Heat %d%%  |  Wealthy %d%%  |  Air %.1fx  |  Sea %.1fx  |  Land %.1fx"', '"Cold %d%%   ·   Heat %d%%   ·   Rich countries %d%%   ·   Planes ×%.1f   ·   Ships ×%.1f   ·   Borders ×%.1f"'),
    ('"INFECTED: %s (%s)   •   DEAD: %s   •   COUNTRIES: %d / %d   •   CURE: %.1f%%"', '"%s infected (%s)   ·   %s dead   ·   %d of %d countries   ·   Cure %.0f%%"'),
    ('"Switch to Transmission, Symptoms, or Abilities to evolve traits and uncover deeper hexagonal paths."', '"Open Transmission, Symptoms or Abilities to evolve new traits."'),
    ('"No transmission vectors evolved yet."', '"None yet."'), ('"No symptoms evolved yet."', '"None yet. Symptoms get you noticed."'), ('"No abilities evolved yet."', '"None yet."'),
    ('"%d Infectivity"', '"%d Infectivity"'),
    ('"+%d%% Wealthy"', '"+%d%% in rich countries"'), ('"+%d%% Border Bypass"', '"+%d%% through closed borders"'),
    ('"-%d%% Cure Speed"', '"Cure %d%% slower"'), ('"-%d%% Instant Cure!"', '"Cure −%d%% right away"'), ('"Infects %d Countries!"', '"Infects %d countries"'),
    ('"+%d Resilience"', '"+%d toughness"'), ('"+%d Mutation"', '"+%d mutation chance"'), ('"Special genetic adaptation"', '"Special trait"'),
    ('"+%d%% Cold"', '"+%d%% in cold countries"'), ('"+%d%% Heat"', '"+%d%% in hot countries"'), ('"+%d%% Humid"', '"+%d%% in humid countries"'),
    ('"+%d%% Air"', '"+%d%% by plane"'), ('"+%d%% Sea"', '"+%d%% by ship"'), ('"+%d%% Land"', '"+%d%% over land"'),
], optional=True)

edit("src/ui/WorldStatsOverlay.gd", [
    ('"WORLD TELEMETRY"', '"THE WORLD"'),
    ('"LIVE GLOBAL SURVEILLANCE ACROSS 182 COUNTRIES"', '"EVERY COUNTRY, LIVE"'),
    ('make_section_header("GLOBAL OUTBREAK TRAJECTORY"', 'make_section_header("OVER TIME"'),
    ('make_section_header("CURE LAB LEADERS"', 'make_section_header("WHO IS BUILDING THE CURE"'),
    ('make_section_header("CAMPAIGN LOG"', 'make_section_header("NEWS"'),
    ('"Pathogen undetected. Global Cure labs have not mobilized."', '"Nobody has noticed the plague yet, so no one is working on a Cure."'),
    ('"ACTIVE INFECTED"', '"INFECTED"'), ('"TOTAL DEAD"', '"DEAD"'), ('"GLOBAL CURE"', '"CURE"'), ('"COUNTRIES INFECTED"', '"COUNTRIES"'),
    ('"Filter country..."', '"Search countries"'),
], optional=True)

edit("src/ui/OptionsModal.gd", [
    ('.text = "TEST BIO-TELEMETRY SFX"', '.text = "PLAY A TEST SOUND"'),
    ('sub.text = "CHANGES APPLY IMMEDIATELY"', 'sub.text = "CHANGES SAVE AUTOMATICALLY"'),
    ('"Collect Mutagen points or disrupt Cure labs"', '"Collect DNA, or set the Cure back"'),
], optional=True)

print("missing:", missing)
