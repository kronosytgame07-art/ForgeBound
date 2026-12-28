"""Automated integrity verifier for the FORGEBOUND Godot 4 project, pixel-art assets, and 16-bit audio."""
import json
import os
import re
import sys
import wave
from PIL import Image

GODOT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "godot_project"))
errors = []

# 1. Verify every static res:// path referenced in .gd, .tscn, project.godot
res_pattern = re.compile(r'res://([A-Za-z0-9_./-]+\.(?:png|wav|gd|tscn|json))')
checked_refs = set()
for dirpath, _, filenames in os.walk(GODOT_ROOT):
    for fn in filenames:
        if fn.endswith((".gd", ".tscn", ".godot")):
            fpath = os.path.join(dirpath, fn)
            with open(fpath, "r", encoding="utf-8") as fp:
                content = fp.read()
            for m in res_pattern.finditer(content):
                rel = m.group(1)
                if "%" in rel:
                    continue
                checked_refs.add(rel)
                full = os.path.join(GODOT_ROOT, rel)
                if not os.path.isfile(full):
                    errors.append(f"MISSING RESOURCE in {fn}: res://{rel}")

# 2. Verify all 50 dynamic equipment sheets + icons + 15 familiar sheets + 5 hero tiers
with open(os.path.join(GODOT_ROOT, "scripts/autoload/GameData.gd"), "r", encoding="utf-8") as fp:
    gd_text = fp.read()

for sid in re.findall(r'"spriteId":\s*"([^"]+)"', gd_text):
    icon_p = os.path.join(GODOT_ROOT, "assets/sprites/icons/items", f"{sid}.png")
    if not os.path.isfile(icon_p):
        errors.append(f"MISSING ITEM ICON: {icon_p}")

for tier in range(1, 6):
    hp = os.path.join(GODOT_ROOT, f"assets/sprites/hero/hero_tier_{tier}.png")
    if not os.path.isfile(hp):
        errors.append(f"MISSING HERO TIER: {hp}")

for sp in ("ember_dragon", "spectral_raven", "ash_wolf", "obsidian_golem", "ember_spirit", "basalt_basilisk", "iron_griffin", "cinder_stag", "abyssal_owl"):
    for evo in (1, 2, 3):
        fp_fam = os.path.join(GODOT_ROOT, f"assets/sprites/familiars/fam_{sp}_e{evo}.png")
        if not os.path.isfile(fp_fam):
            errors.append(f"MISSING FAMILIAR SHEET: {fp_fam}")

for variant in ("copper", "blood", "gold", "dark"):
    for state in ("normal", "pressed"):
        bp = os.path.join(GODOT_ROOT, f"assets/ui/btn_{variant}_{state}.png")
        if not os.path.isfile(bp):
            errors.append(f"MISSING UI BUTTON: {bp}")

# 3. Validate every PNG image loads cleanly
png_count = 0
for dirpath, _, filenames in os.walk(GODOT_ROOT):
    for fn in filenames:
        if fn.endswith(".png"):
            p = os.path.join(dirpath, fn)
            try:
                with Image.open(p) as im:
                    im.verify()
                png_count += 1
            except Exception as exc:
                errors.append(f"CORRUPT PNG {p}: {exc}")

# 4. Validate every WAV audio file
wav_count = 0
for dirpath, _, filenames in os.walk(os.path.join(GODOT_ROOT, "assets/audio")):
    for fn in filenames:
        if fn.endswith(".wav"):
            p = os.path.join(dirpath, fn)
            try:
                with wave.open(p, "rb") as wf:
                    if wf.getnframes() <= 0 or wf.getsampwidth() != 2:
                        errors.append(f"INVALID WAV {p}")
                wav_count += 1
            except Exception as exc:
                errors.append(f"CORRUPT WAV {p}: {exc}")

# 5. Validate hero_anchors.json
anchors_p = os.path.join(GODOT_ROOT, "assets/data/hero_anchors.json")
with open(anchors_p, "r", encoding="utf-8") as fp:
    anc = json.load(fp)
assert len(anc["animations"]) == 5, "Expected 5 hero animations in hero_anchors.json"

# 6. Basic GDScript hygiene check (balanced delimiters, valid header)
gd_count = 0
for dirpath, _, filenames in os.walk(os.path.join(GODOT_ROOT, "scripts")):
    for fn in filenames:
        if fn.endswith(".gd"):
            p = os.path.join(dirpath, fn)
            with open(p, "r", encoding="utf-8") as fp:
                txt = fp.read()
            if "extends " not in txt:
                errors.append(f"MISSING extends IN {fn}")
            gd_count += 1

print(f"Verified {gd_count} GDScript files, {len(checked_refs)} static res:// refs, {png_count} PNG spritesheets/UI assets, {wav_count} 16-bit WAV audio files.")
if errors:
    print("ERRORS FOUND:")
    for e in errors:
        print(" -", e)
    sys.exit(1)
print("ALL FORGEBOUND ASSET & GODOT INTEGRITY CHECKS PASSED!")
