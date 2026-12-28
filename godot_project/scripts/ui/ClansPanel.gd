class_name ClansPanel
extends Control

var _content: VBoxContainer
var _status_lbl: Label
var _clan_name_input: LineEdit
var _clan_tag_input: LineEdit
var _chat_input: LineEdit

func _ready() -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	var scroll := ScrollContainer.new()
	scroll.set_anchors_preset(Control.PRESET_FULL_RECT)
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	add_child(scroll)

	var root := VBoxContainer.new()
	root.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	root.add_theme_constant_override("separation", 6)
	scroll.add_child(root)

	var hdr := HBoxContainer.new()
	root.add_child(hdr)
	hdr.add_child(PixelTheme.make_label("CLANS & RAIDS DRACONIQUES", 11, GameData.PALETTE["gold"]))
	var sp := Control.new()
	sp.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	hdr.add_child(sp)
	var ref_btn := Button.new()
	ref_btn.text = "Actualiser"
	PixelTheme.style_button(ref_btn, "dark")
	ref_btn.pressed.connect(refresh_clans)
	hdr.add_child(ref_btn)

	_status_lbl = PixelTheme.make_label("", 9, GameData.PALETTE["copper"])
	root.add_child(_status_lbl)

	_content = VBoxContainer.new()
	_content.add_theme_constant_override("separation", 6)
	root.add_child(_content)

	CloudClient.my_clan_loaded.connect(_on_my_clan_loaded)
	CloudClient.clans_listed.connect(_on_clans_listed)
	CloudClient.clan_action_completed.connect(_on_clan_action_completed)

func refresh_clans() -> void:
	if CloudClient.token == "":
		_clear()
		_status_lbl.text = "Connectez-vous au serveur Cloud pour accéder aux Clans persistants."
		return
	_status_lbl.text = "Chargement des Clans..."
	CloudClient.get_my_clan()

func _clear() -> void:
	for ch in _content.get_children():
		ch.queue_free()

func _on_my_clan_loaded(success: bool, data: Dictionary) -> void:
	if not success:
		_status_lbl.text = str(data.get("error", "Erreur réseau."))
		return
	if data.get("clan", null) == null:
		CloudClient.list_clans()
		return
	_status_lbl.text = "Clan synchronisé en temps réel"
	_render_my_clan(data)

func _render_my_clan(data: Dictionary) -> void:
	_clear()
	var clan: Dictionary = data["clan"]
	var perks: Dictionary = data.get("perks", {})

	var banner := PixelTheme.make_panel("res://assets/ui/panel_gold_ornate.png", 6)
	_content.add_child(banner)
	var bv := VBoxContainer.new()
	bv.add_theme_constant_override("separation", 3)
	banner.add_child(bv)

	var top_h := HBoxContainer.new()
	bv.add_child(top_h)
	var emb := TextureRect.new()
	var emb_p := "res://assets/ui/icons/%s.png" % str(clan.get("emblem_id", "emblem_anvil"))
	if ResourceLoader.exists(emb_p):
		emb.texture = load(emb_p)
	emb.custom_minimum_size = Vector2(28, 28)
	emb.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	top_h.add_child(emb)

	top_h.add_child(PixelTheme.make_label("[%s] %s • Niv.%d" % [clan["tag"], clan["name"], int(clan["level"])], 11, GameData.PALETTE["gold"]))
	var sp := Control.new()
	sp.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	top_h.add_child(sp)
	var lv_btn := Button.new()
	lv_btn.text = "Quitter"
	PixelTheme.style_button(lv_btn, "blood")
	lv_btn.pressed.connect(func(): CloudClient.leave_clan())
	top_h.add_child(lv_btn)

	bv.add_child(PixelTheme.make_label(str(clan.get("motto", "")), 9, GameData.PALETTE["ash"]))
	bv.add_child(PixelTheme.make_label(
		"Bonus Clan : +%d%% Or • +%d%% Vitesse Forge • +%d%% ATQ" % [
			int(perks.get("goldBonusPct", 5)), int(perks.get("forgeSpeedPct", 4)), int(perks.get("atkBonusPct", 3))
		], 9, GameData.PALETTE["ember"]
	))

	# Clan Dragon Raid Box
	var raid_p := PixelTheme.make_panel("res://assets/ui/panel_copper_frame.png", 6)
	_content.add_child(raid_p)
	var rv := VBoxContainer.new()
	rv.add_theme_constant_override("separation", 4)
	raid_p.add_child(rv)
	rv.add_child(PixelTheme.make_label("RAID DE CLAN : %s" % str(clan.get("raid_boss_name", "Boss")), 10, GameData.PALETTE["ember"]))
	var rbar := PixelTheme.make_progress_bar(GameData.PALETTE["blood"], 10)
	rbar.max_value = float(clan.get("raid_boss_max_hp", 50000))
	rbar.value = float(clan.get("raid_boss_hp", 50000))
	rv.add_child(rbar)
	rv.add_child(PixelTheme.make_label("PV : %d / %d" % [int(clan.get("raid_boss_hp", 0)), int(clan.get("raid_boss_max_hp", 0))], 9, GameData.PALETTE["ash"]))
	var raid_btn := Button.new()
	raid_btn.text = "FRAPPER LE BOSS DE CLAN (+Or & Éclats)"
	PixelTheme.style_button(raid_btn, "gold")
	raid_btn.pressed.connect(func(): CloudClient.clan_raid_strike())
	rv.add_child(raid_btn)

	# Roster
	var ros_p := PixelTheme.make_panel("res://assets/ui/panel_dark_steel.png", 6)
	_content.add_child(ros_p)
	var rosv := VBoxContainer.new()
	ros_p.add_child(rosv)
	rosv.add_child(PixelTheme.make_label("MEMBRES (%d)" % data.get("members", []).size(), 10, GameData.PALETTE["gold"]))
	for m in data.get("members", []):
		rosv.add_child(PixelTheme.make_label("• %s  —  PUIS %d  •  ELO %d" % [m["username"], int(m["power_score"]), int(m["elo"])], 9, GameData.PALETTE["ash"]))

	# Persistent Clan Chat
	var chat_p := PixelTheme.make_panel("res://assets/ui/panel_dark_steel.png", 6)
	_content.add_child(chat_p)
	var cv := VBoxContainer.new()
	cv.add_theme_constant_override("separation", 3)
	chat_p.add_child(cv)
	cv.add_child(PixelTheme.make_label("HALL DE CLAN", 10, GameData.PALETTE["gold"]))
	for msg in data.get("messages", []):
		cv.add_child(PixelTheme.make_label("%s: %s" % [msg["username"], msg["message"]], 9, GameData.PALETTE["ash"]))

	var send_h := HBoxContainer.new()
	cv.add_child(send_h)
	_chat_input = LineEdit.new()
	_chat_input.placeholder_text = "Message au clan..."
	_chat_input.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	send_h.add_child(_chat_input)
	var send_b := Button.new()
	send_b.text = "Envoyer"
	PixelTheme.style_button(send_b, "copper")
	send_b.pressed.connect(func():
		var txt := _chat_input.text.strip_edges()
		if txt != "":
			CloudClient.send_clan_chat(txt)
			_chat_input.text = ""
	)
	send_h.add_child(send_b)

func _on_clans_listed(success: bool, data: Dictionary) -> void:
	_clear()
	if not success:
		_status_lbl.text = str(data.get("error", "Erreur chargement clans."))
		return
	_status_lbl.text = "Rejoignez un Clan existant ou fondez le vôtre :"

	# Create Clan Box
	var cr_p := PixelTheme.make_panel("res://assets/ui/panel_copper_frame.png", 6)
	_content.add_child(cr_p)
	var crv := VBoxContainer.new()
	crv.add_theme_constant_override("separation", 4)
	cr_p.add_child(crv)
	crv.add_child(PixelTheme.make_label("FONDER UN CLAN", 10, GameData.PALETTE["gold"]))
	var inh := HBoxContainer.new()
	crv.add_child(inh)
	_clan_name_input = LineEdit.new()
	_clan_name_input.placeholder_text = "Nom du Clan"
	_clan_name_input.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	inh.add_child(_clan_name_input)
	_clan_tag_input = LineEdit.new()
	_clan_tag_input.placeholder_text = "TAG"
	_clan_tag_input.max_length = 5
	_clan_tag_input.custom_minimum_size = Vector2(64, 0)
	inh.add_child(_clan_tag_input)

	var cr_btn := Button.new()
	cr_btn.text = "Créer le Clan"
	PixelTheme.style_button(cr_btn, "gold")
	cr_btn.pressed.connect(func():
		CloudClient.create_clan(_clan_name_input.text.strip_edges(), _clan_tag_input.text.strip_edges(), "Forgés dans les cendres.")
	)
	crv.add_child(cr_btn)

	for c in data.get("clans", []):
		var card := PixelTheme.make_panel("res://assets/ui/panel_dark_steel.png", 6)
		_content.add_child(card)
		var h := HBoxContainer.new()
		card.add_child(h)
		var iv := VBoxContainer.new()
		iv.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		h.add_child(iv)
		iv.add_child(PixelTheme.make_label("[%s] %s (Niv.%d)" % [c["tag"], c["name"], int(c["level"])], 10, GameData.PALETTE["gold"]))
		iv.add_child(PixelTheme.make_label("%d membres • Puissance totale %d" % [int(c["member_count"]), int(c["total_power"])], 9, GameData.PALETTE["ash"]))
		var cid := int(c["id"])
		var jb := Button.new()
		jb.text = "Rejoindre"
		PixelTheme.style_button(jb, "copper")
		jb.pressed.connect(func(): CloudClient.join_clan(cid))
		h.add_child(jb)

func _on_clan_action_completed(action: String, success: bool, data: Dictionary) -> void:
	if not success:
		GameState.toast_message.emit(str(data.get("error", "Erreur Clan")), GameData.PALETTE["blood"])
		return
	if action == "raid":
		AudioManager.play_sfx("crit_hit")
		var rw: Dictionary = data.get("rewards", {})
		GameState.state["gold"] = int(GameState.state.get("gold", 0)) + int(rw.get("gold", 0))
		GameState.state["dragonShards"] = int(GameState.state.get("dragonShards", 0)) + int(rw.get("dragonShards", 0))
		GameState.toast_message.emit("Raid : %d dégâts ! +%d Or, +%d Éclats" % [int(data.get("damage", 0)), int(rw.get("gold", 0)), int(rw.get("dragonShards", 0))], GameData.PALETTE["gold"])
		GameState.state_changed.emit()
	refresh_clans()
