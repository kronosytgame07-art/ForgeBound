class_name CodexErasPanel
extends Control

var _list: VBoxContainer

func _ready() -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	var scroll := ScrollContainer.new()
	scroll.set_anchors_preset(Control.PRESET_FULL_RECT)
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	add_child(scroll)

	_list = VBoxContainer.new()
	_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_list.add_theme_constant_override("separation", 6)
	scroll.add_child(_list)

	GameState.state_changed.connect(_rebuild)
	_rebuild()

func _rebuild() -> void:
	for ch in _list.get_children():
		ch.queue_free()

	# Lore Prelude
	var lore_p := PixelTheme.make_panel("res://assets/ui/panel_gold_ornate.png", 6)
	_list.add_child(lore_p)
	var lv := VBoxContainer.new()
	lv.add_theme_constant_override("separation", 3)
	lore_p.add_child(lv)
	lv.add_child(PixelTheme.make_label("CHRONIQUE — L'ÈRE DES CENDRES", 11, GameData.PALETTE["gold"]))
	var lore_t := PixelTheme.make_label(
		"Avant les royaumes, les Dragons Anciens façonnaient le monde. Après la Première Extinction, leurs os devinrent minerais et leurs âmes des fragments de pouvoir. En tant qu'Héritier de la Forge, traversez les cinq Ères pour révéler la vérité.",
		9, GameData.PALETTE["ash"]
	)
	lore_t.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	lv.add_child(lore_t)

	# Codex Progress
	var codex_arr: Array = GameState.state.get("codex", [])
	var cod_p := PixelTheme.make_panel("res://assets/ui/panel_copper_frame.png", 6)
	_list.add_child(cod_p)
	var cv := VBoxContainer.new()
	cod_p.add_child(cv)
	cv.add_child(PixelTheme.make_label("CODEX DE COLLECTION : %d / 55 Reliques & Créatures" % codex_arr.size(), 10, GameData.PALETTE["ember"]))
	var cbar := PixelTheme.make_progress_bar(GameData.PALETTE["gold"], 8)
	cbar.max_value = 55
	cbar.value = codex_arr.size()
	cv.add_child(cbar)

	# All 5 Eras Roadmap
	_list.add_child(PixelTheme.make_label("CARTE DES CINQ ÈRES", 11, GameData.PALETTE["gold"]))
	for era in GameData.ERAS:
		var unlocked := bool(era["unlocked_in_slice"])
		var ep := PixelTheme.make_panel(
			"res://assets/ui/panel_copper_frame.png" if unlocked else "res://assets/ui/panel_dark_steel.png",
			6
		)
		_list.add_child(ep)
		var ev := VBoxContainer.new()
		ev.add_theme_constant_override("separation", 2)
		ep.add_child(ev)
		var badge := "[ACTIVE • Vertical Slice]" if unlocked else "[À Débloquer — Ère %d]" % int(era["id"])
		ev.add_child(PixelTheme.make_label("%s  %s" % [era["name"], badge], 10, era["accent"] if unlocked else GameData.PALETTE["steel"]))
		var desc := PixelTheme.make_label(str(era["lore"]), 9, GameData.PALETTE["ash"])
		desc.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		ev.add_child(desc)
		ev.add_child(PixelTheme.make_label("Boss : %s  •  Ressources : %s" % [era["boss"], era["resources"]], 8, GameData.PALETTE["gold"]))
