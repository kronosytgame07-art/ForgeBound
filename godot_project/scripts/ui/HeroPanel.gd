extends PanelContainer
class_name HeroPanel

var _stats_lbl: Label
var _slot_buttons: Dictionary = {}
var _selected_slot: String = "main_weapon"
var _slot_detail_back: TextureRect
var _slot_detail_frame: TextureRect
var _slot_detail_icon: TextureRect
var _slot_title_lbl: Label
var _slot_detail_lbl: Label
var _upgrade_btn: Button
var _evolve_btn: Button
var _inv_grid: VBoxContainer

func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	size_flags_horizontal = Control.SIZE_EXPAND_FILL
	size_flags_vertical = Control.SIZE_EXPAND_FILL
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color("141117")
	sb.border_color = Color("4a3c31")
	sb.border_width_left = 2
	sb.border_width_top = 2
	sb.border_width_right = 2
	sb.border_width_bottom = 2
	sb.corner_radius_top_left = 4
	sb.corner_radius_top_right = 4
	sb.corner_radius_bottom_right = 4
	sb.corner_radius_bottom_left = 4
	add_theme_stylebox_override("panel", sb)
	_build_ui()
	GameState.state_changed.connect(_refresh)
	GameState.inventory_changed.connect(_refresh)
	GameState.resources_changed.connect(_refresh)
	_refresh()

func _build_ui() -> void:
	var root := VBoxContainer.new()
	root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	root.offset_left = 12
	root.offset_top = 12
	root.offset_right = -12
	root.offset_bottom = -12
	root.add_theme_constant_override("separation", 10)
	add_child(root)

	root.add_child(PixelTheme.make_section_title("ÉQUIPEMENT DU FORGERON"))
	_stats_lbl = PixelTheme.make_label("", PixelTheme.COL_TEXT, 14)
	_stats_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	root.add_child(_stats_lbl)

	var eq_panel := PanelContainer.new()
	eq_panel.add_theme_stylebox_override("panel", PixelTheme.panel_style("copper"))
	root.add_child(eq_panel)

	var eq_v := VBoxContainer.new()
	eq_v.add_theme_constant_override("separation", 8)
	eq_v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	eq_panel.add_child(eq_v)

	var slot_grid := GridContainer.new()
	slot_grid.columns = 4
	slot_grid.add_theme_constant_override("h_separation", 6)
	slot_grid.add_theme_constant_override("v_separation", 6)
	eq_v.add_child(slot_grid)
	for slot_id in GameData.SLOT_ORDER:
		var btn := _create_slot_tile(slot_id)
		slot_grid.add_child(btn)
		_slot_buttons[slot_id] = btn

	var detail_panel := PanelContainer.new()
	detail_panel.add_theme_stylebox_override("panel", PixelTheme.panel_style("dark"))
	eq_v.add_child(detail_panel)

	var detail_row := HBoxContainer.new()
	detail_row.add_theme_constant_override("separation", 10)
	detail_panel.add_child(detail_row)

	var detail_shell := Control.new()
	detail_shell.custom_minimum_size = Vector2(84, 84)
	detail_row.add_child(detail_shell)

	_slot_detail_back = TextureRect.new()
	_slot_detail_back.texture = load("res://assets/ui/slot_detail_frame_souls.svg")
	_slot_detail_back.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_slot_detail_back.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	_slot_detail_back.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	detail_shell.add_child(_slot_detail_back)

	_slot_detail_frame = TextureRect.new()
	_slot_detail_frame.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_slot_detail_frame.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	_slot_detail_frame.position = Vector2(10, 10)
	_slot_detail_frame.custom_minimum_size = Vector2(64, 64)
	detail_shell.add_child(_slot_detail_frame)

	_slot_detail_icon = TextureRect.new()
	_slot_detail_icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_slot_detail_icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	_slot_detail_icon.position = Vector2(18, 18)
	_slot_detail_icon.custom_minimum_size = Vector2(48, 48)
	detail_shell.add_child(_slot_detail_icon)

	var text_v := VBoxContainer.new()
	text_v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	text_v.add_theme_constant_override("separation", 4)
	detail_row.add_child(text_v)

	_slot_title_lbl = PixelTheme.make_label("", PixelTheme.COL_GOLD, 15)
	_slot_title_lbl.add_theme_font_size_override("font_size", 15)
	text_v.add_child(_slot_title_lbl)

	_slot_detail_lbl = PixelTheme.make_label("", PixelTheme.COL_TEXT, 13)
	_slot_detail_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	text_v.add_child(_slot_detail_lbl)

	var action_row := HBoxContainer.new()
	action_row.add_theme_constant_override("separation", 8)
	eq_v.add_child(action_row)
	_upgrade_btn = PixelTheme.make_button("RENFORCER", "gold")
	_evolve_btn = PixelTheme.make_button("ÉVOLUER", "blood")
	action_row.add_child(_upgrade_btn)
	action_row.add_child(_evolve_btn)
	_upgrade_btn.pressed.connect(func(): _upgrade_selected())
	_evolve_btn.pressed.connect(func(): _evolve_selected())

	root.add_child(PixelTheme.make_section_title("RÉSERVE D'ARTEFACTS"))
	var inv_scroll := ScrollContainer.new()
	inv_scroll.custom_minimum_size = Vector2(0, 180)
	inv_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	root.add_child(inv_scroll)
	_inv_grid = VBoxContainer.new()
	_inv_grid.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_inv_grid.add_theme_constant_override("separation", 6)
	inv_scroll.add_child(_inv_grid)

func _create_slot_tile(slot_id: String) -> Button:
	var btn := Button.new()
	btn.custom_minimum_size = Vector2(52, 52)
	btn.clip_contents = true
	btn.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
	btn.expand_icon = true
	btn.focus_mode = Control.FOCUS_NONE
	btn.text = ""
	btn.tooltip_text = GameData.SLOT_LABELS.get(slot_id, slot_id)
	btn.add_theme_stylebox_override("normal", StyleBoxEmpty.new())
	btn.add_theme_stylebox_override("hover", StyleBoxEmpty.new())
	btn.add_theme_stylebox_override("pressed", StyleBoxEmpty.new())
	btn.add_theme_stylebox_override("focus", StyleBoxEmpty.new())
	btn.add_theme_stylebox_override("disabled", StyleBoxEmpty.new())
	btn.icon = load("res://assets/ui/slot_empty_souls.svg")
	btn.pressed.connect(func(): _on_slot_pressed(slot_id))
	return btn

func _refresh() -> void:
	var s := GameState.state
	var hero_stats: Dictionary = s.get("hero", {})
	var lv := int(hero_stats.get("level", 1))
	var power := int(hero_stats.get("power", 0))
	var atk := int(hero_stats.get("atk", 0))
	var hp := int(hero_stats.get("hp", 0))
	var def := int(hero_stats.get("def", 0))
	_stats_lbl.text = "Niveau %d  •  Puissance %d  •  ATQ %d  •  PV %d  •  DEF %d" % [lv, power, atk, hp, def]

	var equipped: Dictionary = s.get("equipped", {})
	for slot_id in GameData.SLOT_ORDER:
		var btn: Button = _slot_buttons.get(slot_id)
		var item: Dictionary = equipped.get(slot_id, {})
		var tex: Texture2D = null
		if item.is_empty():
			tex = load("res://assets/ui/slot_empty_souls.svg")
			btn.modulate = Color(0.9, 0.9, 0.95, 0.92)
		else:
			tex = GameData.get_item_icon(item)
			btn.modulate = Color.WHITE
		btn.icon = tex
		btn.scale = Vector2.ONE
		if slot_id == _selected_slot:
			btn.self_modulate = Color(1.15, 1.1, 0.95, 1.0)
			btn.scale = Vector2(1.06, 1.06)
		else:
			btn.self_modulate = Color(0.9, 0.9, 0.95, 1.0)

	var sel: Dictionary = equipped.get(_selected_slot, {})
	if sel.is_empty():
		_slot_detail_frame.texture = load("res://assets/ui/slot_empty_souls.svg")
		_slot_detail_icon.texture = null
		_slot_title_lbl.text = "%s — Emplacement vide" % GameData.SLOT_LABELS.get(_selected_slot, _selected_slot)
		_slot_detail_lbl.text = "Aucun artefact équipé. Choisis une pièce dans la réserve pour donner un look plus brutal à ton forgeron."
		_upgrade_btn.disabled = true
		_evolve_btn.disabled = true
	else:
		var rarity_key := String(sel.get("rarity", "common")).to_lower()
		var rarity_info: Dictionary = GameData.RARITY_INFO.get(rarity_key, GameData.RARITY_INFO["common"])
		_slot_detail_frame.texture = rarity_info.get("slot_tex")
		_slot_detail_icon.texture = GameData.get_item_icon(sel)
		var ilvl := int(sel.get("ilvl", 1))
		var evo := int(sel.get("evo", 0))
		var st: Dictionary = sel.get("stats", {})
		var line1 := "%s — %s" % [GameData.SLOT_LABELS.get(_selected_slot, _selected_slot), sel.get("name", "Artefact")]
		var line2 := "Rareté %s  •  Niv +%d" % [String(rarity_info.get("label", rarity_key)).capitalize(), ilvl]
		if evo > 0:
			line2 += "  •  ÉVO %d" % evo
		var line3 := "ATQ %d  •  PV %d  •  DEF %d" % [int(st.get("atk", 0)), int(st.get("hp", 0)), int(st.get("def", 0))]
		_slot_title_lbl.text = line1
		_slot_detail_lbl.text = "%s\n%s" % [line2, line3]
		_upgrade_btn.disabled = false
		_evolve_btn.disabled = false

	for c in _inv_grid.get_children():
		c.queue_free()
	for i in range(min(20, GameState.inventory.size())):
		var item: Dictionary = GameState.inventory[i]
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 8)
		row.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		_inv_grid.add_child(row)

		var shell := Control.new()
		shell.custom_minimum_size = Vector2(42, 42)
		row.add_child(shell)

		var slot_bg := TextureRect.new()
		var rr := String(item.get("rarity", "common")).to_lower()
		var rinfo: Dictionary = GameData.RARITY_INFO.get(rr, GameData.RARITY_INFO["common"])
		slot_bg.texture = rinfo.get("slot_tex")
		slot_bg.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		slot_bg.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		slot_bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		shell.add_child(slot_bg)

		var frame_fx := TextureRect.new()
		frame_fx.texture = load("res://assets/ui/slot_detail_frame_souls.svg")
		frame_fx.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		frame_fx.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		frame_fx.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		shell.add_child(frame_fx)

		var icon := TextureRect.new()
		icon.texture = GameData.get_item_icon(item)
		icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		icon.position = Vector2(6, 6)
		icon.custom_minimum_size = Vector2(30, 30)
		shell.add_child(icon)

		var info_v := VBoxContainer.new()
		info_v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		row.add_child(info_v)
		var rarity_label := String(rinfo.get("label", rr)).capitalize()
		var item_name := PixelTheme.make_label(String(item.get("name", "Arme")), rarity_label == "Legendary" or rarity_label == "Mythic" ? PixelTheme.COL_GOLD : PixelTheme.COL_TEXT, 13)
		info_v.add_child(item_name)
		var item_stats: Dictionary = item.get("stats", {})
		var meta := "Niv +%d  •  %s  •  ATQ %d / PV %d / DEF %d" % [int(item.get("ilvl", 1)), rarity_label, int(item_stats.get("atk", 0)), int(item_stats.get("hp", 0)), int(item_stats.get("def", 0))]
		if int(item.get("evo", 0)) > 0:
			meta += "  •  ÉVO %d" % int(item.get("evo", 0))
		var meta_lbl := PixelTheme.make_label(meta, PixelTheme.COL_MUTED, 12)
		meta_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		info_v.add_child(meta_lbl)

		var act := PixelTheme.make_button("ÉQUIPER", "copper")
		act.pressed.connect(func(): GameState.equip_from_inventory(i))
		row.add_child(act)

func _on_slot_pressed(slot_id: String) -> void:
	_selected_slot = slot_id
	_refresh()

func _upgrade_selected() -> void:
	GameState.upgrade_equipped(_selected_slot)

func _evolve_selected() -> void:
	GameState.evolve_equipped(_selected_slot)
