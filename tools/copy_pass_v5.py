"""v5 copy pass: plain-language player-facing text (one-off migration script, kept for reference).

Run from repo root with UTF-8:  PYTHONUTF8=1 python tools/copy_pass_v5.py
"""

import io
import json
import re

missing = []


def edit(path, pairs):
    s = io.open(path, encoding="utf-8").read()
    for a, b in pairs:
        if a not in s:
            missing.append((path, a[:60]))
            continue
        s = s.replace(a, b)
    io.open(path, "w", encoding="utf-8", newline="\n").write(s)


def jload(p):
    return json.load(io.open(p, encoding="utf-8"))


def jsave(p, d):
    io.open(p, "w", encoding="utf-8", newline="\n").write(json.dumps(d, indent=2, ensure_ascii=False) + "\n")


# ---------------------------------------------------------------- engine strings
edit("src/sim/SimEngine.gd", [
    ('"reason": "Unknown trait"', '"reason": "Unknown trait"'),
    ('"reason": "Restricted to another archetype"', '"reason": "Not available to this pathogen"'),
    ('"reason": "Campaign concluded"}\n\tif not', '"reason": "Game over"}\n\tif not'),
    ('"reason": "Requires prerequisite trait"', '"reason": "Evolve a neighbouring trait first"'),
    ('"reason": "Need %d Mutagen" % cost', '"reason": "Need %d DNA" % cost'),
    ('"reason": "Not acquired"', '"reason": "Not evolved yet"'),
    ('"reason": "Permanent structural event"', '"reason": "Can\'t be removed"'),
    ('"reason": "Requires %d MP to suppress" % abs(delta)', '"reason": "Need %d DNA to remove" % abs(delta)'),
    ('"%s re-encoded its genome — Countermeasure rolled back by %d%%!" % [state.strain_name, int(rb)]', '"%s rewrote its genome. The Cure loses %d%%." % [state.strain_name, int(rb)]'),
    ('_add_news("research", "SEQUENCE SCRAMBLED"', '_add_news("research", "GENOME REWRITTEN"'),
    ('"%s unlocked [%s] (%s)!" % [state.strain_name, str(cdef["name"]), str(cdef["desc"])]', '"Symptoms combined into %s: %s." % [str(cdef["name"]), str(cdef["desc"])]'),
    ('"reason": "Campaign ended", "cost": cost', '"reason": "Game over", "cost": cost'),
    ('"reason": "Recharging (%d d)" % int(ceil(float(state.ability_cooldown_ticks) / 6.0))', '"reason": "Ready in %d days" % int(ceil(float(state.ability_cooldown_ticks) / 6.0))'),
    ('"reason": "Need %d MP" % cost, "cost": cost', '"reason": "Need %d DNA" % cost, "cost": cost'),
    ('"reason": "All regions already reached"', '"reason": "Every country is already infected"'),
    ('"%s has fallen into civil anarchy; research & quarantine enforcement are collapsing." % r_def["name"]', '"%s has collapsed into anarchy. Its labs and quarantines have stopped." % r_def["name"]'),
    ('"Widespread civil collapse is sweeping major nations worldwide as public order fails."', '"Governments are falling one after another. Order is breaking down worldwide."'),
    ('"Doctors conducting routine blood screenings discovered asymptomatic traces of %s." % state.strain_name', '"A routine blood screening turned up traces of %s in people with no symptoms." % state.strain_name'),
    ('"title": "WORLD AVIATION EXPO"', '"title": "AIR SHOW"'),
    ('"%s hosts an international aviation expo — global flight departures surge for 35 days." % hub["name"]', '"%s is hosting a huge air show. Flights out of it are packed for 35 days." % hub["name"]'),
    ('"title": "EQUATORIAL HEATWAVE"', '"title": "HEATWAVE"'),
    ('"Record temperatures sweep arid and tropical regions — heat-adapted strains spread faster for 40 days."', '"Record heat across hot countries. Heat-resistant plagues spread faster there for 40 days."'),
    ('"title": "ARCTIC POLAR VORTEX"', '"title": "DEEP FREEZE"'),
    ('"Deep polar freeze grips northern nations — cold-adapted strains accelerate for 40 days."', '"A brutal cold snap hits the north. Cold-resistant plagues spread faster there for 40 days."'),
    ('"title": "SEASONAL BIRD MIGRATION"', '"title": "BIRD MIGRATION"'),
    ('"Massive migratory flocks cross borders & coastlines — avian transmission leaps +55% for 35 days."', '"Huge flocks are crossing borders. Bird-borne spread is up 55% for 35 days."'),
    ('"title": "GLOBAL MEDICAL SUMMIT"', '"title": "MEDICAL SUMMIT"'),
    ('"Lead laboratories pool genomic sequencing — global Cure research accelerates +22% for 30 days."', '"The top labs are sharing their data. Cure research is 22% faster for 30 days."'),
    ('_add_news("outcome", "CAMPAIGN CONCLUDED", reason, "")', '_add_news("outcome", "GAME OVER", reason, "")'),
    ('"desc": "+6 Infectivity, +2 Severity"', '"desc": "+6 Infectivity, +2 Severity"'),
    ('"desc": "-10% Cure Speed (lab fatigue)"', '"desc": "Cure research 10% slower"'),
    ('"desc": "+5 Infectivity, -6% Cure Speed"', '"desc": "+5 Infectivity, Cure research 6% slower"'),
    ('"desc": "+8 Infectivity, +35% Rural"', '"desc": "+8 Infectivity, spreads faster in the countryside"'),
    ('"desc": "+14 Lethality, -12% Cure Speed"', '"desc": "+14 Lethality, Cure research 12% slower"'),
])

# ---------------------------------------------------------------- news templates
news = jload("data/events/news_templates.json")
news["milestones"].update({
    "first_hotspot": "Doctors in {region} are seeing a cluster of odd cases. Nobody is worried yet.",
    "first_international": "{strain} has crossed its first border. Cases confirmed in {region}.",
    "detected": "Health agencies have identified {strain} as a new disease. The world is watching now.",
    "research_started": "Labs led by {leader} have started work on a Cure for {strain}.",
    "research_25": "The Cure is a quarter done. Researchers have mapped part of {strain}.",
    "research_50": "The Cure is halfway there. {leader} is running early trials.",
    "research_75": "The Cure is three-quarters done. Factories are getting ready to make it.",
    "research_90": "The Cure is almost ready. Time is running out for {strain}.",
    "research_100": "The Cure is out. Countries are starting to treat their sick.",
    "reach_10": "{strain} is now in 15 countries.",
    "reach_25": "{strain} is in more than 55 countries. It's a pandemic.",
    "reach_45": "More than 125 countries now have cases of {strain}.",
    "reach_all": "There is nowhere left to hide. Every country has cases of {strain}.",
    "corridor_closed": "{region} has closed its {mode} to slow {strain}.",
    "corridor_reopened": "{region} has reopened its {mode} as cases fall.",
    "mutation": "{strain} mutated on its own and gained {node}.",
    "spore_volley": "A burst of spores lands in {count} new countries.",
    "resonance_surge": "{strain} goes quiet. Its symptoms fade from view for a while.",
    "drift_harvest": "Mutations cashed in for {mp} DNA. Cure labs lose ground.",
    "region_collapsed": "{region} has collapsed. Its labs have stopped working on the Cure.",
    "region_recovered": "{region} says it is free of {strain}.",
})
news["ambient"] = [
    "Shipping companies report their busiest month in years.",
    "A record number of people flew this weekend.",
    "Stock markets close slightly up after a quiet day.",
    "A new space telescope sends back its first pictures.",
    "Farmers expect a good harvest after a mild spring.",
    "Ticket sales for next summer's world cup open to huge demand.",
    "Scientists announce a breakthrough in battery storage.",
    "A heatwave warning has been issued for the south.",
    "Fuel prices fall for the third week running.",
    "A major film festival opens to packed cinemas.",
    "Hospitals report a normal flu season so far.",
    "A new high-speed rail line opens between two capitals.",
    "Tourism is back above pre-recession levels.",
    "A tech giant unveils a phone nobody asked for.",
    "World leaders meet to talk about trade. Little is agreed.",
    "Schools report record attendance this term.",
    "A cargo ship stuck in a canal has been freed after two days.",
    "Concert tour sells out forty stadiums in an hour.",
]
news["humorous"] = [
    "A committee formed to review the last committee has missed its first deadline.",
    "Local man insists he has 'just a cold'. Refuses to elaborate.",
    "Hand sanitizer sales are up. Nobody can say why.",
    "Survey finds 9 out of 10 people think they wash their hands properly.",
    "A government spokesperson confirms there is 'nothing to see here'.",
    "An influencer claims vitamin gummies cure everything. Experts sigh.",
]
jsave("data/events/news_templates.json", news)

# ---------------------------------------------------------------- pathogens
arch = jload("data/archetypes/archetypes.json")
alist = arch.get("archetypes", arch)
copy = {
    "bacteria": {
        "tagline": "Tough and flexible",
        "description": "The all-rounder. Bacteria shrug off harsh climates and let you change your mind: remove a trait and you get most of your DNA back. Balance your traits across all three trees for bonuses.",
        "mechanic_title": "Balance bonus",
        "mechanic_desc": "Each set of one Transmission, one Symptom and one Ability trait makes it spread faster, last longer and get noticed less. Removing a trait refunds 75% of its DNA.",
        "active_ability_desc": "Hides your symptoms for 25 days and helps the plague slip past closed borders.",
    },
    "virus": {
        "tagline": "Fast and unpredictable",
        "description": "The wild card. Viruses mutate on their own all the time, gaining free traits whether you want them or not. Ride the chaos, or pay to remove mutations that would get you noticed.",
        "mechanic_title": "Random mutations",
        "mechanic_desc": "Gains free Symptom and Transmission traits at random. Removing a trait costs 3 DNA instead of refunding it.",
        "active_ability_desc": "Cashes in recent mutations for 8 to 14 DNA and sets the Cure back 4%.",
    },
    "fungus": {
        "tagline": "Slow to travel, hard to stop",
        "description": "The patient one. Fungi barely spread by plane or ship on their own, but they can fire spores at countries on the far side of the world, including remote islands. Quiet early, devastating later.",
        "mechanic_title": "Spore bursts",
        "mechanic_desc": "Spreads 55% slower by air and sea and is harder to notice. Use Spore Burst to infect new countries directly.",
        "active_ability_desc": "Fires spores into 2 to 4 countries that aren't infected yet, favouring islands once upgraded.",
        "active_ability_name": "Spore Burst",
    },
}
for a in alist:
    a.update(copy.get(a["id"], {}))
jsave("data/archetypes/archetypes.json", arch)

# ---------------------------------------------------------------- genes
mods = jload("data/modifiers/starting_modifiers.json")
mlist = mods.get("modifiers", mods)
mdesc = {
    "cat_metabolic": "Start with 6 extra DNA.",
    "cat_harvest": "Bubbles give 25% more DNA.",
    "cat_recycler": "Removing a trait refunds 20% more DNA (Virus: costs 2 less).",
    "cat_flux": "Mutates 45% more often and gains 2 DNA per mutation.",
    "vec_maritime": "Spreads 40% better by ship, so islands fall sooner.",
    "vec_aerostream": "Spreads 40% better by plane.",
    "vec_frontier": "Crosses land borders 45% faster, even closed ones.",
    "vec_mycelial": "Abilities recharge 25% faster and the plague is harder to notice.",
    "adp_cryophile": "Much better at surviving cold countries.",
    "adp_xerophile": "Much better at surviving hot, dry countries.",
    "adp_stealth": "Much harder to notice, and noticed later.",
    "adp_shield": "The Cure is 15% slower from day one.",
}
for m in mlist:
    if m["id"] in mdesc:
        key = "desc" if "desc" in m else "description"
        m[key] = mdesc[m["id"]]
jsave("data/modifiers/starting_modifiers.json", mods)

# ---------------------------------------------------------------- difficulties
bal = jload("data/balance.json")
dcopy = {
    "casual": ("For learning the ropes", "Slower Cure, more starting DNA, and countries are slow to notice or close their borders."),
    "standard": ("The intended challenge", "A fair fight. Countries react sensibly and the Cure is a real threat if you get noticed early."),
    "tactical": ("For people who've won on Normal", "You're noticed sooner, borders close faster, and the Cure moves quickly."),
    "apex": ("For veterans", "Countries react almost at once and the Cure is relentless. Every choice matters."),
}
for k, (sub, desc) in dcopy.items():
    bal["difficulties"][k]["subtitle"] = sub
    bal["difficulties"][k]["description"] = desc
jsave("data/balance.json", bal)

# ---------------------------------------------------------------- trait descriptions: strip jargon
tree = jload("data/upgrades/evolution_tree.json")
subs = [
    (r"\bSalience\b", "Severity"), (r"\bsalience\b", "severity"),
    (r"\bVirulence\b", "Lethality"), (r"\bvirulence\b", "lethality"),
    (r"\bDispersal\b", "Infectivity"), (r"\bdispersal\b", "infectivity"),
    (r"\bMutagen Points\b", "DNA"), (r"\bMutagen\b", "DNA"), (r"\bMP\b", "DNA"),
    (r"\bCountermeasure\b", "Cure"), (r"\bcountermeasure\b", "Cure"),
    (r"\bcorridors?\b", "routes"), (r"\bclade\b", "plague"),
    (r"\s+—\s+", ". "), (r"!", "."),
]
changed = 0
for n in tree["nodes"]:
    d0 = n.get("desc", "")
    d = d0
    for pat, rep in subs:
        d = re.sub(pat, rep, d)
    d = re.sub(r"\.\s*\.", ".", d)
    if d != d0:
        n["desc"] = d
        changed += 1
jsave("data/upgrades/evolution_tree.json", tree)

print("trait descs changed:", changed)
print("missing:", missing)
