class_name TechPanel
extends Control

const SKILL_ATLAS := "res://assets/ui/skills/skill_icons_pixel_atlas.svg"

const TREE_LAYOUT := [
	{"id": "furnace_heat", "pos": Vector2(174, 158), "req": "", "icon": "res://assets/ui/skills/skill_furnace_heat.png", "col": Color("#E5C982")},
	{"id": "ash_harvest", "pos": Vector2(62, 108), "req": "furnace_heat", "icon": "res://assets/ui/skills/skill_ash_harvest.png", "col": Color("#E08E5C")},
	{"id": "offline_echo", "pos": Vector2(62, 46), "req": "ash_harvest", "icon": "res://assets/ui/skills/skill_offline_echo.png", "col": Color("#E5C982")},
	{"id": "obsidian_edge", "pos": Vector2(174, 104), "req": "furnace_heat", "icon": "res://assets/ui/skills/skill_obsidian_edge.png", "col": Color("#E0636F")},
	{"id": "blood_precision", "pos": Vector2(138, 46), "req": "obsidian_edge", "icon": "res://assets/ui/skills/skill_blood_precision.png", "col": Color("#FF707D")},
	{"id": "draconic_temper", "pos": Vector2(210, 46), "req": "obsidian_edge", "icon": "res://assets/ui/skills/skill_draconic_temper.png", "col": Color("#E08E5C")},
	{"id": "familiar_bond", "pos": Vector2(286, 108), "req": "furnace_heat", "icon": "res://assets/ui/skills/skill_familiar_bond.png", "col": Color("#B98FF0")},
	{"id": "ancient_runes", "pos": Vector2(286, 46), "req": "familiar_bond", "icon": "res://assets/ui/skills/skill_ancient_runes.png", "col": Color("#D4A8FF")},
]

var _selected_id: String = "furnace_heat"
var _canvas: Control
var _node_btns: Dictionary = {}
var _tree_positions: Dictionary = {}
var _insp_title: Label
var _insp_desc: Label
var _insp_btn: Button

func _ready() -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_build_ui()
	GameState.state_changed.connect(_refresh)
	_refresh()

func _build_ui() -> void:
	var root := VBoxContainer.new()
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.add_theme_constant_override("separation", 6)
	add_child(root)

	var tree_panel := PixelTheme.make_panel("res://assets/ui/panel_dark_steel.png", 6)
	tree_panel.custom_minimum_size = Vector2(352, 196)
	root.add_child(tree_panel)

	var tree_layer := Control.new()
	tree_layer.set_anchors_preset(Control.PRESET_FULL_RECT)
	tree_panel.add_child(tree_layer)

	var bg := TextureRect.new()
	bg.texture = load("res://assets/ui/mossy/skill_tree_mossy_bg.png")
	bg.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	bg.stretch_mode = TextureRect.STRETCH_SCALE
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	tree_layer.add_child(bg)

	_canvas = Control.new()
	_canvas.custom_minimum_size = Vector2(340, 184)
	_canvas.set_anchors_preset(Control.PRESET_FULL_RECT)
	_canvas.draw.connect(_draw_branches)
	_canvas.resized.connect(_layout_nodes)
	tree_layer.add_child(_canvas)

	var skill_atlas := load(SKILL_ATLAS) as Texture2D
	for index in range(TREE_LAYOUT.size()):
		var spec: Dictionary = TREE_LAYOUT[index]
		var tid: String = spec["id"]
		var btn := Button.new()
		btn.custom_minimum_size = Vector2(36, 36)
		btn.size = Vector2(42, 42)
		var skill_icon := AtlasTexture.new()
		skill_icon.atlas = skill_atlas
		skill_icon.region = Rect2(Vector2((index % 4) * 48, int(index / 4) * 48), Vector2(48, 48))
		btn.icon = skill_icon
		btn.expand_icon = true
		btn.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
		PixelTheme.style_button(btn, "dark")
		btn.pressed.connect(func():
			_selected_id = tid
			AudioManager.play_sfx("ui_click")
			_refresh()
		)
		_canvas.add_child(btn)
		_node_btns[tid] = btn

	_layout_nodes()
	call_deferred("_layout_nodes")

	var insp := PixelTheme.make_panel("res://assets/ui/panel_gold_ornate.png", 6)
	root.add_child(insp)
	var iv := VBoxContainer.new()
	iv.add_theme_constant_override("separation", 4)
	insp.add_child(iv)
	_insp_title = PixelTheme.make_label("", 11, GameData.PALETTE["gold"])
	iv.add_child(_insp_title)
	_insp_desc = PixelTheme.make_label("", 10, GameData.PALETTE["ash"])
	_insp_desc.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	iv.add_child(_insp_desc)
	_insp_btn = Button.new()
	_insp_btn.custom_minimum_size = Vector2(0, 32)
	PixelTheme.style_button(_insp_btn, "gold")
	_insp_btn.pressed.connect(func(): GameState.upgrade_tech(_selected_id))
	iv.add_child(_insp_btn)

func _layout_nodes() -> void:
	if _canvas == null or _canvas.size.x <= 0.0 or _canvas.size.y <= 0.0:
		return
	var scale_factor := minf(_canvas.size.x / 340.0, _canvas.size.y / 184.0)
	var offset := (_canvas.size - Vector2(340.0, 184.0) * scale_factor) * 0.5
	_tree_positions.clear()
	for spec in TREE_LAYOUT:
		var tid: String = spec["id"]
		if not _node_btns.has(tid):
			continue
		var base_pos: Vector2 = spec["pos"]
		var center: Vector2 = offset + base_pos * scale_factor
		var node_size := clampf(42.0 * scale_factor, 34.0, 42.0)
		var btn: Button = _node_btns[tid]
		btn.custom_minimum_size = Vector2(node_size, node_size)
		btn.size = Vector2(node_size, node_size)
		btn.position = center - Vector2(node_size, node_size) * 0.5
		_tree_positions[tid] = center
	_canvas.queue_redraw()

func _draw_branches() -> void:
	var tech: Dictionary = GameState.state.get("tech", {})
	var pos_map := _tree_positions
	for s in TREE_LAYOUT:
		var req: String = s["req"]
		if req == "" or not pos_map.has(req) or not pos_map.has(s["id"]):
			continue
		var p_rank := int(tech.get(req, 0))
		var c_rank := int(tech.get(s["id"], 0))
		var col: Color = s["col"] if c_rank > 0 else (GameData.PALETTE["copper"] if p_rank > 0 else GameData.PALETTE["steel"])
		_canvas.draw_line(pos_map[req], pos_map[s["id"]], col, 3.0 if c_rank > 0 else 2.0)

func _refresh() -> void:
	var tech: Dictionary = GameState.state.get("tech", {})
	for s in TREE_LAYOUT:
		var tid: String = s["id"]
		var btn: Button = _node_btns[tid]
		var rank := int(tech.get(tid, 0))
		var req: String = s["req"]
		var unlocked := req == "" or int(tech.get(req, 0)) > 0
		PixelTheme.style_button(btn, "gold" if tid == _selected_id else ("copper" if rank > 0 else "dark"))
		btn.modulate = Color.WHITE if unlocked else Color(0.45, 0.45, 0.5, 0.85)
	_canvas.queue_redraw()

	for node in GameData.TECH_TREE:
		if str(node["id"]) == _selected_id:
			var cur := int(tech.get(_selected_id, 0))
			var mx := int(node["max_level"])
			var g_cost := int(round(float(node["base_cost_gold"]) * pow(1.42, cur)))
			var e_cost := int(round(float(node["base_cost_embers"]) * pow(1.35, cur)))
			_insp_title.text = "[%s] %s (%d/%d)" % [node["branch"], node["name"], cur, mx]
			_insp_desc.text = str(node["desc"])
			_insp_btn.disabled = cur >= mx
			_insp_btn.text = "MAÎTRISÉ" if cur >= mx else "AMÉLIORER (%d Or • %d Braises)" % [g_cost, e_cost]
			break
