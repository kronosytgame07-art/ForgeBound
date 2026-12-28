extends PanelContainer
class_name HeroPanel

var _stats_lbl: Label
var _slot_buttons: Dictionary = {}
var _selected_slot: String = "main_weapon"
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
	var panel_style := StyleBoxFlat.new()
	panel_style.bg_color = Color("#141117")
	panel_style.border_color = Color("#4a3c31")
	panel_style.set_border_width_all(2)
	panel_style.set_corner_radius_all(4)
	add_theme_stylebox_override("panel", panel_style)
	_build_ui()
	GameState.state_changed.connect(_refresh)
	GameState.equipment_changed.connect(_refresh)
	_refresh()

func _build_ui() -> void:
	var root := VBoxContainer.new()
	root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	root.offset_left = 8
	root.offset_top = 8
	root.offset_right = -8
	root.offset_bottom = -8
	root.add_theme_constant_override("separation", 6)
	add_child(root)

	var title := PixelTheme.make_label("ÉQUIPEMENT DU FORGERON", 13, GameData.PALETTE["gold"])
	root.add_child(title)
	_stats_lbl = PixelTheme.make_label("", 10, GameData.PALETTE["ash"])
	_stats_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	root.add_child(_stats_lbl)

	var slots_panel := PixelTheme.make_panel("res://assets/ui/panel_dark_steel.png", 6)
	root.add_child(slots_panel)
	var slot_grid := GridContainer.new()
	slot_grid.columns = 5
	slot_grid.add_theme_constant_override("h_separation", 4)
	slot_grid.add_theme_constant_override("v_separation", 4)
	slots_panel.add_child(slot_grid)
	for slot_id in GameData.EQUIPMENT_SLOTS:
		var slot_button := Button.new()
		slot_button.custom_minimum_size = Vector2(58, 48)
		slot_button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		slot_button.text = _short_slot_name(str(slot_id))
		slot_button.tooltip_text = str(GameData.SLOT_LABELS.get(slot_id, slot_id))
		PixelTheme.style_button(slot_button, "dark")
		slot_button.pressed.connect(func(): _on_slot_pressed(str(slot_id)))
		slot_grid.add_child(slot_button)
		_slot_buttons[str(slot_id)] = slot_button

	var detail_panel := PixelTheme.make_panel("res://assets/ui/panel_copper_frame.png", 6)
	root.add_child(detail_panel)
	var detail_row := HBoxContainer.new()
	detail_row.add_theme_constant_override("separation", 8)
	detail_panel.add_child(detail_row)

	_slot_detail_icon = TextureRect.new()
	_slot_detail_icon.custom_minimum_size = Vector2(58, 58)
	_slot_detail_icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_slot_detail_icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	detail_row.add_child(_slot_detail_icon)

	var detail_text := VBoxContainer.new()
	detail_text.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	detail_row.add_child(detail_text)
	_slot_title_lbl = PixelTheme.make_label("", 12, GameData.PALETTE["gold"])
	detail_text.add_child(_slot_title_lbl)
	_slot_detail_lbl = PixelTheme.make_label("", 10, GameData.PALETTE["ash"])
	_slot_detail_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	detail_text.add_child(_slot_detail_lbl)

	var action_row := HBoxContainer.new()
	action_row.add_theme_constant_override("separation", 6)
	root.add_child(action_row)
	_upgrade_btn = Button.new()
	_upgrade_btn.text = "RENFORCER"
	PixelTheme.style_button(_upgrade_btn, "gold")
	_upgrade_btn.pressed.connect(_upgrade_selected)
	action_row.add_child(_upgrade_btn)
	_evolve_btn = Button.new()
	_evolve_btn.text = "ÉVOLUER"
	PixelTheme.style_button(_evolve_btn, "blood")
	_evolve_btn.pressed.connect(_evolve_selected)
	action_row.add_child(_evolve_btn)

	root.add_child(PixelTheme.make_label("RÉSERVE D'ARTEFACTS", 12, GameData.PALETTE["gold"]))
	var inv_scroll := ScrollContainer.new()
	inv_scroll.custom_minimum_size = Vector2(0, 130)
	inv_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	root.add_child(inv_scroll)
	_inv_grid = VBoxContainer.new()
	_inv_grid.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_inv_grid.add_theme_constant_override("separation", 4)
	inv_scroll.add_child(_inv_grid)

func _short_slot_name(slot_id: String) -> String:
	var names := {
		"helmet": "CASQ.", "pauldrons": "ÉPAUL.", "chestplate": "PLAST.",
		"gloves": "GANTS", "belt": "CEINT.", "greaves": "JAMB.",
		"boots": "BOTTES", "main_weapon": "ARME", "offhand": "SECON.", "accessory": "ACC."
	}
	return str(names.get(slot_id, slot_id.to_upper()))

func _item_icon(item: Dictionary) -> Texture2D:
	var sprite_id := str(item.get("spriteId", ""))
	if sprite_id.is_empty():
		return null
	var path := GameData.get_item_icon_path_for_item(item)
	if ResourceLoader.exists(path):
		return load(path) as Texture2D
	return null

func _refresh() -> void:
	var stats: Dictionary = GameState.get_derived_stats()
	_stats_lbl.text = "Niv. %d  •  PUIS %d\nATQ %d  •  PV %d  •  DEF %d" % [
		int(GameState.state.get("level", 1)), int(stats.get("power", 0)),
		int(stats.get("atk", 0)), int(stats.get("hp", 0)), int(stats.get("def", 0))
	]
	var equipped: Dictionary = GameState.state.get("equipped", {})
	for slot_id in GameData.EQUIPMENT_SLOTS:
		var item = equipped.get(slot_id, null)
		var button: Button = _slot_buttons.get(str(slot_id))
		if button == null:
			continue
		button.text = _short_slot_name(str(slot_id)) + (" •" if typeof(item) == TYPE_DICTIONARY else "")
		button.modulate = Color.WHITE if str(slot_id) == _selected_slot else Color(0.78, 0.78, 0.82, 1.0)

	var selected = equipped.get(_selected_slot, null)
	if typeof(selected) != TYPE_DICTIONARY:
		_slot_detail_icon.texture = null
		_slot_title_lbl.text = "%s — Vide" % str(GameData.SLOT_LABELS.get(_selected_slot, _selected_slot))
		_slot_detail_lbl.text = "Aucun équipement sur cet emplacement."
		_upgrade_btn.disabled = true
		_evolve_btn.disabled = true
	else:
		var rarity := str(selected.get("rarity", "common"))
		var rarity_info: Dictionary = GameData.RARITY_INFO.get(rarity, GameData.RARITY_INFO["common"])
		var item_stats: Dictionary = selected.get("stats", {})
		_slot_detail_icon.texture = _item_icon(selected)
		_slot_title_lbl.text = str(selected.get("name", "Artefact"))
		_slot_detail_lbl.text = "%s • Niv. %d • Évo. %d\nATQ %d / PV %d / DEF %d" % [
			str(rarity_info.get("label", rarity)), int(selected.get("level", 1)),
			int(selected.get("evolution", 0)), int(item_stats.get("atk", 0)),
			int(item_stats.get("hp", 0)), int(item_stats.get("def", 0))
		]
		_upgrade_btn.disabled = false
		_evolve_btn.disabled = false

	for child in _inv_grid.get_children():
		child.queue_free()
	var inventory: Array = GameState.state.get("inventory", [])
	for item_variant in inventory:
		if typeof(item_variant) != TYPE_DICTIONARY:
			continue
		var item: Dictionary = item_variant
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 6)
		_inv_grid.add_child(row)
		var icon := TextureRect.new()
		icon.custom_minimum_size = Vector2(36, 36)
		icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		icon.texture = _item_icon(item)
		row.add_child(icon)
		var name_label := PixelTheme.make_label(str(item.get("name", "Artefact")), 10, GameData.PALETTE["ash"])
		name_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		name_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		row.add_child(name_label)
		var equip_button := Button.new()
		equip_button.text = "ÉQUIPER"
		PixelTheme.style_button(equip_button, "copper")
		var item_id := str(item.get("id", ""))
		equip_button.pressed.connect(func(): GameState.equip_item(item_id))
		row.add_child(equip_button)

func _on_slot_pressed(slot_id: String) -> void:
	_selected_slot = slot_id
	_refresh()

func _upgrade_selected() -> void:
	GameState.upgrade_equipped_slot(_selected_slot)

func _evolve_selected() -> void:
	GameState.evolve_equipped_slot(_selected_slot)
