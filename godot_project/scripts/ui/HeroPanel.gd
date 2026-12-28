class_name HeroPanel
extends Control

var _preview_hero: ModularHero
var _mode_btn: Button
var _stats_lbl: Label
var _selected_slot: String = "main_weapon"
var _slot_buttons: Dictionary = {}
var _slot_detail_lbl: Label
var _slot_detail_icon: TextureRect
var _slot_detail_frame: TextureRect
var _upgrade_btn: Button
var _evolve_btn: Button
var _inv_grid: VBoxContainer

func _ready() -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_build_ui()
	GameState.state_changed.connect(_refresh)
	GameState.equipment_changed.connect(_refresh)
	_refresh()

func _build_ui() -> void:
	var scroll := ScrollContainer.new()
	scroll.set_anchors_preset(Control.PRESET_FULL_RECT)
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	add_child(scroll)

	var root := VBoxContainer.new()
	root.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	root.add_theme_constant_override("separation", 6)
	scroll.add_child(root)

	# Upper Modular Character Showcase + 10 Equipment Slots
	var top_panel := PixelTheme.make_panel("res://assets/ui/panel_gold_ornate.png", 6)
	root.add_child(top_panel)

	var top_v := VBoxContainer.new()
	top_v.add_theme_constant_override("separation", 4)
	top_panel.add_child(top_v)

	var header := HBoxContainer.new()
	top_v.add_child(header)
	header.add_child(PixelTheme.make_label("HÉRITIER DE LA FORGE · ÉQUIPEMENT", 10, GameData.PALETTE["gold"]))

	# Left 5 slots | Center Hero Preview | Right 5 slots
	var equip_h := HBoxContainer.new()
	equip_h.add_theme_constant_override("separation", 6)
	top_v.add_child(equip_h)

	var left_col := VBoxContainer.new()
	left_col.add_theme_constant_override("separation", 3)
	equip_h.add_child(left_col)
	for slot in ["helmet", "pauldrons", "chestplate", "gloves", "belt"]:
		left_col.add_child(_create_slot_tile(slot))

	# Center Hero Live Rig Box
	var center_v := VBoxContainer.new()
	center_v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	center_v.alignment = BoxContainer.ALIGNMENT_CENTER
	equip_h.add_child(center_v)

	var hero_stage := PanelContainer.new()
	hero_stage.add_theme_stylebox_override("panel", PixelTheme.panel_style("res://assets/ui/panel_dark_steel.png", 4))
	hero_stage.custom_minimum_size = Vector2(140, 150)
	center_v.add_child(hero_stage)

	var hero_holder := Control.new()
	hero_holder.custom_minimum_size = Vector2(132, 142)
	hero_stage.add_child(hero_holder)

	_preview_hero = ModularHero.new()
	_preview_hero.position = Vector2(68, 126)
	_preview_hero.scale = Vector2(1.45, 1.45)
	hero_holder.add_child(_preview_hero)

	_stats_lbl = PixelTheme.make_label("", 9, GameData.PALETTE["ash"])
	_stats_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	center_v.add_child(_stats_lbl)

	var right_col := VBoxContainer.new()
	right_col.add_theme_constant_override("separation", 3)
	equip_h.add_child(right_col)
	for slot in ["main_weapon", "offhand", "greaves", "boots", "accessory"]:
		right_col.add_child(_create_slot_tile(slot))

	# Selected Slot Upgrade & Evolution Bar
	var upg_panel := PixelTheme.make_panel("res://assets/ui/panel_copper_frame.png", 6)
	root.add_child(upg_panel)
	var upg_v := VBoxContainer.new()
	upg_v.add_theme_constant_override("separation", 4)
	upg_panel.add_child(upg_v)

	var detail_row := HBoxContainer.new()
	detail_row.add_theme_constant_override("separation", 8)
	upg_v.add_child(detail_row)

	_slot_detail_frame = TextureRect.new()
	_slot_detail_frame.texture = load("res://assets/ui/slot_empty.png")
	_slot_detail_frame.custom_minimum_size = Vector2(52, 52)
	_slot_detail_frame.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_slot_detail_frame.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	_slot_detail_frame.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	detail_row.add_child(_slot_detail_frame)

	_slot_detail_icon = TextureRect.new()
	_slot_detail_icon.set_anchors_preset(Control.PRESET_FULL_RECT)
	_slot_detail_icon.offset_left = 5
	_slot_detail_icon.offset_top = 5
	_slot_detail_icon.offset_right = -5
	_slot_detail_icon.offset_bottom = -5
	_slot_detail_icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_slot_detail_icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	_slot_detail_icon.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_slot_detail_icon.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_slot_detail_frame.add_child(_slot_detail_icon)

	_slot_detail_lbl = PixelTheme.make_label("Sélectionnez un emplacement", 10, GameData.PALETTE["gold"])
	_slot_detail_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_slot_detail_lbl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_slot_detail_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	detail_row.add_child(_slot_detail_lbl)

	var upg_btns := HBoxContainer.new()
	upg_btns.add_theme_constant_override("separation", 6)
	upg_v.add_child(upg_btns)

	_upgrade_btn = Button.new()
	_upgrade_btn.text = "Améliorer (+Niv)"
	_upgrade_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	PixelTheme.style_button(_upgrade_btn, "copper")
	_upgrade_btn.pressed.connect(func(): GameState.upgrade_equipped_slot(_selected_slot))
	upg_btns.add_child(_upgrade_btn)

	_evolve_btn = Button.new()
	_evolve_btn.text = "ÉVOLUER"
	_evolve_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	PixelTheme.style_button(_evolve_btn, "gold")
	_evolve_btn.pressed.connect(func(): GameState.evolve_equipped_slot(_selected_slot))
	upg_btns.add_child(_evolve_btn)

	# Inventory Section
	var inv_panel := PixelTheme.make_panel("res://assets/ui/panel_dark_steel.png", 6)
	root.add_child(inv_panel)
	var inv_v := VBoxContainer.new()
	inv_v.add_theme_constant_override("separation", 4)
	inv_panel.add_child(inv_v)
	inv_v.add_child(PixelTheme.make_label("INVENTAIRE DE FORGE", 11, GameData.PALETTE["gold"]))

	_inv_grid = VBoxContainer.new()
	_inv_grid.add_theme_constant_override("separation", 4)
	inv_v.add_child(_inv_grid)

func _create_slot_tile(slot: String) -> Control:
	var btn := Button.new()
	btn.custom_minimum_size = Vector2(42, 42)
	btn.flat = true
	btn.tooltip_text = str(GameData.SLOT_LABELS.get(slot, slot))

	var bg := TextureRect.new()
	bg.name = "Bg"
	bg.texture = load("res://assets/ui/slot_empty.png")
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	bg.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	btn.add_child(bg)

	var ic := TextureRect.new()
	ic.name = "Icon"
	ic.set_anchors_preset(Control.PRESET_FULL_RECT)
	ic.offset_left = 4
	ic.offset_top = 4
	ic.offset_right = -4
	ic.offset_bottom = -4
	ic.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	ic.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	ic.mouse_filter = Control.MOUSE_FILTER_IGNORE
	btn.add_child(ic)

	btn.pressed.connect(func():
		_selected_slot = slot
		AudioManager.play_sfx("ui_click")
		_refresh()
	)
	_slot_buttons[slot] = btn
	return btn

func _refresh() -> void:
	var stats := GameState.get_derived_stats()
	_stats_lbl.text = "PUIS %d  •  ATQ %d\nPV %d  •  DEF %d  •  CRIT %.1f%%" % [
		int(stats["power"]), int(stats["atk"]), int(stats["hp"]), int(stats["def"]), float(stats["crit"]) * 100.0
	]

	var eq: Dictionary = GameState.state.get("equipped", {})
	for slot in GameData.EQUIPMENT_SLOTS:
		var btn: Button = _slot_buttons[slot]
		var bg: TextureRect = btn.get_node("Bg")
		var ic: TextureRect = btn.get_node("Icon")
		var item = eq.get(slot, null)
		if typeof(item) == TYPE_DICTIONARY:
			var r_info: Dictionary = GameData.RARITY_INFO.get(str(item.get("rarity", "common")), GameData.RARITY_INFO["common"])
			bg.texture = load(str(r_info["slot_tex"]))
			var p := GameData.get_item_icon_path(str(item.get("spriteId", "")))
			ic.texture = load(p) if ResourceLoader.exists(p) else null
		else:
			bg.texture = load("res://assets/ui/slot_empty.png")
			ic.texture = null
		btn.modulate = Color(1.2, 1.12, 0.95) if slot == _selected_slot else Color.WHITE

	# Selected slot details
	var sel = eq.get(_selected_slot, null)
	if typeof(sel) == TYPE_DICTIONARY:
		var selected_icon_path := GameData.get_item_icon_path(str(sel.get("spriteId", "")))
		_slot_detail_icon.texture = load(selected_icon_path) if ResourceLoader.exists(selected_icon_path) else null
		var selected_rarity: Dictionary = GameData.RARITY_INFO.get(str(sel.get("rarity", "common")), GameData.RARITY_INFO["common"])
		_slot_detail_frame.texture = load(str(selected_rarity["slot_tex"]))
		var ilvl := int(sel.get("level", 1))
		var evo := int(sel.get("evolution", 0))
		var evolution_label := "ÉVO %d" % evo if evo > 0 else ""
		_slot_detail_lbl.text = "%s : %s +%d %s" % [GameData.SLOT_LABELS[_selected_slot], sel["name"], ilvl, evolution_label]
		_upgrade_btn.disabled = false
		_upgrade_btn.text = "Améliorer (%d Or / %d Br.)" % [40 + ilvl * 25, 5 + ilvl * 3]
		_evolve_btn.disabled = evo >= 3
		_evolve_btn.text = "ÉVOLUTION MAX" if evo >= 3 else "ÉVOLUER · RANG %d (%d ÉCLATS)" % [evo + 1, 5 + evo * 6]
	else:
		_slot_detail_icon.texture = null
		_slot_detail_frame.texture = load("res://assets/ui/slot_empty.png")
		_slot_detail_lbl.text = "%s : Emplacement vide — Forgez pour équiper !" % GameData.SLOT_LABELS[_selected_slot]
		_upgrade_btn.disabled = true
		_evolve_btn.disabled = true

	# Refresh inventory rows
	for ch in _inv_grid.get_children():
		ch.queue_free()

	var inv: Array = GameState.state.get("inventory", [])
	if inv.is_empty():
		_inv_grid.add_child(PixelTheme.make_label("Votre sac de forge est vide.", 10, GameData.PALETTE["steel"]))
		return

	for i in range(mini(20, inv.size())):
		var item: Dictionary = inv[i]
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 6)
		_inv_grid.add_child(row)

		var r_info: Dictionary = GameData.RARITY_INFO.get(str(item.get("rarity", "common")), GameData.RARITY_INFO["common"])
		var slot_bg := TextureRect.new()
		slot_bg.texture = load(str(r_info["slot_tex"]))
		slot_bg.custom_minimum_size = Vector2(38, 38)
		slot_bg.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		row.add_child(slot_bg)

		var icon := TextureRect.new()
		var p := GameData.get_item_icon_path(str(item.get("spriteId", "")))
		if ResourceLoader.exists(p):
			icon.texture = load(p)
		icon.set_anchors_preset(Control.PRESET_FULL_RECT)
		icon.offset_left = 4
		icon.offset_top = 4
		icon.offset_right = -4
		icon.offset_bottom = -4
		icon.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		icon.mouse_filter = Control.MOUSE_FILTER_IGNORE
		icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		slot_bg.add_child(icon)

		var info_v := VBoxContainer.new()
		info_v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		row.add_child(info_v)
		info_v.add_child(PixelTheme.make_label("%s (%s)" % [item["name"], GameData.SLOT_LABELS.get(item["slot"], "")], 10, r_info["color"]))
		var st: Dictionary = item.get("stats", {})
		info_v.add_child(PixelTheme.make_label("ATQ %d • PV %d • DEF %d" % [int(st.get("atk", 0)), int(st.get("hp", 0)), int(st.get("def", 0))], 9, GameData.PALETTE["ash"]))

		var iid := str(item["id"])
		var eq_b := Button.new()
		eq_b.text = "Équiper"
		eq_b.custom_minimum_size = Vector2(56, 26)
		PixelTheme.style_button(eq_b, "gold")
		eq_b.pressed.connect(func(): GameState.equip_item(iid))
		row.add_child(eq_b)

		var fnd_b := Button.new()
		fnd_b.text = "Fondre"
		fnd_b.custom_minimum_size = Vector2(52, 26)
		PixelTheme.style_button(fnd_b, "blood")
		fnd_b.pressed.connect(func(): GameState.salvage_item(iid))
		row.add_child(fnd_b)
