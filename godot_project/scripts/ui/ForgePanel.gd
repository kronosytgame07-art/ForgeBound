class_name ForgePanel
extends Control

var _furnace_sp: Sprite2D
var _anvil_sp: Sprite2D
var _crystal_l: Sprite2D
var _crystal_r: Sprite2D
var _beam_sp: Sprite2D
var _spark_particles: CPUParticles2D
var _smoke_particles: CPUParticles2D

var _forge_lvl_lbl: Label
var _forge_xp_bar: ProgressBar
var _forge_btn: Button
var _auto_btn: Button
var _reveal_panel: PanelContainer
var _reveal_icon: TextureRect
var _reveal_slot_bg: TextureRect
var _reveal_title: Label
var _reveal_stats: Label
var _reveal_affix: Label
var _equip_btn: Button
var _keep_btn: Button
var _salvage_btn: Button

var _last_forged_item: Dictionary = {}
var _auto_forge: bool = false
var _forge_in_progress: bool = false
var _auto_min_rarity: String = "rare"
var _auto_stop_better: bool = true
var _filter_btn: Button
var _auto_timer: float = 0.0
var _anim_timer: float = 0.0
var _furnace_f: int = 0
var _crystal_f: int = 0
var _anvil_striking: bool = false
var _anvil_f: int = 0
var _beam_active: bool = false
var _beam_f: int = 0

const RARITY_ORDER := {"common": 1, "rare": 2, "epic": 3, "legendary": 4, "mythic": 5}
const RARITY_CYCLE := ["common", "rare", "epic", "legendary", "mythic"]

func _ready() -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_build_ui()
	GameState.state_changed.connect(_refresh_ui)
	GameState.item_forged.connect(_on_item_forged)
	CloudClient.server_forge_completed.connect(_on_server_forge_completed)
	_refresh_ui()

func _build_ui() -> void:
	var root := VBoxContainer.new()
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.add_theme_constant_override("separation", 4)
	add_child(root)

	# Monumental Animated Forge Stage
	var stage_holder := PanelContainer.new()
	stage_holder.add_theme_stylebox_override("panel", PixelTheme.panel_style("res://assets/ui/panel_copper_frame.png", 6))
	stage_holder.custom_minimum_size = Vector2(0, 168)
	root.add_child(stage_holder)

	var clip := Control.new()
	clip.clip_contents = true
	clip.custom_minimum_size = Vector2(0, 156)
	stage_holder.add_child(clip)

	var bg := TextureRect.new()
	bg.texture = load("res://assets/sprites/environments/forge_sanctum_bg.png")
	bg.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	bg.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	bg.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	clip.add_child(bg)

	# Animated 2D overlays inside Forge Sanctum
	var fx_layer := Node2D.new()
	clip.add_child(fx_layer)

	_furnace_sp = Sprite2D.new()
	_furnace_sp.texture = load("res://assets/sprites/forge/forge_furnace_overlay.png")
	_furnace_sp.hframes = 8
	_furnace_sp.position = Vector2(170, 62)
	_furnace_sp.scale = Vector2(1.05, 1.05)
	_furnace_sp.modulate = Color(1, 1, 1, 0.85)
	fx_layer.add_child(_furnace_sp)

	_crystal_l = Sprite2D.new()
	_crystal_l.texture = load("res://assets/sprites/forge/forge_crystal_anim.png")
	_crystal_l.hframes = 6
	_crystal_l.position = Vector2(38, 108)
	_crystal_l.scale = Vector2(0.75, 0.75)
	fx_layer.add_child(_crystal_l)

	_crystal_r = Sprite2D.new()
	_crystal_r.texture = load("res://assets/sprites/forge/forge_crystal_anim.png")
	_crystal_r.hframes = 6
	_crystal_r.position = Vector2(302, 108)
	_crystal_r.scale = Vector2(0.75, 0.75)
	fx_layer.add_child(_crystal_r)

	_anvil_sp = Sprite2D.new()
	_anvil_sp.texture = load("res://assets/sprites/forge/forge_anvil_anim.png")
	_anvil_sp.hframes = 6
	_anvil_sp.position = Vector2(170, 118)
	_anvil_sp.scale = Vector2(1.15, 1.15)
	fx_layer.add_child(_anvil_sp)

	_beam_sp = Sprite2D.new()
	_beam_sp.texture = load("res://assets/sprites/vfx/vfx_legendary_beam.png")
	_beam_sp.hframes = 6
	_beam_sp.position = Vector2(170, 74)
	_beam_sp.scale = Vector2(1.4, 1.3)
	_beam_sp.visible = false
	fx_layer.add_child(_beam_sp)

	# Volumetric pixel smoke
	_smoke_particles = CPUParticles2D.new()
	_smoke_particles.position = Vector2(170, 46)
	_smoke_particles.amount = 14
	_smoke_particles.lifetime = 2.4
	_smoke_particles.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
	_smoke_particles.emission_rect_extents = Vector2(40, 8)
	_smoke_particles.direction = Vector2(0, -1)
	_smoke_particles.spread = 22.0
	_smoke_particles.initial_velocity_min = 10.0
	_smoke_particles.initial_velocity_max = 22.0
	_smoke_particles.scale_amount_min = 3.0
	_smoke_particles.scale_amount_max = 6.0
	_smoke_particles.color = Color("#45434B", 0.42)
	fx_layer.add_child(_smoke_particles)

	# Anvil strike sparks
	_spark_particles = CPUParticles2D.new()
	_spark_particles.position = Vector2(170, 112)
	_spark_particles.emitting = false
	_spark_particles.one_shot = true
	_spark_particles.explosiveness = 0.9
	_spark_particles.amount = 26
	_spark_particles.lifetime = 0.65
	_spark_particles.direction = Vector2(0, -1)
	_spark_particles.spread = 85.0
	_spark_particles.initial_velocity_min = 45.0
	_spark_particles.initial_velocity_max = 105.0
	_spark_particles.gravity = Vector2(0, 160)
	_spark_particles.scale_amount_min = 1.5
	_spark_particles.scale_amount_max = 2.8
	_spark_particles.color = Color("#FFE08A")
	fx_layer.add_child(_spark_particles)

	# Forge Level Overlay Header
	var header_hbox := HBoxContainer.new()
	header_hbox.position = Vector2(8, 4)
	header_hbox.size = Vector2(324, 22)
	clip.add_child(header_hbox)

	_forge_lvl_lbl = PixelTheme.make_label("Forge Niv. 1", 11, GameData.PALETTE["gold"])
	header_hbox.add_child(_forge_lvl_lbl)

	var spc := Control.new()
	spc.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	header_hbox.add_child(spc)

	_forge_xp_bar = PixelTheme.make_progress_bar(GameData.PALETTE["ember"], 8)
	_forge_xp_bar.custom_minimum_size = Vector2(120, 8)
	header_hbox.add_child(_forge_xp_bar)

	# Forged Item Reveal / Comparison Strip
	_reveal_panel = PixelTheme.make_panel("res://assets/ui/panel_dark_steel.png", 6)
	_reveal_panel.custom_minimum_size = Vector2(0, 94)
	root.add_child(_reveal_panel)

	var rev_h := HBoxContainer.new()
	rev_h.add_theme_constant_override("separation", 8)
	_reveal_panel.add_child(rev_h)

	_reveal_slot_bg = TextureRect.new()
	_reveal_slot_bg.texture = load("res://assets/ui/slot_empty.png")
	_reveal_slot_bg.custom_minimum_size = Vector2(52, 52)
	_reveal_slot_bg.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_reveal_slot_bg.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	_reveal_slot_bg.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	_reveal_slot_bg.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	rev_h.add_child(_reveal_slot_bg)

	_reveal_icon = TextureRect.new()
	_reveal_icon.set_anchors_preset(Control.PRESET_FULL_RECT)
	_reveal_icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	_reveal_icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_reveal_icon.custom_minimum_size = Vector2(44, 44)
	_reveal_icon.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_reveal_icon.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_reveal_slot_bg.add_child(_reveal_icon)

	var rev_info := VBoxContainer.new()
	rev_info.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	rev_info.add_theme_constant_override("separation", 1)
	rev_h.add_child(rev_info)

	_reveal_title = PixelTheme.make_label("Frappez l'Enclume pour forger !", 11, GameData.PALETTE["gold"])
	rev_info.add_child(_reveal_title)
	_reveal_stats = PixelTheme.make_label("10 emplacements modulaires • Raretés jusqu'à Mythique", 9, GameData.PALETTE["ash"])
	rev_info.add_child(_reveal_stats)
	_reveal_affix = PixelTheme.make_label("", 8, GameData.PALETTE["ember"])
	rev_info.add_child(_reveal_affix)

	var act_v := VBoxContainer.new()
	act_v.add_theme_constant_override("separation", 4)
	rev_h.add_child(act_v)

	_equip_btn = Button.new()
	_equip_btn.text = "Équiper"
	_equip_btn.custom_minimum_size = Vector2(68, 24)
	PixelTheme.style_button(_equip_btn, "gold")
	_equip_btn.disabled = true
	_equip_btn.pressed.connect(_on_equip_pressed)
	act_v.add_child(_equip_btn)

	_keep_btn = Button.new()
	_keep_btn.text = "Garder"
	_keep_btn.custom_minimum_size = Vector2(68, 24)
	PixelTheme.style_button(_keep_btn, "dark")
	_keep_btn.disabled = true
	_keep_btn.pressed.connect(_on_keep_pressed)
	act_v.add_child(_keep_btn)

	_salvage_btn = Button.new()
	_salvage_btn.text = "Démonter"
	_salvage_btn.custom_minimum_size = Vector2(68, 24)
	PixelTheme.style_button(_salvage_btn, "blood")
	_salvage_btn.disabled = true
	_salvage_btn.pressed.connect(_on_salvage_pressed)
	act_v.add_child(_salvage_btn)

	# Forge Action Controls
	var btn_h := HBoxContainer.new()
	btn_h.add_theme_constant_override("separation", 6)
	root.add_child(btn_h)

	_forge_btn = Button.new()
	_forge_btn.text = "FORGER (1 Enclume)"
	_forge_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_forge_btn.custom_minimum_size = Vector2(0, 38)
	PixelTheme.style_button(_forge_btn, "copper")
	_forge_btn.pressed.connect(_trigger_forge)
	btn_h.add_child(_forge_btn)

	_auto_btn = Button.new()
	_auto_btn.text = "Auto: OFF"
	_auto_btn.custom_minimum_size = Vector2(78, 38)
	PixelTheme.style_button(_auto_btn, "dark")
	_auto_btn.pressed.connect(func():
		_auto_forge = not _auto_forge
		_auto_btn.text = "AUTO: STOP" if _auto_forge else "AUTO: OFF"
		AudioManager.play_sfx("ui_click")
		_auto_timer = 0.0
		if _auto_forge and not _forge_in_progress:
			_trigger_forge()
	)
	btn_h.add_child(_auto_btn)

	_filter_btn = Button.new()
	_filter_btn.text = "Cible: Rare"
	_filter_btn.custom_minimum_size = Vector2(82, 38)
	PixelTheme.style_button(_filter_btn, "dark")
	_filter_btn.pressed.connect(func():
		var idx := (RARITY_CYCLE.find(_auto_min_rarity) + 1) % RARITY_CYCLE.size()
		_auto_min_rarity = RARITY_CYCLE[idx]
		var lbl := str(GameData.RARITY_INFO.get(_auto_min_rarity, {}).get("label", _auto_min_rarity))
		_filter_btn.text = "Cible: %s" % lbl.substr(0, 4)
		AudioManager.play_sfx("ui_click")
	)
	btn_h.add_child(_filter_btn)

func _process(delta: float) -> void:
	_anim_timer += delta
	if _anim_timer >= 0.11:
		_anim_timer = 0.0
		_furnace_f = (_furnace_f + 1) % 8
		_crystal_f = (_crystal_f + 1) % 6
		_furnace_sp.frame = _furnace_f
		_crystal_l.frame = _crystal_f
		_crystal_r.frame = (_crystal_f + 3) % 6

		if _anvil_striking:
			_anvil_f += 1
			if _anvil_f >= 6:
				_anvil_f = 0
				_anvil_striking = false
			_anvil_sp.frame = _anvil_f

		if _beam_active:
			_beam_f += 1
			if _beam_f >= 6:
				_beam_f = 0
				_beam_active = false
				_beam_sp.visible = false
			else:
				_beam_sp.frame = _beam_f

	if _auto_forge and visible and not _forge_in_progress:
		_auto_timer += delta
		if _auto_timer >= 1.35:
			_auto_timer = 0.0
			_trigger_forge()

func _trigger_forge() -> void:
	if _forge_in_progress:
		return
	_forge_in_progress = true
	_forge_btn.disabled = true
	_auto_btn.disabled = true
	_anvil_striking = true
	_anvil_f = 0
	_spark_particles.restart()
	_spark_particles.emitting = true

	if CloudClient.is_connected and CloudClient.token != "":
		CloudClient.forge_craft_server()
	else:
		var crafted: Dictionary = GameState.forge_local_item()
		if crafted.is_empty():
			_forge_in_progress = false
			_forge_btn.disabled = false
			_auto_btn.disabled = false
			if _auto_forge:
				_auto_forge = false
				_auto_btn.text = "AUTO: OFF"
				GameState.toast_message.emit("Auto-forge arrêté : ressources insuffisantes.", GameData.PALETTE["blood"])

func _on_server_forge_completed(success: bool, data: Dictionary) -> void:
	if not success or not data.has("item"):
		_forge_in_progress = false
		_forge_btn.disabled = false
		_auto_btn.disabled = false
		if not success:
			var crafted: Dictionary = GameState.forge_local_item()
			if crafted.is_empty() and _auto_forge:
				_auto_forge = false
				_auto_btn.text = "AUTO: OFF"
				GameState.toast_message.emit("Auto-forge arrêté : ressources insuffisantes.", GameData.PALETTE["blood"])
		return
	var item: Dictionary = data["item"]
	GameState.state["forgeLevel"] = int(data.get("forgeLevel", GameState.state.get("forgeLevel", 1)))
	GameState.state["forgeXp"] = int(data.get("forgeXp", GameState.state.get("forgeXp", 0)))
	GameState.state["gold"] = int(data.get("gold", GameState.state.get("gold", 0)))
	GameState.state["anvilCharges"] = int(data.get("anvilCharges", GameState.state.get("anvilCharges", 0)))
	var inv: Array = GameState.state.get("inventory", [])
	inv.push_front(item)
	GameState.state["inventory"] = inv
	var codex: Array = GameState.state.get("codex", [])
	if not codex.has(item["spriteId"]):
		codex.append(item["spriteId"])
	if str(item.get("rarity", "")) in ["legendary", "mythic"]:
		AudioManager.play_sfx("forge_legendary")
	else:
		AudioManager.play_sfx("anvil_hit")
	GameState.item_forged.emit(item)
	GameState.state_changed.emit()

func _item_power(it) -> int:
	if typeof(it) != TYPE_DICTIONARY or not it.has("stats"):
		return 0
	var st: Dictionary = it["stats"]
	var mult := (1.0 + (maxi(1, int(it.get("level", 1))) - 1) * 0.14) * (1.0 + maxi(0, int(it.get("evolution", 0))) * 0.28)
	return int(round((float(st.get("atk", 0)) * 4.2 + float(st.get("def", 0)) * 3.1 + float(st.get("hp", 0)) * 0.45) * mult + float(st.get("crit", 0.0)) * 420.0))

func _scaled_stat(it: Variant, stat: String) -> float:
	if typeof(it) != TYPE_DICTIONARY or not it.has("stats"):
		return 0.0
	var st: Dictionary = it["stats"]
	var mult := (1.0 + (maxi(1, int(it.get("level", 1))) - 1) * 0.14) * (1.0 + maxi(0, int(it.get("evolution", 0))) * 0.28)
	return float(st.get(stat, 0.0)) * mult

func _on_item_forged(item: Dictionary) -> void:
	_forge_in_progress = false
	_forge_btn.disabled = false
	_auto_btn.disabled = false
	var rarity := str(item.get("rarity", "common"))
	var r_info: Dictionary = GameData.RARITY_INFO.get(rarity, GameData.RARITY_INFO["common"])
	var meets_rarity := int(RARITY_ORDER.get(rarity, 1)) >= int(RARITY_ORDER.get(_auto_min_rarity, 1))

	# Auto-forge sells every item below the selected rarity, even if its raw stats
	# happen to be higher. It continues at a controlled pace until the target drops.
	if _auto_forge and not meets_rarity:
		GameState.salvage_item(str(item.get("id", "")))
		_last_forged_item = {}
		_reveal_icon.texture = null
		_reveal_title.text = "OBJET RECYCLÉ · %s" % str(r_info["label"]).to_upper()
		_reveal_stats.text = "Recherche d'un objet %s ou supérieur…" % _auto_min_rarity.to_upper()
		_reveal_affix.text = "AUTO-FORGE EN COURS"
		_equip_btn.disabled = true
		_salvage_btn.disabled = true
		_auto_timer = 0.0
		return

	# A matching rarity pauses automation so the player can inspect and equip it.
	if _auto_forge and meets_rarity:
		_auto_forge = false
		_auto_btn.text = "AUTO: PRÊT"
		GameState.toast_message.emit("Objet %s obtenu : vérifiez la comparaison !" % str(r_info["label"]), r_info["color"])

	_last_forged_item = item
	_reveal_slot_bg.texture = load(str(r_info["slot_tex"]))
	_reveal_icon.texture = null
	var ic_path := GameData.get_item_icon_path_for_item(item)
	if ResourceLoader.exists(ic_path):
		_reveal_icon.texture = load(ic_path)

	var slot_key := str(item.get("slot", ""))
	var slot_lbl: String = GameData.SLOT_LABELS.get(slot_key, "")
	var eq: Dictionary = GameState.state.get("equipped", {})
	var previous = eq.get(slot_key, null)
	var old_power := _item_power(previous)
	var new_power := _item_power(item)
	var diff_pwr := new_power - old_power
	var st: Dictionary = item.get("stats", {})
	var old_stats: Dictionary = previous.get("stats", {}) if typeof(previous) == TYPE_DICTIONARY else {}
	var atk_delta := int(round(_scaled_stat(item, "atk") - _scaled_stat(previous, "atk")))
	var hp_delta := int(round(_scaled_stat(item, "hp") - _scaled_stat(previous, "hp")))
	var def_delta := int(round(_scaled_stat(item, "def") - _scaled_stat(previous, "def")))
	var crit_delta := (_scaled_stat(item, "crit") - _scaled_stat(previous, "crit")) * 100.0

	_reveal_title.text = "[%s] %s" % [str(r_info["label"]), str(item.get("name", ""))]
	_reveal_title.add_theme_color_override("font_color", r_info["color"])
	var verdict := "MEILLEUR" if diff_pwr > 0 else ("ÉQUIVALENT" if diff_pwr == 0 else "MOINS BON")
	_reveal_stats.text = "%s · ATQ %+d PV %+d DEF %+d CRIT %+.1f%%" % [
		slot_lbl, atk_delta, hp_delta, def_delta, crit_delta
	]
	if typeof(previous) == TYPE_DICTIONARY:
		_reveal_affix.text = "%s · ÉQUIPÉ %d → TROUVÉ %d (%+d)" % [
			verdict, old_power, new_power, diff_pwr
		]
	else:
		_reveal_affix.text = "NOUVEL EMPLACEMENT · %d PUISSANCE" % new_power
	_reveal_affix.add_theme_color_override("font_color", GameData.PALETTE["gold"] if diff_pwr >= 0 else GameData.PALETTE["blood"])
	var affix := str(item.get("affix", ""))
	if not affix.is_empty():
		_reveal_affix.text += " · " + affix

	_equip_btn.disabled = false
	_keep_btn.disabled = false
	_salvage_btn.disabled = false
	if rarity in ["legendary", "mythic"]:
		_beam_active = true
		_beam_f = 0
		_beam_sp.visible = true
		_beam_sp.frame = 0
		GameState.toast_message.emit("FORGE LÉGENDAIRE : %s !" % item["name"], GameData.PALETTE["gold"])

func _on_equip_pressed() -> void:
	if _last_forged_item.is_empty():
		return
	GameState.equip_item(str(_last_forged_item["id"]))
	_last_forged_item = {}
	_equip_btn.disabled = true
	_keep_btn.disabled = true
	_salvage_btn.disabled = true
	_reveal_title.text = "Équipé sur votre Héritier !"

func _on_keep_pressed() -> void:
	if _last_forged_item.is_empty():
		return
	# The forged item is already in inventory; keeping it simply closes the decision.
	_last_forged_item = {}
	_equip_btn.disabled = true
	_keep_btn.disabled = true
	_salvage_btn.disabled = true
	_reveal_title.text = "Conservé dans la réserve."
	_reveal_affix.text = "Vous pourrez l'équiper depuis l'inventaire."

func _on_salvage_pressed() -> void:
	if _last_forged_item.is_empty():
		return
	GameState.salvage_item(str(_last_forged_item["id"]))
	_last_forged_item = {}
	_equip_btn.disabled = true
	_keep_btn.disabled = true
	_salvage_btn.disabled = true
	_reveal_title.text = "Démonté en Or et Braises."

func _refresh_ui() -> void:
	var flvl := int(GameState.state.get("forgeLevel", 1))
	var fxp := int(GameState.state.get("forgeXp", 0))
	var charges := int(GameState.state.get("anvilCharges", 0))
	_forge_lvl_lbl.text = "La Forge Monumentale • Niv. %d" % flvl
	_forge_xp_bar.max_value = flvl * 100
	_forge_xp_bar.value = fxp
	_forge_btn.disabled = _forge_in_progress
	_auto_btn.disabled = _forge_in_progress
	if charges > 0:
		_forge_btn.text = "FORGER (%d Charges d'Enclume)" % charges
	else:
		_forge_btn.text = "FORGER (%d Or)" % GameState.forge_cost_gold()
