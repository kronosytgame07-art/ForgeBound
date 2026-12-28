class_name TechPanel
extends Control

# Compact, readable portrait-first skill tree. Every node uses its own named
# pixel-art icon; the inspector translates every stat into plain language.
const TREE_LAYOUT := [
	{"id": "furnace_heat", "pos": Vector2(174, 158), "req": "", "icon": "res://assets/ui/skills/skill_furnace_heat.png", "col": Color("#E5C982"), "short": "Forge"},
	{"id": "ash_harvest", "pos": Vector2(62, 108), "req": "furnace_heat", "icon": "res://assets/ui/skills/skill_ash_harvest.png", "col": Color("#E08E5C"), "short": "Butin"},
	{"id": "offline_echo", "pos": Vector2(62, 46), "req": "ash_harvest", "icon": "res://assets/ui/skills/skill_offline_echo.png", "col": Color("#E5C982"), "short": "Absent"},
	{"id": "obsidian_edge", "pos": Vector2(174, 104), "req": "furnace_heat", "icon": "res://assets/ui/skills/skill_obsidian_edge.png", "col": Color("#E0636F"), "short": "Attaque"},
	{"id": "blood_precision", "pos": Vector2(138, 46), "req": "obsidian_edge", "icon": "res://assets/ui/skills/skill_blood_precision.png", "col": Color("#FF707D"), "short": "Critique"},
	{"id": "draconic_temper", "pos": Vector2(210, 46), "req": "obsidian_edge", "icon": "res://assets/ui/skills/skill_draconic_temper.png", "col": Color("#E08E5C"), "short": "Défense"},
	{"id": "familiar_bond", "pos": Vector2(286, 108), "req": "furnace_heat", "icon": "res://assets/ui/skills/skill_familiar_bond.png", "col": Color("#B98FF0"), "short": "Familier"},
	{"id": "ancient_runes", "pos": Vector2(286, 46), "req": "familiar_bond", "icon": "res://assets/ui/skills/skill_ancient_runes.png", "col": Color("#D4A8FF"), "short": "Runes"},
]

var _selected_id: String = "furnace_heat"
var _canvas: Control
var _node_btns: Dictionary = {}
var _rank_labels: Dictionary = {}
var _tree_positions: Dictionary = {}
var _insp_title: Label
var _insp_desc: Label
var _insp_next: Label
var _insp_btn: Button
var _insp_icon: TextureRect
var _tree_hint: Label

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

	_tree_hint = PixelTheme.make_label("CHOISIS UNE ICÔNE POUR VOIR SON BONUS", 9, GameData.PALETTE["gold"])
	_tree_hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	root.add_child(_tree_hint)

	var tree_panel := PixelTheme.make_panel("res://assets/ui/panel_dark_steel.png", 6)
	tree_panel.custom_minimum_size = Vector2(0, 196)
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
	_canvas.set_anchors_preset(Control.PRESET_FULL_RECT)
	_canvas.draw.connect(_draw_branches)
	_canvas.resized.connect(_layout_nodes)
	tree_layer.add_child(_canvas)

	for spec in TREE_LAYOUT:
		var tid: String = spec["id"]
		var btn := Button.new()
		btn.custom_minimum_size = Vector2(40, 40)
		btn.size = Vector2(40, 40)
		var icon_path: String = spec["icon"]
		if ResourceLoader.exists(icon_path):
			btn.icon = load(icon_path) as Texture2D
		btn.expand_icon = true
		btn.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
		btn.add_theme_constant_override("icon_max_width", 27)
		btn.tooltip_text = _short_name(tid) + " — appuie pour voir le bonus"
		PixelTheme.style_button(btn, "dark")
		btn.pressed.connect(func():
			_selected_id = tid
			AudioManager.play_sfx("ui_click")
			_refresh()
		)
		_canvas.add_child(btn)
		_node_btns[tid] = btn

		var rank := PixelTheme.make_label("0", 8, GameData.PALETTE["gold"])
		rank.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		rank.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		rank.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_canvas.add_child(rank)
		_rank_labels[tid] = rank

	_layout_nodes()
	call_deferred("_layout_nodes")

	var insp := PixelTheme.make_panel("res://assets/ui/panel_gold_ornate.png", 6)
	root.add_child(insp)
	var iv := VBoxContainer.new()
	iv.add_theme_constant_override("separation", 4)
	insp.add_child(iv)

	var head := HBoxContainer.new()
	head.add_theme_constant_override("separation", 8)
	iv.add_child(head)
	_insp_icon = TextureRect.new()
	_insp_icon.custom_minimum_size = Vector2(38, 38)
	_insp_icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_insp_icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	_insp_icon.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	head.add_child(_insp_icon)
	_insp_title = PixelTheme.make_label("", 11, GameData.PALETTE["gold"])
	_insp_title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_insp_title.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_insp_title.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	head.add_child(_insp_title)

	var current_label := PixelTheme.make_label("EFFET ACTUEL", 8, GameData.PALETTE["copper"])
	iv.add_child(current_label)
	_insp_desc = PixelTheme.make_label("", 10, GameData.PALETTE["ash"])
	_insp_desc.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	iv.add_child(_insp_desc)

	var next_label := PixelTheme.make_label("PROCHAIN NIVEAU", 8, GameData.PALETTE["copper"])
	iv.add_child(next_label)
	_insp_next = PixelTheme.make_label("", 10, GameData.PALETTE["gold"])
	_insp_next.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	iv.add_child(_insp_next)

	_insp_btn = Button.new()
	_insp_btn.custom_minimum_size = Vector2(0, 34)
	PixelTheme.style_button(_insp_btn, "gold")
	_insp_btn.pressed.connect(func(): GameState.upgrade_tech(_selected_id))
	iv.add_child(_insp_btn)

func _short_name(tech_id: String) -> String:
	for node in GameData.TECH_TREE:
		if str(node["id"]) == tech_id:
			return str(node["name"])
	return tech_id

func _layout_nodes() -> void:
	if _canvas == null or _canvas.size.x <= 0.0 or _canvas.size.y <= 0.0:
		return
	var scale_factor := minf(_canvas.size.x / 340.0, _canvas.size.y / 184.0)
	var offset := (_canvas.size - Vector2(340.0, 184.0) * scale_factor) * 0.5
	_tree_positions.clear()
	for spec in TREE_LAYOUT:
		var tid: String = spec["id"]
		var base_pos: Vector2 = spec["pos"]
		var center: Vector2 = offset + base_pos * scale_factor
		var node_size := clampf(40.0 * scale_factor, 32.0, 40.0)
		var btn: Button = _node_btns[tid]
		btn.custom_minimum_size = Vector2(node_size, node_size)
		btn.size = Vector2(node_size, node_size)
		btn.position = center - Vector2(node_size, node_size) * 0.5
		var rank: Label = _rank_labels[tid]
		rank.text = str(int(GameState.state.get("tech", {}).get(tid, 0)))
		rank.position = center + Vector2(node_size * 0.20, node_size * 0.18)
		rank.size = Vector2(15, 13)
		_tree_positions[tid] = center
	_canvas.queue_redraw()

func _draw_branches() -> void:
	var tech: Dictionary = GameState.state.get("tech", {})
	for spec in TREE_LAYOUT:
		var req: String = spec["req"]
		var tid: String = spec["id"]
		if req == "" or not _tree_positions.has(req) or not _tree_positions.has(tid):
			continue
		var parent_unlocked := int(tech.get(req, 0)) > 0
		var child_rank := int(tech.get(tid, 0))
		var color: Color = spec["col"] if child_rank > 0 else (GameData.PALETTE["copper"] if parent_unlocked else GameData.PALETTE["steel"])
		_canvas.draw_line(_tree_positions[req], _tree_positions[tid], color, 3.0 if child_rank > 0 else 2.0)

func _effect_text(tech_id: String, rank: int) -> String:
	match tech_id:
		"furnace_heat":
			return "Chance d'obtenir un équipement Épique ou Légendaire : +%.1f%%" % (rank * 1.5)
		"ash_harvest":
			return "Or et braises gagnés en combat : +%d%%" % (rank * 14)
		"offline_echo":
			return "Récompenses gagnées hors connexion : +%d%% (maximum 12 h)" % (rank * 15)
		"obsidian_edge":
			return "Dégâts de toutes tes armes : +%d%%" % (rank * 8)
		"blood_precision":
			return "Chance de coup critique : +%.1f%%" % (rank * 2.5)
		"draconic_temper":
			return "Points de vie maximum : +%d%%\nDéfense : +%d%%" % [rank * 10, rank * 7]
		"familiar_bond":
			return "Puissance des familiers équipés : +%d%%" % (rank * 12)
		"ancient_runes":
			return "Attaque globale : +%d%%\nPoints de vie maximum : +%d%%" % [rank * 6, rank * 6]
	return "Bonus non renseigné."

func _requirement_text(req: String) -> String:
	if req == "":
		return ""
	return "Débloque d'abord « %s » (niveau 1)." % _short_name(req)

func _refresh() -> void:
	var tech: Dictionary = GameState.state.get("tech", {})
	for spec in TREE_LAYOUT:
		var tid: String = spec["id"]
		var rank := int(tech.get(tid, 0))
		var req: String = spec["req"]
		var unlocked := req == "" or int(tech.get(req, 0)) > 0
		var btn: Button = _node_btns[tid]
		PixelTheme.style_button(btn, "gold" if tid == _selected_id else ("copper" if rank > 0 else "dark"))
		btn.modulate = Color.WHITE if unlocked else Color(0.42, 0.42, 0.46, 0.9)
		var rank_label: Label = _rank_labels[tid]
		rank_label.text = str(rank)
		rank_label.add_theme_color_override("font_color", GameData.PALETTE["gold"] if rank > 0 else GameData.PALETTE["ash"])
	_canvas.queue_redraw()

	for node in GameData.TECH_TREE:
		if str(node["id"]) != _selected_id:
			continue
		var cur := int(tech.get(_selected_id, 0))
		var maximum := int(node["max_level"])
		var req := ""
		for spec in TREE_LAYOUT:
			if str(spec["id"]) == _selected_id:
				req = str(spec["req"])
				break
		var unlocked := req == "" or int(tech.get(req, 0)) > 0
		var gold_cost := int(round(float(node["base_cost_gold"]) * pow(1.42, cur)))
		var ember_cost := int(round(float(node["base_cost_embers"]) * pow(1.35, cur)))
		var icon_path := ""
		for spec in TREE_LAYOUT:
			if str(spec["id"]) == _selected_id:
				icon_path = str(spec["icon"])
				break
		_insp_icon.texture = load(icon_path) as Texture2D if ResourceLoader.exists(icon_path) else null
		_insp_title.text = "%s  ·  NIVEAU %d/%d" % [node["name"], cur, maximum]
		_insp_desc.text = _effect_text(_selected_id, cur) if cur > 0 else "Pas encore débloqué. Améliore cette compétence pour obtenir son bonus."
		if cur >= maximum:
			_insp_next.text = "Niveau maximum atteint : aucun autre bonus."
		else:
			_insp_next.text = _effect_text(_selected_id, cur + 1)
		if not unlocked:
			_insp_desc.text = _requirement_text(req) + "\n" + _insp_desc.text
		_insp_btn.disabled = cur >= maximum or not unlocked
		if cur >= maximum:
			_insp_btn.text = "NIVEAU MAXIMUM ATTEINT"
		elif not unlocked:
			_insp_btn.text = "COMPÉTENCE VERROUILLÉE"
		else:
			_insp_btn.text = "AMÉLIORER  ·  %d OR  +  %d BRAISES" % [gold_cost, ember_cost]
		break
