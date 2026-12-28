class_name PvpPanel
extends Control

var _rank_lbl: Label
var _content: VBoxContainer
var _log_panel: PanelContainer
var _log_lbl: Label
var _showing_lb: bool = false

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

	var top_p := PixelTheme.make_panel("res://assets/ui/panel_gold_ornate.png", 6)
	root.add_child(top_p)
	var tv := VBoxContainer.new()
	tv.add_theme_constant_override("separation", 4)
	top_p.add_child(tv)

	_rank_lbl = PixelTheme.make_label("ARÈNE CLASSÉE • Connectez-vous au Cloud", 11, GameData.PALETTE["gold"])
	tv.add_child(_rank_lbl)

	var tabs := HBoxContainer.new()
	tabs.add_theme_constant_override("separation", 6)
	tv.add_child(tabs)

	var mm_btn := Button.new()
	mm_btn.text = "Matchmaking"
	mm_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	PixelTheme.style_button(mm_btn, "copper")
	mm_btn.pressed.connect(func():
		_showing_lb = false
		refresh_pvp()
	)
	tabs.add_child(mm_btn)

	var lb_btn := Button.new()
	lb_btn.text = "Classement Global"
	lb_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	PixelTheme.style_button(lb_btn, "dark")
	lb_btn.pressed.connect(func():
		_showing_lb = true
		refresh_pvp()
	)
	tabs.add_child(lb_btn)

	_log_panel = PixelTheme.make_panel("res://assets/ui/panel_copper_frame.png", 6)
	_log_panel.visible = false
	root.add_child(_log_panel)
	_log_lbl = PixelTheme.make_label("", 9, GameData.PALETTE["ash"])
	_log_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_log_panel.add_child(_log_lbl)

	_content = VBoxContainer.new()
	_content.add_theme_constant_override("separation", 5)
	root.add_child(_content)

	CloudClient.pvp_matchmake_loaded.connect(_on_matchmake_loaded)
	CloudClient.pvp_leaderboard_loaded.connect(_on_leaderboard_loaded)
	CloudClient.pvp_fight_completed.connect(_on_fight_completed)

func refresh_pvp() -> void:
	if CloudClient.token == "":
		_clear()
		_rank_lbl.text = "ARÈNE CLASSÉE • Connectez-vous pour le PvP ELO"
		return
	if _showing_lb:
		CloudClient.get_pvp_leaderboard()
	else:
		CloudClient.get_pvp_matchmake()

func _clear() -> void:
	for ch in _content.get_children():
		ch.queue_free()

func _on_matchmake_loaded(success: bool, data: Dictionary) -> void:
	_clear()
	if not success:
		_rank_lbl.text = str(data.get("error", "Erreur PvP."))
		return
	var me: Dictionary = data.get("me", {})
	_rank_lbl.text = "Division %s • ELO %d (%dV / %dD)" % [
		str(me.get("division", "Acier")), int(me.get("elo", 1000)), int(me.get("pvpWins", 0)), int(me.get("pvpLosses", 0))
	]

	for opp in data.get("opponents", []):
		var card := PixelTheme.make_panel("res://assets/ui/panel_dark_steel.png", 6)
		_content.add_child(card)
		var h := HBoxContainer.new()
		card.add_child(h)
		var iv := VBoxContainer.new()
		iv.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		h.add_child(iv)
		var tag := ("[%s] " % str(opp["clan_tag"])) if opp.get("clan_tag", null) != null else ""
		iv.add_child(PixelTheme.make_label("%s%s  (%s)" % [tag, opp["username"], opp["division"]], 10, GameData.PALETTE["gold"]))
		iv.add_child(PixelTheme.make_label("ELO %d  •  Puissance %d" % [int(opp["elo"]), int(opp["power_score"])], 9, GameData.PALETTE["ash"]))

		var oid := int(opp["id"])
		var btn := Button.new()
		btn.text = "COMBATTRE"
		btn.custom_minimum_size = Vector2(88, 28)
		PixelTheme.style_button(btn, "blood")
		btn.pressed.connect(func():
			AudioManager.play_sfx("sword_slash")
			CloudClient.pvp_fight(oid)
		)
		h.add_child(btn)

func _on_leaderboard_loaded(success: bool, data: Dictionary) -> void:
	_clear()
	if not success:
		return
	for row in data.get("leaderboard", []):
		var card := PixelTheme.make_panel("res://assets/ui/panel_dark_steel.png", 5)
		_content.add_child(card)
		var tag := ("[%s] " % str(row["clan_tag"])) if row.get("clan_tag", null) != null else ""
		var col := GameData.PALETTE["gold"] if int(row["rank"]) <= 3 else GameData.PALETTE["ash"]
		card.add_child(PixelTheme.make_label(
			"#%d  %s%s  —  %d ELO (%s)  •  PUIS %d" % [
				int(row["rank"]), tag, row["username"], int(row["elo"]), row["division"], int(row["power_score"])
			], 9, col
		))

func _on_fight_completed(success: bool, data: Dictionary) -> void:
	if not success:
		GameState.toast_message.emit(str(data.get("error", "Erreur combat PvP.")), GameData.PALETTE["blood"])
		return
	var vic := bool(data.get("victory", false))
	var delta := int(data.get("eloDelta", 0))
	var sign := "+" if delta >= 0 else ""
	var rw: Dictionary = data.get("rewards", {})
	GameState.state["gold"] = int(GameState.state.get("gold", 0)) + int(rw.get("gold", 0))
	GameState.state["dragonShards"] = int(GameState.state.get("dragonShards", 0)) + int(rw.get("dragonShards", 0))
	GameState.state["honor"] = int(GameState.state.get("honor", 0)) + int(rw.get("honor", 0))
	GameState.state_changed.emit()

	if vic:
		AudioManager.play_sfx("level_up")
	else:
		AudioManager.play_sfx("crit_hit")

	var lines: PackedStringArray = [
		"%s contre %s ! (%s%d ELO → %d • %s)" % [
			"VICTOIRE" if vic else "DÉFAITE",
			str(data.get("opponent", {}).get("username", "")),
			sign, delta, int(data.get("eloAfter", 1000)), str(data.get("division", ""))
		],
		"Récompenses : +%d Or, +%d Honneur, +%d Éclats" % [int(rw.get("gold", 0)), int(rw.get("honor", 0)), int(rw.get("dragonShards", 0))],
	]
	var log_arr: Array = data.get("log", [])
	for i in range(mini(5, log_arr.size())):
		var entry: Dictionary = log_arr[i]
		lines.append("T%d: %s frappe %s (-%d%s)" % [
			int(entry["turn"]), entry["actor"], entry["target"], int(entry["damage"]), " CRIT!" if entry["crit"] else ""
		])
	_log_lbl.text = "\n".join(lines)
	_log_panel.visible = true
	refresh_pvp()
