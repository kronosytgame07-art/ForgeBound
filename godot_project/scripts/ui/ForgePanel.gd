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
var _salvage_btn: Button

var _last_forged_item: Dictionary = {}
var _auto_forge: bool = false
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
	stage_holder.custom_minimum_size = Vector2(352, 168)
	root.add_child(stage_holder)

	var clip := Control.new()
	clip.clip_contents = true
	clip.custom_minimum_size = Vector2(340, 156)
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
	_reveal_panel.custom_minimum_size = Vector2(352, 74)
	root.add_child(_reveal_panel)

	var rev_h := HBoxContainer.new()
	rev_h.add_theme_constant_override("separation", 8)
	_reveal_panel.add_child(rev_h)

	_reveal_slot_bg = TextureRect.new()
	_reveal_slot_bg.texture = load("res://assets/ui/slot_empty.png")
	_reveal_slot_bg.custom_minimum_size = Vector2(48, 48)
	_reveal_slot_bg.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	rev_h.add_child(_reveal_slot_bg)

	_reveal_icon = TextureRect.new()
	_reveal_icon.set_anchors_preset(Control.PRESET_FULL_RECT)
	_reveal_icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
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

	_salvage_btn = Button.new()
	_salvage_btn.text = "Fondre"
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
		_auto_btn.text = "Auto: ON" if _auto_forge else "Auto: OFF"
		AudioManager.play_sfx("ui_click")
		if _auto_forge:
			_auto_timer = 0.0
			_trigger_forge()
	)
	btn_h.add_child(_auto_btn)

	_filter_btn = Button.new()
	_filter_btn.text = "Min: Rare"
	_filter_btn.custom_minimum_size = Vector2(82, 38)
	PixelTheme.style_button(_filter_btn, "dark")
	_filter_btn.pressed.connect(func():
		var idx := (RARITY_CYCLE.find(_auto_min_rarity) + 1) % RARITY_CYCLE.size()
		_auto_min_rarity = RARITY_CYCLE[idx]
		var lbl := str(GameData.RARITY_INFO.get(_auto_min_rarity, {}).get("label", _auto_min_rarity))
		_filter_btn.text = "Min: %s" % lbl.substr(0, 4)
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

	if _auto_forge and visible:
		_auto_timer += delta
		if _auto_timer >= 0.45:
			_auto_timer = 0.0
			_trigger_forge()

func _trigger_forge() -> void:
	if not _last_forged_item.is_empty():
		GameState.salvage_item(str(_last_forged_item.get("id", "")))
		_last_forged_item = {}
	_anvil_striking = true
	_anvil_f = 0
	_spark_particles.restart()
	_spark_particles.emitting = true

	if CloudClient.is_connected and CloudClient.token != "":
		CloudClient.forge_craft_server()
	else:
		GameState.forge_local_item()

func _on_server_forge_completed(success: bool, data: Dictionary) -> void:
	if not success or not data.has("item"):
		if not success:
			GameState.forge_local_item()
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

func _on_item_forged(item: Dictionary) -> void:
	_last_forged_item = item
	var rarity := str(item.get("rarity", "common"))
	var r_info: Dictionary = GameData.RARITY_INFO.get(rarity, GameData.RARITY_INFO["common"])
	_reveal_slot_bg.texture = load(str(r_info["slot_tex"]))
	var ic_path := GameData.get_item_icon_path(str(item.get("spriteId", "")))
	if ResourceLoader.exists(ic_path):
		_reveal_icon.texture = load(ic_path)

	var slot_key := str(item.get("slot", ""))
	var slot_lbl: String = GameData.SLOT_LABELS.get(slot_key, "")
	var eq: Dictionary = GameState.state.get("equipped", {})
	var diff_pwr := _item_power(item) - _item_power(eq.get(slot_key, null))
	var meets_rarity := int(RARITY_ORDER.get(rarity, 1)) >= int(RARITY_ORDER.get(_auto_min_rarity, 1))
	var should_keep := meets_rarity or (_auto_stop_better and diff_pwr > 0)

	_reveal_title.text = "[%s] %s" % [str(r_info["label"]), str(item.get("name", ""))]
	_reveal_title.add_theme_color_override("font_color", r_info["color"])
	var st: Dictionary = item.get("stats", {})
	_reveal_stats.text = "%s • ATQ +%d  PV +%d  DEF +%d  CRIT +%.1f%%" % [
		slot_lbl,
		int(st.get("atk", 0)),
		int(st.get("hp", 0)),
		int(st.get("def", 0)),
		float(st.get("crit", 0.0)) * 100.0,
	]

	if not should_keep:
		GameState.salvage_item(str(item.get("id", "")))
		_last_forged_item = {}
		_reveal_affix.text = "VENDU AUTO (< %s)" % _auto_min_rarity.to_upper()
		_equip_btn.disabled = true
		_salvage_btn.disabled = true
		return

	_reveal_affix.text = str(item.get("affix", ""))
	_equip_btn.disabled = false
	_salvage_btn.disabled = false
	if _auto_forge:
		_auto_forge = false
		_auto_btn.text = "Auto: STOP"
		GameState.toast_message.emit("Auto-Forge arrêté : %s !" % str(item.get("name", "")), r_info["color"])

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
	_salvage_btn.disabled = true
	_reveal_title.text = "Équipé sur votre Héritier !"

func _on_salvage_pressed() -> void:
	if _last_forged_item.is_empty():
		return
	GameState.salvage_item(str(_last_forged_item["id"]))
	_last_forged_item = {}
	_equip_btn.disabled = true
	_salvage_btn.disabled = true
	_reveal_title.text = "Fondu en Or et Braises."

func _refresh_ui() -> void:
	var flvl := int(GameState.state.get("forgeLevel", 1))
	var fxp := int(GameState.state.get("forgeXp", 0))
	var charges := int(GameState.state.get("anvilCharges", 0))
	_forge_lvl_lbl.text = "La Forge Monumentale • Niv. %d" % flvl
	_forge_xp_bar.max_value = flvl * 100
	_forge_xp_bar.value = fxp
	if charges > 0:
		_forge_btn.text = "FORGER (%d Charges d'Enclume)" % charges
	else:
		_forge_btn.text = "FORGER (%d Or)" % GameState.forge_cost_gold()
