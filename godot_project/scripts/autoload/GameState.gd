extends Node

signal state_changed()
signal equipment_changed()
signal familiar_changed()
signal stage_changed(era: int, stage: int, wave: int, is_boss: bool)
signal item_forged(item: Dictionary)
signal offline_rewards_ready(rewards: Dictionary)
signal toast_message(text: String, color: Color)

const LOCAL_SAVE_PATH := "user://forgebound_local_save.json"

var state: Dictionary = {}
var pending_offline: Dictionary = {}
var _sync_timer: float = 0.0
var _dirty: bool = false

func _ready() -> void:
	_init_default_state()
	_load_local_save()
	CloudClient.cloud_save_loaded.connect(_on_cloud_save_loaded)
	CloudClient.offline_claimed.connect(_on_offline_claimed)
	CloudClient.auth_completed.connect(_on_auth_completed)

func _process(delta: float) -> void:
	if _dirty:
		_sync_timer += delta
		if _sync_timer >= 6.0:
			_sync_timer = 0.0
			_dirty = false
			save_local()
			if CloudClient.token != "":
				CloudClient.push_save(state)

func _init_default_state() -> void:
	state = {
		"version": 1,
		"heroName": "Héritier de la Forge",
		"level": 1,
		"xp": 0,
		"gold": 220,
		"embers": 55,
		"dragonShards": 14,
		"gems": 45,
		"honor": 0,
		"era": 1,
		"stage": 1,
		"wave": 1,
		"maxEra": 1,
		"maxStage": 1,
		"forgeLevel": 1,
		"forgeXp": 0,
		"anvilCharges": 18,
		"lastSavedUnix": int(Time.get_unix_time_from_system()),
		"equipped": {
			"helmet": {
				"id": "eq_starter_helmet",
				"slot": "helmet",
				"tier": 1,
				"rarity": "common",
				"name": "Capuche de Cendre",
				"spriteId": "helmet_ash_hood",
				"level": 1,
				"evolution": 0,
				"stats": {"hp": 35, "def": 6, "atk": 0, "crit": 0.01},
			},
			"pauldrons": null,
			"chestplate": {
				"id": "eq_starter_chest",
				"slot": "chestplate",
				"tier": 1,
				"rarity": "common",
				"name": "Tunique de Forgeron",
				"spriteId": "chest_forger_tunic",
				"level": 1,
				"evolution": 0,
				"stats": {"hp": 65, "def": 10, "atk": 2, "crit": 0.0},
			},
			"gloves": null,
			"belt": null,
			"greaves": null,
			"boots": {
				"id": "eq_starter_boots",
				"slot": "boots",
				"tier": 1,
				"rarity": "common",
				"name": "Bottes de Suie",
				"spriteId": "boots_soot",
				"level": 1,
				"evolution": 0,
				"stats": {"hp": 20, "def": 4, "atk": 0, "crit": 0.0},
			},
			"main_weapon": {
				"id": "eq_starter_weapon",
				"slot": "main_weapon",
				"tier": 1,
				"rarity": "common",
				"name": "Épée de Fer Calciné",
				"spriteId": "weapon_iron_blade",
				"level": 1,
				"evolution": 0,
				"stats": {"hp": 0, "def": 0, "atk": 20, "crit": 0.05},
			},
			"offhand": null,
			"accessory": {
				"id": "eq_starter_cloak",
				"slot": "accessory",
				"tier": 1,
				"rarity": "common",
				"name": "Cape de Cendre",
				"spriteId": "acc_ash_cloak",
				"level": 1,
				"evolution": 0,
				"stats": {"hp": 18, "def": 3, "atk": 4, "crit": 0.02},
			},
		},
		"inventory": [],
		"familiars": [
			{"id": "fam_ember_whelp", "species": "ember_dragon", "name": "Dragonnet de Braise", "level": 1, "evolution": 1, "unlocked": true, "equipped": true, "bonusAtkPct": 0.08, "bonusCrit": 0.02},
			{"id": "fam_spectral_raven", "species": "spectral_raven", "name": "Corbeau Spectral", "level": 1, "evolution": 1, "unlocked": false, "equipped": false, "bonusAtkPct": 0.05, "bonusCrit": 0.06},
			{"id": "fam_ash_wolf", "species": "ash_wolf", "name": "Loup des Cendres", "level": 1, "evolution": 1, "unlocked": false, "equipped": false, "bonusAtkPct": 0.12, "bonusCrit": 0.03},
			{"id": "fam_obsidian_golem", "species": "obsidian_golem", "name": "Golem d'Obsidienne", "level": 1, "evolution": 1, "unlocked": false, "equipped": false, "bonusAtkPct": 0.06, "bonusCrit": 0.01},
			{"id": "fam_ember_spirit", "species": "ember_spirit", "name": "Esprit de Braise", "level": 1, "evolution": 1, "unlocked": false, "equipped": false, "bonusAtkPct": 0.10, "bonusCrit": 0.05},
			{"id": "fam_basalt_basilisk", "species": "basalt_basilisk", "name": "Basilic de Basalte", "level": 1, "evolution": 1, "unlocked": false, "equipped": false, "bonusAtkPct": 0.11, "bonusCrit": 0.03},
			{"id": "fam_iron_griffin", "species": "iron_griffin", "name": "Griffon de Fer", "level": 1, "evolution": 1, "unlocked": false, "equipped": false, "bonusAtkPct": 0.09, "bonusCrit": 0.06},
			{"id": "fam_cinder_stag", "species": "cinder_stag", "name": "Faon des Cendres", "level": 1, "evolution": 1, "unlocked": false, "equipped": false, "bonusAtkPct": 0.10, "bonusCrit": 0.04},
			{"id": "fam_abyssal_owl", "species": "abyssal_owl", "name": "Chouette des Cendres", "level": 1, "evolution": 1, "unlocked": false, "equipped": false, "bonusAtkPct": 0.07, "bonusCrit": 0.08},
		],
		"tech": {
			"furnace_heat": 0,
			"draconic_temper": 0,
			"ash_harvest": 0,
			"obsidian_edge": 0,
			"offline_echo": 0,
			"familiar_bond": 0,
			"blood_precision": 0,
			"ancient_runes": 0,
		},
		"codex": ["helmet_ash_hood", "chest_forger_tunic", "boots_soot", "weapon_iron_blade", "acc_ash_cloak", "ember_dragon"],
	}

func _load_local_save() -> void:
	if not FileAccess.file_exists(LOCAL_SAVE_PATH):
		return
	var f := FileAccess.open(LOCAL_SAVE_PATH, FileAccess.READ)
	if f == null:
		return
	var parsed = JSON.parse_string(f.get_as_text())
	if typeof(parsed) == TYPE_DICTIONARY and parsed.has("equipped"):
		state = parsed
		normalize_familiar_state()
		var now := int(Time.get_unix_time_from_system())
		var elapsed := maxi(0, now - int(state.get("lastSavedUnix", now)))
		if elapsed >= 60:
			pending_offline = _compute_local_offline(elapsed)
			if int(pending_offline.get("gold", 0)) > 0:
				call_deferred("emit_signal", "offline_rewards_ready", pending_offline)

func save_local() -> void:
	state["lastSavedUnix"] = int(Time.get_unix_time_from_system())
	var f := FileAccess.open(LOCAL_SAVE_PATH, FileAccess.WRITE)
	if f != null:
		f.store_string(JSON.stringify(state))

func mark_dirty() -> void:
	_dirty = true
	state_changed.emit()

func _compute_local_offline(elapsed_sec: int) -> Dictionary:
	var capped := mini(12 * 3600, elapsed_sec)
	var mins := float(capped) / 60.0
	var era := maxi(1, int(state.get("era", 1)))
	var stage := maxi(1, int(state.get("maxStage", state.get("stage", 1))))
	var echo_level := int(state.get("tech", {}).get("offline_echo", 0))
	var reward_mult := (1.0 + (era - 1) * 1.4 + (stage - 1) * 0.24) * (1.0 + echo_level * 0.15)
	return {
		"elapsedSeconds": capped,
		"gold": maxi(5, int(round(mins * 14.0 * reward_mult))),
		"embers": maxi(1, int(round(mins * 2.2 * reward_mult))),
		"dragonShards": int(floor((mins / 20.0) * (1.0 + era * 0.5))),
		"anvilCharges": mini(25, int(floor(mins / 6.0))),
	}

func claim_offline_rewards() -> void:
	if pending_offline.is_empty():
		return
	if CloudClient.is_connected and CloudClient.token != "":
		CloudClient.claim_offline()
		return
	state["gold"] = int(state.get("gold", 0)) + int(pending_offline.get("gold", 0))
	state["embers"] = int(state.get("embers", 0)) + int(pending_offline.get("embers", 0))
	state["dragonShards"] = int(state.get("dragonShards", 0)) + int(pending_offline.get("dragonShards", 0))
	state["anvilCharges"] = int(state.get("anvilCharges", 0)) + int(pending_offline.get("anvilCharges", 0))
	pending_offline = {}
	AudioManager.play_sfx("level_up")
	toast_message.emit("Récompenses hors-ligne récupérées !", GameData.PALETTE["gold"])
	mark_dirty()

func _on_auth_completed(success: bool, data: Dictionary) -> void:
	if success and data.has("save") and typeof(data["save"]) == TYPE_DICTIONARY and data["save"].has("state"):
		state = data["save"]["state"]
		normalize_familiar_state()
		save_local()
		state_changed.emit()
		equipment_changed.emit()
		familiar_changed.emit()

func _on_cloud_save_loaded(success: bool, data: Dictionary) -> void:
	if not success:
		return
	if data.has("state") and typeof(data["state"]) == TYPE_DICTIONARY:
		state = data["state"]
		normalize_familiar_state()
		save_local()
		state_changed.emit()
		equipment_changed.emit()
		familiar_changed.emit()
	if data.has("offlineRewards") and int(data["offlineRewards"].get("gold", 0)) > 0:
		pending_offline = data["offlineRewards"]
		offline_rewards_ready.emit(pending_offline)

func _on_offline_claimed(success: bool, data: Dictionary) -> void:
	if success and data.has("state"):
		state = data["state"]
		pending_offline = {}
		save_local()
		AudioManager.play_sfx("level_up")
		toast_message.emit("Récompenses hors-ligne synchronisées !", GameData.PALETTE["gold"])
		state_changed.emit()

func get_derived_stats() -> Dictionary:
	var lvl := maxi(1, int(state.get("level", 1)))
	var hp := 160 + lvl * 28
	var atk := 22 + lvl * 5
	var def := 8.0 + lvl * 2.2
	var crit := 0.06

	var eq: Dictionary = state.get("equipped", {})
	for slot in GameData.EQUIPMENT_SLOTS:
		var item = eq.get(slot, null)
		if typeof(item) == TYPE_DICTIONARY and item.has("stats"):
			var ilvl := maxi(1, int(item.get("level", 1)))
			var evo := maxi(0, int(item.get("evolution", 0)))
			var mult := (1.0 + (ilvl - 1) * 0.14) * (1.0 + evo * 0.28)
			var st: Dictionary = item["stats"]
			hp += int(round(float(st.get("hp", 0)) * mult))
			atk += int(round(float(st.get("atk", 0)) * mult))
			def += float(st.get("def", 0)) * mult
			crit += float(st.get("crit", 0.0))

	var tech: Dictionary = state.get("tech", {})
	var atk_pct := float(tech.get("obsidian_edge", 0)) * 0.08 + float(tech.get("ancient_runes", 0)) * 0.06
	var hp_pct := float(tech.get("draconic_temper", 0)) * 0.10 + float(tech.get("ancient_runes", 0)) * 0.06
	crit += float(tech.get("blood_precision", 0)) * 0.025

	var fam_atk_pct := 0.0
	for fam in get_equipped_familiars():
		var fam_scale := 1.0 + (int(fam.get("level", 1)) - 1) * 0.08 + (int(fam.get("evolution", 1)) - 1) * 0.35
		fam_atk_pct += float(fam.get("bonusAtkPct", 0.08)) * fam_scale * (1.0 + float(tech.get("familiar_bond", 0)) * 0.12)
		crit += float(fam.get("bonusCrit", 0.02)) * (1.0 + (int(fam.get("evolution", 1)) - 1) * 0.25)

	hp = int(round(hp * (1.0 + hp_pct)))
	atk = int(round(atk * (1.0 + atk_pct + fam_atk_pct)))
	var def_i := int(round(def * (1.0 + float(tech.get("draconic_temper", 0)) * 0.07)))
	crit = clampf(crit, 0.05, 0.75)
	var power := int(round(atk * 4.2 + def_i * 3.1 + hp * 0.45 + crit * 420.0))
	return {"hp": hp, "atk": atk, "def": def_i, "crit": crit, "power": power}

func get_max_familiar_slots(lvl_override: int = -1) -> int:
	var lvl := lvl_override if lvl_override > 0 else maxi(1, int(state.get("level", 1)))
	var slots := 1
	for req in GameData.FAMILIAR_SLOT_LEVELS:
		if lvl >= int(req):
			slots = maxi(slots, GameData.FAMILIAR_SLOT_LEVELS.find(req) + 1)
	return clampi(slots, 1, 3)

func normalize_familiar_state() -> void:
	var fams: Array = state.get("familiars", [])
	var equipped_count := 0
	for fam in fams:
		if typeof(fam) != TYPE_DICTIONARY:
			continue
		fam["unlocked"] = bool(fam.get("unlocked", false))
		fam["equipped"] = bool(fam.get("equipped", false)) and bool(fam.get("unlocked", false))
		if fam["equipped"]:
			equipped_count += 1
	if equipped_count == 0:
		for fam in fams:
			if typeof(fam) == TYPE_DICTIONARY and bool(fam.get("unlocked", false)):
				fam["equipped"] = true
				break
	var max_slots := get_max_familiar_slots()
	var kept := 0
	for fam in fams:
		if typeof(fam) == TYPE_DICTIONARY and bool(fam.get("equipped", false)):
			kept += 1
			if kept > max_slots:
				fam["equipped"] = false
	state["familiars"] = fams

func get_equipped_familiars() -> Array:
	var max_slots := get_max_familiar_slots()
	var res: Array = []
	for fam in state.get("familiars", []):
		if typeof(fam) == TYPE_DICTIONARY and bool(fam.get("unlocked", false)) and bool(fam.get("equipped", false)):
			res.append(fam)
			if res.size() >= max_slots:
				break
	return res

func get_active_familiar() -> Dictionary:
	var eq := get_equipped_familiars()
	return eq[0] if not eq.is_empty() else {}

func get_visual_hero_tier() -> int:
	# The body silhouette follows armor progression, never weapon/accessory rarity.
	var best := 1
	var eq: Dictionary = state.get("equipped", {})
	for slot in ["helmet", "pauldrons", "chestplate", "gloves", "belt", "greaves", "boots"]:
		var it = eq.get(slot, null)
		if typeof(it) == TYPE_DICTIONARY:
			best = maxi(best, int(it.get("tier", 1)))
	return clampi(best, 1, 5)

func grant_combat_rewards(gold: int, xp: int, embers: int, shards: int = 0) -> void:
	var harvest_mult := 1.0 + float(state.get("tech", {}).get("ash_harvest", 0)) * 0.14
	state["gold"] = int(state.get("gold", 0)) + int(round(gold * harvest_mult))
	state["embers"] = int(state.get("embers", 0)) + int(round(embers * harvest_mult))
	state["dragonShards"] = int(state.get("dragonShards", 0)) + shards
	state["xp"] = int(state.get("xp", 0)) + xp

	var xp_need := int(state.get("level", 1)) * 70
	while int(state["xp"]) >= xp_need:
		var prev_slots := get_max_familiar_slots()
		state["xp"] = int(state["xp"]) - xp_need
		state["level"] = int(state.get("level", 1)) + 1
		state["anvilCharges"] = int(state.get("anvilCharges", 0)) + 2
		xp_need = int(state["level"]) * 70
		AudioManager.play_sfx("level_up")
		var new_slots := get_max_familiar_slots()
		if new_slots > prev_slots:
			toast_message.emit("Niveau %d ! Emplacement Familier #%d débloqué !" % [int(state["level"]), new_slots], GameData.PALETTE["ember"])
		else:
			toast_message.emit("Niveau %d atteint ! (+2 Charges d'Enclume)" % int(state["level"]), GameData.PALETTE["gold"])
	mark_dirty()

func advance_wave() -> void:
	var wave := int(state.get("wave", 1)) + 1
	var stage := int(state.get("stage", 1))
	var era := clampi(int(state.get("era", 1)), 1, GameData.ERAS.size())
	if wave > 5:
		wave = 1
		if stage >= 10:
			if era < GameData.ERAS.size():
				era += 1
				stage = 1
				state["maxEra"] = maxi(int(state.get("maxEra", 1)), era)
				state["maxStage"] = 1
				toast_message.emit("ÈRE %d DÉBLOQUÉE : %s !" % [era, str(GameData.ERAS[era - 1]["name"])], GameData.PALETTE["gold"])
			else:
				# Keep the final era playable after its last stage.
				stage = 10
				toast_message.emit("Dernière ère maîtrisée — les vagues continuent !", GameData.PALETTE["gold"])
		else:
			stage += 1
			state["maxStage"] = maxi(int(state.get("maxStage", 1)), stage)
			toast_message.emit("Étape %d-%d débloquée ! (+3 Charges d'Enclume)" % [era, stage], GameData.PALETTE["ember"])
		state["anvilCharges"] = int(state.get("anvilCharges", 0)) + 3
	state["era"] = era
	state["wave"] = wave
	state["stage"] = stage
	var is_boss := wave == 5
	stage_changed.emit(era, stage, wave, is_boss)
	mark_dirty()

const FORGE_LEVEL_TABLE := [
	{"level": 1,  "cost": 250,    "common": 82.0, "rare": 16.0, "epic": 1.9,  "legendary": 0.1,  "mythic": 0.0},
	{"level": 2,  "cost": 650,    "common": 70.0, "rare": 24.0, "epic": 5.5,  "legendary": 0.5,  "mythic": 0.0},
	{"level": 3,  "cost": 1500,   "common": 58.0, "rare": 30.0, "epic": 10.8, "legendary": 1.2,  "mythic": 0.0},
	{"level": 4,  "cost": 3400,   "common": 45.0, "rare": 35.0, "epic": 17.3, "legendary": 2.5,  "mythic": 0.2},
	{"level": 5,  "cost": 7500,   "common": 32.0, "rare": 37.0, "epic": 25.0, "legendary": 5.2,  "mythic": 0.8},
	{"level": 6,  "cost": 16000,  "common": 20.0, "rare": 36.0, "epic": 32.0, "legendary": 10.0, "mythic": 2.0},
	{"level": 7,  "cost": 35000,  "common": 10.0, "rare": 32.0, "epic": 38.0, "legendary": 16.0, "mythic": 4.0},
	{"level": 8,  "cost": 75000,  "common": 4.0,  "rare": 24.0, "epic": 42.0, "legendary": 23.0, "mythic": 7.0},
	{"level": 9,  "cost": 160000, "common": 0.0,  "rare": 15.0, "epic": 43.0, "legendary": 30.0, "mythic": 12.0},
	{"level": 10, "cost": 0,      "common": 0.0,  "rare": 8.0,  "epic": 36.0, "legendary": 38.0, "mythic": 18.0},
]

func get_forge_drop_rates(forge_lvl: int = -1) -> Dictionary:
	var fl := clampi(int(state.get("forgeLevel", 1)) if forge_lvl < 0 else forge_lvl, 1, 10)
	var row: Dictionary = FORGE_LEVEL_TABLE[fl - 1]
	var heat := int(state.get("tech", {}).get("furnace_heat", 0))
	var b := {
		"common": float(row["common"]),
		"rare": float(row["rare"]),
		"epic": float(row["epic"]),
		"legendary": float(row["legendary"]),
		"mythic": float(row["mythic"]),
	}
	var leg_b := snappedf(heat * 0.25, 0.01)
	var epi_b := snappedf(heat * 0.75, 0.01)
	var myt_b := snappedf(heat * 0.08, 0.01) if fl >= 4 else 0.0
	var take := leg_b + epi_b + myt_b
	var fc := minf(b["common"], take)
	b["common"] = snappedf(b["common"] - fc, 0.01)
	take -= fc
	if take > 0.0:
		b["rare"] = snappedf(b["rare"] - minf(b["rare"], take), 0.01)
	b["epic"] = snappedf(b["epic"] + epi_b, 0.01)
	b["legendary"] = snappedf(b["legendary"] + leg_b, 0.01)
	b["mythic"] = snappedf(b["mythic"] + myt_b, 0.01)
	return b

func get_forge_upgrade_cost() -> int:
	var fl := clampi(int(state.get("forgeLevel", 1)), 1, 10)
	return int(FORGE_LEVEL_TABLE[fl - 1]["cost"])

func item_power_score(item: Variant) -> int:
	if typeof(item) != TYPE_DICTIONARY or not item.has("stats"):
		return 0
	var ilvl := maxi(1, int(item.get("level", 1)))
	var evo := maxi(0, int(item.get("evolution", 0)))
	var mult := (1.0 + (ilvl - 1) * 0.14) * (1.0 + evo * 0.28)
	var st: Dictionary = item["stats"]
	var atk: float = round(float(st.get("atk", 0)) * mult)
	var hp: float = round(float(st.get("hp", 0)) * mult)
	var def: float = round(float(st.get("def", 0)) * mult)
	var crit := float(st.get("crit", 0.0))
	return int(round(atk * 4.2 + def * 3.1 + hp * 0.45 + crit * 420.0))

func upgrade_forge_with_gold() -> bool:
	var fl := clampi(int(state.get("forgeLevel", 1)), 1, 10)
	if fl >= 10:
		toast_message.emit("Forge déjà au niveau maximal (10).", GameData.PALETTE["gold"])
		return false
	var cost := get_forge_upgrade_cost()
	if int(state.get("gold", 0)) < cost:
		toast_message.emit("Il faut %d Or pour améliorer la Forge." % cost, GameData.PALETTE["blood"])
		return false
	state["gold"] = int(state["gold"]) - cost
	state["forgeLevel"] = fl + 1
	AudioManager.play_sfx("forge_legendary")
	toast_message.emit("La Forge passe Niveau %d ! Taux de rareté augmentés !" % (fl + 1), GameData.PALETTE["gold"])
	mark_dirty()
	return true

func forge_cost_gold() -> int:
	return 35 + (int(state.get("forgeLevel", 1)) - 1) * 15

func forge_local_item(preferred_slot: String = "") -> Dictionary:
	var charges := int(state.get("anvilCharges", 0))
	var cost := forge_cost_gold()
	if charges <= 0 and int(state.get("gold", 0)) < cost:
		toast_message.emit("Or et charges d'enclume insuffisants !", GameData.PALETTE["blood"])
		return {}

	if charges > 0:
		state["anvilCharges"] = charges - 1
	else:
		state["gold"] = int(state.get("gold", 0)) - cost

	var forge_lvl := clampi(int(state.get("forgeLevel", 1)), 1, 10)
	var hero_lvl := maxi(1, int(state.get("level", 1)))
	var rates := get_forge_drop_rates(forge_lvl)

	var slot: String = preferred_slot if GameData.EQUIPMENT_SLOTS.has(preferred_slot) else str(GameData.EQUIPMENT_SLOTS[randi() % GameData.EQUIPMENT_SLOTS.size()])
	var roll := randf() * 100.0
	var rarity := "common"
	var r_idx := 0
	if roll < float(rates["mythic"]):
		rarity = "mythic"
		r_idx = 4
	elif roll < float(rates["mythic"]) + float(rates["legendary"]):
		rarity = "legendary"
		r_idx = 4
	elif roll < float(rates["mythic"]) + float(rates["legendary"]) + float(rates["epic"]):
		rarity = "epic"
		r_idx = 3 if randf() < 0.5 else 2
	elif roll < float(rates["mythic"]) + float(rates["legendary"]) + float(rates["epic"]) + float(rates["rare"]):
		rarity = "rare"
		r_idx = 1

	var pool: Array = GameData.SLOT_CATALOG[slot]
	var entry: Dictionary = pool[mini(pool.size() - 1, r_idx)]
	var mult: float = float(GameData.RARITY_INFO[rarity]["mult"])
	var scale := (1.0 + (hero_lvl - 1) * 0.16 + (forge_lvl - 1) * 0.14) * mult * randf_range(0.92, 1.12)

	var is_off: bool = slot in ["main_weapon", "gloves", "accessory"]
	var is_def: bool = slot in ["offhand", "chestplate", "helmet", "pauldrons"]

	var item := {
		"id": "eq_%d_%d" % [Time.get_ticks_msec(), randi() % 9999],
		"slot": slot,
		"tier": int(entry["tier"]),
		"rarity": rarity,
		"name": str(entry["name"]),
		"spriteId": str(entry["spriteId"]),
		"level": hero_lvl,
		"evolution": 0,
		"stats": {
			"hp": int(round((62.0 if is_def else 26.0) * scale)),
			"def": int(round((11.0 if is_def else 5.0) * scale)),
			"atk": int(round((24.0 if is_off else 7.0) * scale)),
			"crit": snappedf((0.03 if is_off else 0.012) * (1.0 + r_idx * 0.55), 0.001),
		},
		"affix": "Souffle des Dragons Anciens (+18% Crit)" if rarity in ["legendary", "mythic"] else "",
	}

	var inv: Array = state.get("inventory", [])
	inv.push_front(item)
	if inv.size() > 50:
		inv.resize(50)
	state["inventory"] = inv

	var codex: Array = state.get("codex", [])
	if not codex.has(item["spriteId"]):
		codex.append(item["spriteId"])
		state["codex"] = codex

	if rarity in ["legendary", "mythic"]:
		AudioManager.play_sfx("forge_legendary")
	else:
		AudioManager.play_sfx("anvil_hit")

	item_forged.emit(item)
	mark_dirty()
	return item

func equip_item(item_id: String) -> void:
	var inv: Array = state.get("inventory", [])
	for i in range(inv.size()):
		if str(inv[i].get("id", "")) == item_id:
			var item: Dictionary = inv[i]
			var slot := str(item["slot"])
			var prev = state["equipped"].get(slot, null)
			inv.remove_at(i)
			if typeof(prev) == TYPE_DICTIONARY:
				inv.push_front(prev)
			state["equipped"][slot] = item
			state["inventory"] = inv
			AudioManager.play_sfx("ui_click")
			equipment_changed.emit()
			mark_dirty()
			return

func salvage_item(item_id: String) -> void:
	var inv: Array = state.get("inventory", [])
	for i in range(inv.size()):
		if str(inv[i].get("id", "")) == item_id:
			var r := str(inv[i].get("rarity", "common"))
			var mult: float = float(GameData.RARITY_INFO.get(r, {}).get("mult", 1.0))
			var gain_gold := int(round(25.0 * mult))
			var gain_embers := int(round(6.0 * mult))
			inv.remove_at(i)
			state["inventory"] = inv
			state["gold"] = int(state.get("gold", 0)) + gain_gold
			state["embers"] = int(state.get("embers", 0)) + gain_embers
			AudioManager.play_sfx("anvil_hit")
			toast_message.emit("Fondu : +%d Or, +%d Braises" % [gain_gold, gain_embers], GameData.PALETTE["copper"])
			mark_dirty()
			return

func upgrade_equipped_slot(slot: String) -> bool:
	var item = state.get("equipped", {}).get(slot, null)
	if typeof(item) != TYPE_DICTIONARY:
		return false
	var lvl := int(item.get("level", 1))
	var cost_g := 40 + lvl * 25
	var cost_e := 5 + lvl * 3
	if int(state.get("gold", 0)) < cost_g or int(state.get("embers", 0)) < cost_e:
		toast_message.emit("Ressources insuffisantes (%d Or, %d Braises)" % [cost_g, cost_e], GameData.PALETTE["blood"])
		return false
	state["gold"] = int(state["gold"]) - cost_g
	state["embers"] = int(state["embers"]) - cost_e
	item["level"] = lvl + 1
	AudioManager.play_sfx("anvil_hit")
	toast_message.emit("%s amélioré (+%d) !" % [item["name"], int(item["level"])], GameData.PALETTE["gold"])
	equipment_changed.emit()
	mark_dirty()
	return true

func evolve_equipped_slot(slot: String) -> bool:
	var item = state.get("equipped", {}).get(slot, null)
	if typeof(item) != TYPE_DICTIONARY:
		return false
	var evo := int(item.get("evolution", 0))
	if evo >= 3:
		toast_message.emit("Évolution maximale atteinte !", GameData.PALETTE["gold"])
		return false
	var cost_shards := 5 + evo * 6
	if int(state.get("dragonShards", 0)) < cost_shards:
		toast_message.emit("Il faut %d Éclats Draconiques !" % cost_shards, GameData.PALETTE["blood"])
		return false
	state["dragonShards"] = int(state["dragonShards"]) - cost_shards
	item["evolution"] = evo + 1
	item["tier"] = mini(5, int(item.get("tier", 1)) + 1)
	AudioManager.play_sfx("forge_legendary")
	toast_message.emit("%s évolue au rang %d !" % [item["name"], evo + 1], GameData.PALETTE["ember"])
	equipment_changed.emit()
	mark_dirty()
	return true

func unlock_or_equip_familiar(species: String) -> void:
	var fams: Array = state.get("familiars", [])
	for fam in fams:
		if typeof(fam) != TYPE_DICTIONARY or str(fam.get("species", "")) != species:
			continue
		var meta: Dictionary = GameData.FAMILIAR_META.get(species, {})
		if not bool(fam.get("unlocked", false)):
			var unlock_cost := int(meta.get("unlock_shards", 0))
			if int(state.get("dragonShards", 0)) < unlock_cost:
				toast_message.emit("Requiert %d Éclats Draconiques." % unlock_cost, GameData.PALETTE["blood"])
				return
			state["dragonShards"] = int(state.get("dragonShards", 0)) - unlock_cost
			fam["unlocked"] = true
			var codex: Array = state.get("codex", [])
			if not codex.has(species):
				codex.append(species)
			state["codex"] = codex
			toast_message.emit("%s invoqué !" % str(fam.get("name", species)), GameData.PALETTE["gold"])

		var current: Array = []
		for other in fams:
			if typeof(other) == TYPE_DICTIONARY and bool(other.get("unlocked", false)) and bool(other.get("equipped", false)):
				current.append(other)
		if bool(fam.get("equipped", false)):
			if current.size() <= 1:
				toast_message.emit("Vous devez garder au moins un familier actif.", GameData.PALETTE["copper"])
				return
			fam["equipped"] = false
			toast_message.emit("%s retiré de l'équipe." % str(fam.get("name", species)), GameData.PALETTE["ash"])
		else:
			if current.size() >= get_max_familiar_slots():
				toast_message.emit("Familier débloqué ! Emplacement suivant au niveau 8 puis 24.", GameData.PALETTE["copper"])
				state["familiars"] = fams
				AudioManager.play_sfx("ui_click")
				familiar_changed.emit()
				mark_dirty()
				return
			fam["equipped"] = true
			toast_message.emit("%s rejoint votre équipe !" % str(fam.get("name", species)), GameData.PALETTE["gold"])
		state["familiars"] = fams
		AudioManager.play_sfx("ui_click")
		familiar_changed.emit()
		mark_dirty()
		return
	toast_message.emit("Familier introuvable.", GameData.PALETTE["blood"])

func feed_or_evolve_familiar(species: String) -> void:
	var fams: Array = state.get("familiars", [])
	for f in fams:
		if f["species"] == species and f["unlocked"]:
			var lvl := int(f.get("level", 1))
			var evo := int(f.get("evolution", 1))
			var can_evo := (lvl >= evo * 5 and evo < 3)
			if can_evo:
				var shard_cost := evo * 8
				if int(state.get("dragonShards", 0)) < shard_cost:
					toast_message.emit("Requiert %d Éclats Draconiques pour évoluer." % shard_cost, GameData.PALETTE["blood"])
					return
				state["dragonShards"] = int(state["dragonShards"]) - shard_cost
				f["evolution"] = evo + 1
				var evo_names: Array = GameData.FAMILIAR_META[species]["evo_names"]
				f["name"] = evo_names[mini(evo_names.size() - 1, evo)]
				AudioManager.play_sfx("forge_legendary")
				toast_message.emit("Évolution ! %s éveille sa forme %d !" % [f["name"], evo + 1], GameData.PALETTE["ember"])
			else:
				var emb_cost := 10 + lvl * 6
				if int(state.get("embers", 0)) < emb_cost:
					toast_message.emit("Requiert %d Braises." % emb_cost, GameData.PALETTE["blood"])
					return
				state["embers"] = int(state["embers"]) - emb_cost
				f["level"] = lvl + 1
				AudioManager.play_sfx("level_up")
			familiar_changed.emit()
			mark_dirty()
			return

func upgrade_tech(tech_id: String) -> bool:
	var requirements := {
		"ash_harvest": "furnace_heat",
		"offline_echo": "ash_harvest",
		"obsidian_edge": "furnace_heat",
		"blood_precision": "obsidian_edge",
		"draconic_temper": "obsidian_edge",
		"familiar_bond": "furnace_heat",
		"ancient_runes": "familiar_bond",
	}
	for node in GameData.TECH_TREE:
		if node["id"] == tech_id:
			var required_id := str(requirements.get(tech_id, ""))
			if required_id != "" and int(state.get("tech", {}).get(required_id, 0)) <= 0:
				var required_name := ""
				for required_node in GameData.TECH_TREE:
					if str(required_node["id"]) == required_id:
						required_name = str(required_node["name"])
						break
				toast_message.emit("Débloque d'abord : %s." % required_name, GameData.PALETTE["blood"])
				return false
			var cur := int(state.get("tech", {}).get(tech_id, 0))
			if cur >= int(node["max_level"]):
				toast_message.emit("Technologie au niveau maximal.", GameData.PALETTE["gold"])
				return false
			var g_cost := int(round(float(node["base_cost_gold"]) * pow(1.42, cur)))
			var e_cost := int(round(float(node["base_cost_embers"]) * pow(1.35, cur)))
			if int(state.get("gold", 0)) < g_cost or int(state.get("embers", 0)) < e_cost:
				toast_message.emit("Coût : %d Or & %d Braises." % [g_cost, e_cost], GameData.PALETTE["blood"])
				return false
			state["gold"] = int(state["gold"]) - g_cost
			state["embers"] = int(state["embers"]) - e_cost
			state["tech"][tech_id] = cur + 1
			AudioManager.play_sfx("level_up")
			toast_message.emit("%s niveau %d !" % [node["name"], cur + 1], GameData.PALETTE["gold"])
			mark_dirty()
			return true
	return false
