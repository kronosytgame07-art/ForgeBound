class_name FamiliarsPanel
extends Control

var _egg_sprites: Array[Sprite2D] = []
var _ped_active: Array[bool] = [true, false, false]
var _ped_progress: Array[float] = [1.0, 0.0, 0.0]
var _selected_species: String = "ember_dragon"
var _roster_row: GridContainer
var _insp_title: Label
var _preview: TextureRect
var _insp_desc: Label
var _equip_btn: Button
var _feed_btn: Button
var _hatch_btn: Button
var _t: float = 0.0

func _ready() -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_build_ui()
	GameState.familiar_changed.connect(_refresh)
	GameState.state_changed.connect(_refresh)
	_refresh()

func _build_ui() -> void:
	var root := VBoxContainer.new()
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.add_theme_constant_override("separation", 5)
	add_child(root)

	# Animated Salle d'Éclosion Chamber
	var room_p := PixelTheme.make_panel("res://assets/ui/panel_copper_frame.png", 4)
	room_p.custom_minimum_size = Vector2(352, 136)
	root.add_child(room_p)

	var clip := Control.new()
	clip.clip_contents = true
	clip.custom_minimum_size = Vector2(344, 128)
	room_p.add_child(clip)

	var bg := TextureRect.new()
	bg.texture = load("res://assets/sprites/environments/hatchery_room_bg.png")
	bg.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	bg.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	clip.add_child(bg)

	var eggs_layer := Node2D.new()
	clip.add_child(eggs_layer)
	var xs := [70.0, 172.0, 274.0]
	for i in range(3):
		var sp := Sprite2D.new()
		sp.texture = load("res://assets/sprites/familiars/egg_%d.png" % ((i % 4) + 1))
		sp.position = Vector2(xs[i], 76.0)
		sp.scale = Vector2(0.82, 0.82)
		sp.visible = _ped_active[i]
		eggs_layer.add_child(sp)
		_egg_sprites.append(sp)

	# Incubate & Hatch buttons
	var act_h := HBoxContainer.new()
	act_h.add_theme_constant_override("separation", 6)
	root.add_child(act_h)

	var inc_b := Button.new()
	inc_b.text = "INCUBER UN ŒUF (6 Éclats)"
	inc_b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	PixelTheme.style_button(inc_b, "gold")
	inc_b.pressed.connect(_on_incubate)
	act_h.add_child(inc_b)

	_hatch_btn = Button.new()
	_hatch_btn.text = "ÉCLORE !"
	_hatch_btn.custom_minimum_size = Vector2(96, 32)
	PixelTheme.style_button(_hatch_btn, "copper")
	_hatch_btn.pressed.connect(_on_hatch)
	act_h.add_child(_hatch_btn)

	# Clean 5-slot familiar selector strip
	_roster_row = GridContainer.new()
	_roster_row.columns = 3
	_roster_row.add_theme_constant_override("h_separation", 6)
	_roster_row.add_theme_constant_override("v_separation", 6)
	root.add_child(_roster_row)

	# Selected Familiar Inspector
	var insp := PixelTheme.make_panel("res://assets/ui/panel_gold_ornate.png", 6)
	root.add_child(insp)
	var iv := VBoxContainer.new()
	iv.add_theme_constant_override("separation", 4)
	insp.add_child(iv)
	var showcase := HBoxContainer.new()
	showcase.add_theme_constant_override("separation", 8)
	iv.add_child(showcase)
	_preview = TextureRect.new()
	_preview.custom_minimum_size = Vector2(112, 112)
	_preview.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_preview.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	_preview.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	showcase.add_child(_preview)
	var details := VBoxContainer.new()
	details.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	details.add_theme_constant_override("separation", 3)
	showcase.add_child(details)
	_insp_title = PixelTheme.make_label("", 11, GameData.PALETTE["gold"])
	details.add_child(_insp_title)
	_insp_desc = PixelTheme.make_label("", 9, GameData.PALETTE["ash"])
	_insp_desc.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	details.add_child(_insp_desc)

	var btns := HBoxContainer.new()
	btns.add_theme_constant_override("separation", 6)
	iv.add_child(btns)
	_equip_btn = Button.new()
	_equip_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	PixelTheme.style_button(_equip_btn, "gold")
	_equip_btn.pressed.connect(func(): GameState.unlock_or_equip_familiar(_selected_species))
	btns.add_child(_equip_btn)

	_feed_btn = Button.new()
	_feed_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	PixelTheme.style_button(_feed_btn, "copper")
	_feed_btn.pressed.connect(func(): GameState.feed_or_evolve_familiar(_selected_species))
	btns.add_child(_feed_btn)

func _process(delta: float) -> void:
	_t += delta
	var any_ready := false
	for i in range(3):
		if _ped_active[i]:
			_ped_progress[i] = minf(1.0, _ped_progress[i] + delta * 0.22)
			var ready := _ped_progress[i] >= 1.0
			if ready:
				any_ready = true
			_egg_sprites[i].visible = true
			_egg_sprites[i].rotation = sin(_t * (20.0 if ready else 4.0)) * (0.14 if ready else 0.04)
		else:
			_egg_sprites[i].visible = false
	_hatch_btn.disabled = not any_ready

func _on_incubate() -> void:
	for i in range(3):
		if not _ped_active[i]:
			if int(GameState.state.get("dragonShards", 0)) < 6:
				GameState.toast_message.emit("Requiert 6 Éclats Draconiques.", GameData.PALETTE["blood"])
				return
			GameState.state["dragonShards"] = int(GameState.state["dragonShards"]) - 6
			_ped_active[i] = true
			_ped_progress[i] = 0.05
			_egg_sprites[i].texture = load("res://assets/sprites/familiars/egg_%d.png" % ((randi() % 4) + 1))
			AudioManager.play_sfx("anvil_hit")
			GameState.mark_dirty()
			return
	GameState.toast_message.emit("Tous les piédestaux sont occupés.", GameData.PALETTE["copper"])

func _on_hatch() -> void:
	for i in range(3):
		if _ped_active[i] and _ped_progress[i] >= 1.0:
			_ped_active[i] = false
			_ped_progress[i] = 0.0
			AudioManager.play_sfx("forge_legendary")
			var fams: Array = GameState.state.get("familiars", [])
			if fams.is_empty():
				GameState.toast_message.emit("Aucun familier disponible.", GameData.PALETTE["blood"])
				GameState.familiar_changed.emit()
				return
			for f in fams:
				if not bool(f.get("unlocked", false)):
					f["unlocked"] = true
					_selected_species = str(f["species"])
					GameState.toast_message.emit("ÉCLOSION ! %s rejoint le sanctuaire !" % f["name"], GameData.PALETTE["gold"])
					GameState.familiar_changed.emit()
					GameState.mark_dirty()
					return
			var pick: Dictionary = fams[randi() % fams.size()]
			pick["level"] = int(pick.get("level", 1)) + 2
			GameState.toast_message.emit("ÉCLOSION ! %s gagne +2 Niveaux !" % pick["name"], GameData.PALETTE["ember"])
			GameState.familiar_changed.emit()
			GameState.mark_dirty()
			return

func _refresh() -> void:
	for ch in _roster_row.get_children():
		ch.queue_free()
	var selected_fam: Dictionary = {}
	for f in GameState.state.get("familiars", []):
		var sp: String = str(f.get("species", ""))
		if sp == _selected_species:
			selected_fam = f
		var card := VBoxContainer.new()
		card.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		card.add_theme_constant_override("separation", 2)
		var portrait := TextureRect.new()
		portrait.custom_minimum_size = Vector2(0, 58)
		portrait.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		portrait.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		portrait.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		var fam_tex_path: String = GameData.get_familiar_sheet_path(sp, int(f.get("evolution", 1)))
		if ResourceLoader.exists(fam_tex_path):
			var fam_tex := load(fam_tex_path) as Texture2D
			if fam_tex != null and fam_tex.get_width() >= 8 and fam_tex.get_height() >= 2:
				var fam_frame := AtlasTexture.new()
				fam_frame.atlas = fam_tex
				fam_frame.region = Rect2(0, 0, float(fam_tex.get_width()) / 8.0, float(fam_tex.get_height()) / 2.0)
				portrait.texture = fam_frame
		card.add_child(portrait)
		var btn := Button.new()
		btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		btn.custom_minimum_size = Vector2(0, 28)
		btn.text = str(f.get("name", sp)) if bool(f.get("unlocked", false)) else "Verrouillé"
		PixelTheme.style_button(btn, "gold" if sp == _selected_species else ("copper" if bool(f.get("equipped", false)) else "dark"))
		btn.pressed.connect(func():
			_selected_species = sp
			AudioManager.play_sfx("ui_click")
			_refresh()
		)
		card.add_child(btn)
		_roster_row.add_child(card)

	if not selected_fam.is_empty():
		var unlocked := bool(selected_fam.get("unlocked", false))
		var evo := int(selected_fam.get("evolution", 1))
		var lvl := int(selected_fam.get("level", 1))
		var meta: Dictionary = GameData.FAMILIAR_META.get(_selected_species, {})
		_insp_title.text = "%s  •  Évolution %d  •  Niv.%d" % [selected_fam["name"], evo, lvl] if unlocked else "%s  •  Non éclos" % selected_fam["name"]
		_insp_desc.text = str(meta.get("desc", ""))
		var preview_path := GameData.get_familiar_sheet_path(_selected_species, evo)
		if ResourceLoader.exists(preview_path):
			var preview_source := load(preview_path) as Texture2D
			var preview_atlas := AtlasTexture.new()
			preview_atlas.atlas = preview_source
			preview_atlas.region = Rect2(0, 0, float(preview_source.get_width()) / 8.0, float(preview_source.get_height()) / 2.0)
			_preview.texture = preview_atlas
		else:
			_preview.texture = null
		_equip_btn.disabled = (not unlocked) or bool(selected_fam.get("equipped", false))
		_equip_btn.text = "Déjà Équipé" if bool(selected_fam.get("equipped", false)) else ("Équiper" if unlocked else "À faire éclore")
		_feed_btn.visible = unlocked
		var can_evo := lvl >= evo * 5 and evo < 3
		_feed_btn.text = ("ÉVOLUER (%d Écl)" % (evo * 8)) if can_evo else ("Nourrir (%d Br)" % (10 + lvl * 6))
