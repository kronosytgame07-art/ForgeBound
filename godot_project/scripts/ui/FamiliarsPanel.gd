class_name FamiliarsPanel
extends Control

var _egg_sprites: Array[Sprite2D] = []
var _ped_active: Array[bool] = [true, false, false]
var _ped_progress: Array[float] = [1.0, 0.0, 0.0]
var _selected_species: String = "ember_dragon"
var _roster_row: HBoxContainer
var _roster_scroll: ScrollContainer
var _insp_title: Label
var _preview: TextureRect
var _insp_desc: Label
var _equip_btn: Button
var _feed_btn: Button
var _hatch_btn: Button
var _roster_hint: Label
var _t: float = 0.0

func _ready() -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_build_ui()
	if not GameState.familiar_changed.is_connected(_refresh):
		GameState.familiar_changed.connect(_refresh)
	if not GameState.state_changed.is_connected(_refresh):
		GameState.state_changed.connect(_refresh)
	_refresh()

func _build_ui() -> void:
	var root := VBoxContainer.new()
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.add_theme_constant_override("separation", 5)
	add_child(root)

	var room_p := PixelTheme.make_panel("res://assets/ui/panel_copper_frame.png", 4)
	room_p.custom_minimum_size = Vector2(0, 88)
	root.add_child(room_p)

	var clip := Control.new()
	clip.clip_contents = true
	clip.custom_minimum_size = Vector2(0, 80)
	room_p.add_child(clip)

	var bg := TextureRect.new()
	bg.texture = load("res://assets/sprites/environments/hatchery_room_bg.png")
	bg.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	bg.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	clip.add_child(bg)

	var eggs_layer := Node2D.new()
	clip.add_child(eggs_layer)
	var xs := [70.0, 172.0, 274.0]
	for i in range(3):
		var sp := Sprite2D.new()
		sp.texture = load("res://assets/sprites/familiars/egg_%d.png" % ((i % 4) + 1))
		sp.position = Vector2(xs[i], 60.0)
		sp.scale = Vector2(0.72, 0.72)
		sp.visible = _ped_active[i]
		eggs_layer.add_child(sp)
		_egg_sprites.append(sp)

	var act_h := HBoxContainer.new()
	act_h.add_theme_constant_override("separation", 6)
	root.add_child(act_h)

	var inc_b := Button.new()
	inc_b.text = "INCUBER · 6 ÉCLATS"
	inc_b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	PixelTheme.style_button(inc_b, "gold")
	inc_b.pressed.connect(_on_incubate)
	act_h.add_child(inc_b)

	_hatch_btn = Button.new()
	_hatch_btn.text = "ÉCLORE"
	_hatch_btn.custom_minimum_size = Vector2(90, 32)
	PixelTheme.style_button(_hatch_btn, "copper")
	_hatch_btn.pressed.connect(_on_hatch)
	act_h.add_child(_hatch_btn)

	var roster_head := HBoxContainer.new()
	root.add_child(roster_head)
	roster_head.add_child(PixelTheme.make_label("SANCTUAIRE DES FAMILIERS", 10, GameData.PALETTE["gold"]))
	var head_spacer := Control.new()
	head_spacer.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	roster_head.add_child(head_spacer)
	_roster_hint = PixelTheme.make_label("GLISSER  ‹  ›", 8, GameData.PALETTE["steel"])
	roster_head.add_child(_roster_hint)

	_roster_scroll = ScrollContainer.new()
	_roster_scroll.custom_minimum_size = Vector2(0, 94)
	_roster_scroll.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_roster_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_AUTO
	_roster_scroll.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_roster_scroll.follow_focus = true
	root.add_child(_roster_scroll)

	_roster_row = HBoxContainer.new()
	_roster_row.add_theme_constant_override("separation", 7)
	_roster_row.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_roster_scroll.add_child(_roster_row)

	var insp := PixelTheme.make_panel("res://assets/ui/panel_gold_ornate.png", 6)
	insp.size_flags_vertical = Control.SIZE_EXPAND_FILL
	root.add_child(insp)

	var iv := VBoxContainer.new()
	iv.add_theme_constant_override("separation", 4)
	insp.add_child(iv)

	var showcase := HBoxContainer.new()
	showcase.add_theme_constant_override("separation", 8)
	iv.add_child(showcase)

	_preview = TextureRect.new()
	_preview.custom_minimum_size = Vector2(76, 76)
	_preview.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_preview.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_preview.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	_preview.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	showcase.add_child(_preview)

	var details := VBoxContainer.new()
	details.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	details.add_theme_constant_override("separation", 3)
	showcase.add_child(details)
	_insp_title = PixelTheme.make_label("", 10, GameData.PALETTE["gold"])
	_insp_title.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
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
	_equip_btn.pressed.connect(_on_equip_pressed)
	btns.add_child(_equip_btn)

	_feed_btn = Button.new()
	_feed_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	PixelTheme.style_button(_feed_btn, "copper")
	_feed_btn.pressed.connect(_on_feed_pressed)
	btns.add_child(_feed_btn)

func _familiar_frame(species: String, evolution: int) -> Texture2D:
	var path := GameData.get_familiar_sheet_path(species, evolution)
	if not ResourceLoader.exists(path):
		return null
	var source := load(path) as Texture2D
	if source == null:
		return null
	if source.get_width() >= 8 and source.get_height() >= 2 and source.get_width() % 8 == 0 and source.get_height() % 2 == 0:
		var frame := AtlasTexture.new()
		frame.atlas = source
		frame.region = Rect2(0, 0, float(source.get_width()) / 8.0, float(source.get_height()) / 2.0)
		return frame
	return source

func _process(delta: float) -> void:
	_t += delta
	var any_ready := false
	for i in range(3):
		if _ped_active[i]:
			_ped_progress[i] = minf(1.0, _ped_progress[i] + delta * 0.22)
			var ready := _ped_progress[i] >= 1.0
			any_ready = any_ready or ready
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
			for f in fams:
				if not bool(f.get("unlocked", false)):
					f["unlocked"] = true
					_selected_species = str(f.get("species", "ember_dragon"))
					GameState.toast_message.emit("ÉCLOSION ! %s rejoint le sanctuaire !" % str(f.get("name", _selected_species)), GameData.PALETTE["gold"])
					GameState.familiar_changed.emit()
					GameState.mark_dirty()
					return
			if not fams.is_empty():
				var pick: Dictionary = fams[randi() % fams.size()]
				pick["level"] = int(pick.get("level", 1)) + 2
				GameState.toast_message.emit("ÉCLOSION ! %s gagne +2 niveaux !" % str(pick.get("name", "")), GameData.PALETTE["ember"])
			GameState.familiar_changed.emit()
			GameState.mark_dirty()
			return

func _select_species(species: String) -> void:
	_selected_species = species
	AudioManager.play_sfx("ui_click")
	_refresh()

func _on_equip_pressed() -> void:
	GameState.unlock_or_equip_familiar(_selected_species)
	_refresh()

func _on_feed_pressed() -> void:
	GameState.feed_or_evolve_familiar(_selected_species)
	_refresh()

func _refresh() -> void:
	if _roster_row == null:
		return
	for ch in _roster_row.get_children():
		_roster_row.remove_child(ch)
		ch.queue_free()

	var fams: Array = GameState.state.get("familiars", [])
	if fams.is_empty():
		_insp_title.text = "Aucun familier"
		_insp_desc.text = "Les familiers apparaîtront ici."
		_preview.texture = null
		_equip_btn.disabled = true
		_feed_btn.disabled = true
		return

	var selected_fam: Dictionary = {}
	var first_species := str(fams[0].get("species", "ember_dragon"))
	var found_selected := false
	for f in fams:
		var species := str(f.get("species", ""))
		if species == _selected_species:
			selected_fam = f
			found_selected = true
	if not found_selected:
		_selected_species = first_species
		for f in fams:
			if str(f.get("species", "")) == _selected_species:
				selected_fam = f
				break

	for f in fams:
		var species := str(f.get("species", ""))
		var unlocked := bool(f.get("unlocked", false))
		var equipped := bool(f.get("equipped", false))
		var card := PixelTheme.make_panel("res://assets/ui/panel_dark_steel.png", 3)
		card.custom_minimum_size = Vector2(90, 86)
		card.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
		_roster_row.add_child(card)

		var card_v := VBoxContainer.new()
		card_v.add_theme_constant_override("separation", 1)
		card.add_child(card_v)

		var portrait := TextureRect.new()
		portrait.custom_minimum_size = Vector2(80, 50)
		portrait.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		portrait.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		portrait.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		portrait.texture = _familiar_frame(species, int(f.get("evolution", 1)))
		card_v.add_child(portrait)

		var select_btn := Button.new()
		select_btn.custom_minimum_size = Vector2(82, 24)
		select_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		select_btn.text = ("ÉQUIPÉ" if equipped else (str(f.get("name", species)) if unlocked else "VERROUILLÉ"))
		PixelTheme.style_button(select_btn, "gold" if species == _selected_species else ("copper" if equipped else "dark"))
		select_btn.pressed.connect(_select_species.bind(species))
		card_v.add_child(select_btn)

	if not selected_fam.is_empty():
		var unlocked := bool(selected_fam.get("unlocked", false))
		var equipped := bool(selected_fam.get("equipped", false))
		var evo := int(selected_fam.get("evolution", 1))
		var lvl := int(selected_fam.get("level", 1))
		var meta: Dictionary = GameData.FAMILIAR_META.get(_selected_species, {})
		_insp_title.text = "%s  ·  ÉVO %d  ·  NIV. %d" % [str(selected_fam.get("name", _selected_species)), evo, lvl] if unlocked else "%s  ·  NON ÉCLOS" % str(selected_fam.get("name", _selected_species))
		_insp_desc.text = str(meta.get("desc", ""))
		_preview.texture = _familiar_frame(_selected_species, evo)
		var max_slots := GameState.get_max_familiar_slots()
		var equipped_count := GameState.get_equipped_familiars().size()
		var can_remove := equipped and equipped_count > 1
		var can_equip := equipped or equipped_count < max_slots
		_equip_btn.disabled = (not unlocked and int(GameState.state.get("dragonShards", 0)) < int(meta.get("unlock_shards", 0))) or (equipped and not can_remove) or (unlocked and not equipped and not can_equip)
		if not unlocked:
			_equip_btn.text = "INVOQUER · %d ÉCLATS" % int(meta.get("unlock_shards", 0))
		elif equipped:
			_equip_btn.text = "RETIRER" if can_remove else "ACTIF"
		elif not can_equip:
			_equip_btn.text = "ÉQUIPE COMPLÈTE · NIV. %d" % (8 if int(GameState.state.get("level", 1)) < 8 else 24)
		else:
			_equip_btn.text = "ÉQUIPER"
		_feed_btn.visible = unlocked
		_feed_btn.disabled = not unlocked
		var can_evo := lvl >= evo * 5 and evo < 3
		_feed_btn.text = ("ÉVOLUER · %d ÉCLATS" % (evo * 8)) if can_evo else ("NOURRIR · %d BRAISES" % (10 + lvl * 6))
