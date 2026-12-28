extends Control

var _battle_arena: BattleArena
var _hud_gold: Label
var _hud_embers: Label
var _hud_shards: Label
var _hud_power: Label
var _hud_lvl: Label
var _cloud_badge: Button
var _mute_btn: Button
var _offline_btn: Button

var _tab_container: Control
var _tabs: Dictionary = {}
var _nav_buttons: Dictionary = {}
var _current_tab: String = "forge"

# Overlays
var _title_overlay: Control
var _auth_user_in: LineEdit
var _auth_pass_in: LineEdit
var _server_url_in: LineEdit
var _auth_msg: Label
var _offline_modal: PanelContainer
var _offline_lbl: Label
var _toast_lbl: Label

func _ready() -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	set_anchors_preset(Control.PRESET_FULL_RECT)
	_build_game_shell()
	_build_title_auth_overlay()
	_title_overlay.visible = false # Entrée directe en jeu ; le panneau de compte reste accessible via le bouton Compte.
	_build_offline_modal()
	_build_toast()

	GameState.state_changed.connect(_refresh_hud)
	GameState.offline_rewards_ready.connect(_on_offline_ready)
	GameState.toast_message.connect(_show_toast)
	CloudClient.auth_completed.connect(_on_auth_completed)
	CloudClient.connection_status_changed.connect(func(_ok: bool, txt: String):
		_cloud_badge.text = txt
	)

	_refresh_hud()
	_switch_tab("forge")
	AudioManager.play_bgm("era1")

func _build_game_shell() -> void:
	var bg_col := ColorRect.new()
	bg_col.color = GameData.PALETTE["charcoal"]
	bg_col.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(bg_col)

	var main_v := VBoxContainer.new()
	main_v.set_anchors_preset(Control.PRESET_FULL_RECT)
	main_v.add_theme_constant_override("separation", 0)
	add_child(main_v)

	# 1. TOP SCULPTED HUD (48px)
	var hud_p := PixelTheme.make_panel("res://assets/ui/panel_dark_steel.png", 4)
	hud_p.custom_minimum_size = Vector2(0, 48)
	main_v.add_child(hud_p)

	var hud_v := VBoxContainer.new()
	hud_v.add_theme_constant_override("separation", 2)
	hud_p.add_child(hud_v)

	var r1 := HBoxContainer.new()
	r1.add_theme_constant_override("separation", 6)
	hud_v.add_child(r1)

	_hud_lvl = PixelTheme.make_label("Niv.1", 10, GameData.PALETTE["gold"])
	r1.add_child(_hud_lvl)
	_hud_power = PixelTheme.make_label("PUIS 155", 10, GameData.PALETTE["ember"])
	r1.add_child(_hud_power)

	var sp1 := Control.new()
	sp1.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	r1.add_child(sp1)

	_offline_btn = Button.new()
	_offline_btn.text = "Coffre!"
	_offline_btn.visible = false
	_offline_btn.custom_minimum_size = Vector2(54, 18)
	PixelTheme.style_button(_offline_btn, "gold")
	_offline_btn.pressed.connect(func(): _offline_modal.visible = true)
	r1.add_child(_offline_btn)

	_cloud_badge = Button.new()
	_cloud_badge.text = "Compte"
	_cloud_badge.custom_minimum_size = Vector2(74, 18)
	PixelTheme.style_button(_cloud_badge, "dark")
	_cloud_badge.pressed.connect(func(): _title_overlay.visible = true)
	r1.add_child(_cloud_badge)

	_mute_btn = Button.new()
	_mute_btn.text = "Son"
	_mute_btn.custom_minimum_size = Vector2(38, 18)
	PixelTheme.style_button(_mute_btn, "dark")
	_mute_btn.pressed.connect(func():
		var m := AudioManager.toggle_mute()
		_mute_btn.text = "Muet" if m else "Son"
	)
	r1.add_child(_mute_btn)

	var r2 := HBoxContainer.new()
	r2.add_theme_constant_override("separation", 10)
	hud_v.add_child(r2)
	_hud_gold = _make_currency_pill(r2, "res://assets/ui/icons/cur_gold.svg", "220", GameData.PALETTE["gold"])
	_hud_embers = _make_currency_pill(r2, "res://assets/ui/icons/cur_embers.svg", "55", GameData.PALETTE["ember"])
	_hud_shards = _make_currency_pill(r2, "res://assets/ui/icons/cur_shards.svg", "14", Color("#A478D4"))

	# 2. PERSISTENT LIVE COMBAT ARENA VIEWPORT (224px tall)
	var arena_clip := Control.new()
	arena_clip.clip_contents = true
	arena_clip.custom_minimum_size = Vector2(0, 224)
	main_v.add_child(arena_clip)

	_battle_arena = BattleArena.new()
	arena_clip.add_child(_battle_arena)

	# 3. MIDDLE ACTIVE TAB PANEL (fills remaining height ~314px)
	var mid_margin := MarginContainer.new()
	mid_margin.size_flags_vertical = Control.SIZE_EXPAND_FILL
	mid_margin.add_theme_constant_override("margin_left", 4)
	mid_margin.add_theme_constant_override("margin_right", 4)
	mid_margin.add_theme_constant_override("margin_top", 2)
	mid_margin.add_theme_constant_override("margin_bottom", 2)
	main_v.add_child(mid_margin)

	_tab_container = Control.new()
	_tab_container.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_tab_container.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_tab_container.clip_contents = true
	mid_margin.add_child(_tab_container)

	_register_tab("forge", ForgePanel.new())
	_register_tab("hero", HeroPanel.new())
	_register_tab("familiars", FamiliarsPanel.new())
	_register_tab("tech", TechPanel.new())
	_register_tab("clans", ClansPanel.new())
	_register_tab("pvp", PvpPanel.new())
	_register_tab("codex", CodexErasPanel.new())

	# 4. Bottom navigation — compact engraved tabs with dedicated icon and label layers.
	var nav_p := PixelTheme.make_panel("res://assets/ui/panel_dark_steel.png", 4)
	nav_p.custom_minimum_size = Vector2(0, 58)
	main_v.add_child(nav_p)

	var nav_h := HBoxContainer.new()
	nav_h.add_theme_constant_override("separation", 3)
	nav_p.add_child(nav_h)

	var nav_specs := [
		["forge", "FORGE", "res://assets/ui/icons/tab_forge.svg"],
		["hero", "HÉROS", "res://assets/ui/icons/tab_hero.svg"],
		["familiars", "FAMIL.", "res://assets/ui/icons/tab_familiars.svg"],
		["tech", "TECH", "res://assets/ui/icons/tab_tech.svg"],
		["clans", "CLANS", "res://assets/ui/icons/tab_clans.svg"],
		["pvp", "PVP", "res://assets/ui/icons/tab_pvp.svg"],
		["codex", "ÈRES", "res://assets/ui/icons/tab_codex.svg"],
		["tcg", "TCG 🔒", "res://assets/ui/icons/tab_codex.svg"],
	]
	for spec in nav_specs:
		var tid: String = spec[0]
		var btn := Button.new()
		btn.flat = true
		btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		btn.custom_minimum_size = Vector2(0, 48)
		btn.add_theme_stylebox_override("normal", _nav_style(false, false))
		btn.add_theme_stylebox_override("hover", _nav_style(false, true))
		btn.add_theme_stylebox_override("pressed", _nav_style(true, false))
		btn.add_theme_stylebox_override("focus", _nav_style(false, true))
		var content := VBoxContainer.new()
		content.mouse_filter = Control.MOUSE_FILTER_IGNORE
		content.alignment = BoxContainer.ALIGNMENT_CENTER
		content.add_theme_constant_override("separation", 1)
		content.set_anchors_preset(Control.PRESET_FULL_RECT)
		btn.add_child(content)
		var icon := TextureRect.new()
		icon.texture = load(str(spec[2]))
		icon.custom_minimum_size = Vector2(22, 22)
		icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		icon.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		icon.mouse_filter = Control.MOUSE_FILTER_IGNORE
		icon.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		content.add_child(icon)
		var caption := PixelTheme.make_label(str(spec[1]), 7, GameData.PALETTE["ash"])
		caption.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		caption.mouse_filter = Control.MOUSE_FILTER_IGNORE
		caption.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		content.add_child(caption)
		if tid == "tcg":
			caption.add_theme_color_override("font_color", GameData.PALETTE["steel"])
			btn.pressed.connect(_show_tcg_locked)
		else:
			btn.pressed.connect(func(): _switch_tab(tid))
		nav_h.add_child(btn)
		_nav_buttons[tid] = btn

func _nav_style(active: bool, hovered: bool) -> StyleBoxFlat:
	var style := StyleBoxFlat.new()
	style.bg_color = Color("#3A2C22") if active else (Color("#302A35") if hovered else Color("#17151C"))
	style.border_color = Color("#F0C66B") if active else (Color("#8C6D7C") if hovered else Color("#4A414A"))
	style.set_border_width_all(1)
	style.border_width_top = 2 if active else 1
	style.border_width_bottom = 2 if active else 1
	style.set_corner_radius_all(4)
	style.shadow_color = Color(0.0, 0.0, 0.0, 0.55)
	style.shadow_size = 2 if active or hovered else 1
	style.shadow_offset = Vector2(0, 2)
	style.content_margin_left = 2
	style.content_margin_right = 2
	style.content_margin_top = 3
	style.content_margin_bottom = 3
	return style

func _make_currency_pill(parent: HBoxContainer, icon_path: String, initial: String, col: Color) -> Label:
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 4)
	parent.add_child(h)
	var ic := TextureRect.new()
	ic.texture = load(icon_path)
	ic.custom_minimum_size = Vector2(18, 18)
	ic.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	ic.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	h.add_child(ic)
	var lbl := PixelTheme.make_label(initial, 10, col)
	h.add_child(lbl)
	return lbl

func _register_tab(tid: String, node: Control) -> void:
	# Every section lives in its own vertical viewport: long panels remain usable
	# on short phones instead of placing buttons below the visible screen.
	var scroll := ScrollContainer.new()
	scroll.set_anchors_preset(Control.PRESET_FULL_RECT)
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_AUTO
	scroll.clip_contents = true
	scroll.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.add_theme_constant_override("scroll_deadzone", 8)
	node.set_anchors_preset(Control.PRESET_TOP_LEFT)
	node.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	node.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.add_child(node)
	scroll.visible = false
	_tab_container.add_child(scroll)
	_tabs[tid] = scroll
	call_deferred("_fit_tab_content", scroll, node)

func _fit_tab_content(scroll: ScrollContainer, panel: Control) -> void:
	if not is_instance_valid(scroll) or not is_instance_valid(panel) or panel.get_child_count() == 0:
		return
	var content_root := panel.get_child(0) as Control
	if content_root == null:
		return
	# The panel's own minimum is the sum of its internal VBox sections. Passing
	# it to ScrollContainer makes the lower controls reachable without guessing
	# a fixed height for every screen or every tab.
	var content_min := content_root.get_combined_minimum_size()
	panel.custom_minimum_size = Vector2(0.0, maxf(content_min.y, scroll.size.y))

func _show_tcg_locked() -> void:
	AudioManager.play_sfx("ui_click")
	_show_toast("MODE TCG · DÉBLOCAGE PERMANENT : 3,99 €", GameData.PALETTE["gold"])

func _switch_tab(tid: String) -> void:
	_current_tab = tid
	AudioManager.play_sfx("ui_click")
	for k in _tabs.keys():
		_tabs[k].visible = (k == tid)
		_nav_buttons[k].add_theme_stylebox_override("normal", _nav_style(k == tid, false))
		_nav_buttons[k].add_theme_stylebox_override("hover", _nav_style(k == tid, true))
		_nav_buttons[k].add_theme_stylebox_override("pressed", _nav_style(true, false))
		_nav_buttons[k].add_theme_stylebox_override("focus", _nav_style(k == tid, true))
	if tid == "forge":
		AudioManager.play_bgm("forge")
	elif tid == "clans":
		_tabs["clans"].get_child(0).call("refresh_clans")
	elif tid == "pvp":
		_tabs["pvp"].get_child(0).call("refresh_pvp")
	else:
		AudioManager.play_bgm("era1")

func _refresh_hud() -> void:
	var st := GameState.state
	var stats := GameState.get_derived_stats()
	_hud_lvl.text = "Niv.%d" % int(st.get("level", 1))
	_hud_power.text = "PUIS %d" % int(stats["power"])
	_hud_gold.text = str(int(st.get("gold", 0)))
	_hud_embers.text = str(int(st.get("embers", 0)))
	_hud_shards.text = str(int(st.get("dragonShards", 0)))

func _build_title_auth_overlay() -> void:
	_title_overlay = Control.new()
	_title_overlay.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(_title_overlay)

	var art := TextureRect.new()
	art.texture = load("res://assets/sprites/environments/title_key_art.png")
	art.set_anchors_preset(Control.PRESET_FULL_RECT)
	art.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	art.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	art.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_title_overlay.add_child(art)

	var shade := ColorRect.new()
	shade.color = Color(0.06, 0.05, 0.08, 0.56)
	shade.set_anchors_preset(Control.PRESET_FULL_RECT)
	_title_overlay.add_child(shade)

	var center_v := VBoxContainer.new()
	center_v.set_anchors_preset(Control.PRESET_FULL_RECT)
	center_v.alignment = BoxContainer.ALIGNMENT_CENTER
	center_v.add_theme_constant_override("separation", 10)
	_title_overlay.add_child(center_v)

	var title_lbl := PixelTheme.make_label("FORGEBOUND", 28, GameData.PALETTE["gold"])
	title_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	center_v.add_child(title_lbl)

	var sub_lbl := PixelTheme.make_label("L'ÈRE DES CENDRES", 13, GameData.PALETTE["ember"])
	sub_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	center_v.add_child(sub_lbl)

	var spacer := Control.new()
	spacer.custom_minimum_size = Vector2(0, 70)
	center_v.add_child(spacer)

	var card_margin := MarginContainer.new()
	card_margin.add_theme_constant_override("margin_left", 24)
	card_margin.add_theme_constant_override("margin_right", 24)
	center_v.add_child(card_margin)

	var auth_p := PixelTheme.make_panel("res://assets/ui/panel_gold_ornate.png", 10)
	card_margin.add_child(auth_p)

	var av := VBoxContainer.new()
	av.add_theme_constant_override("separation", 6)
	auth_p.add_child(av)

	av.add_child(PixelTheme.make_label("COMPTE CLOUD & MULTIJOUEUR", 11, GameData.PALETTE["gold"]))

	_server_url_in = LineEdit.new()
	_server_url_in.text = CloudClient.server_url
	_server_url_in.placeholder_text = "URL Backend (ex: http://127.0.0.1:8787)"
	av.add_child(_server_url_in)

	_auth_user_in = LineEdit.new()
	_auth_user_in.placeholder_text = "Nom d'Héritier (ex: KaelForgeron)"
	av.add_child(_auth_user_in)

	_auth_pass_in = LineEdit.new()
	_auth_pass_in.placeholder_text = "Mot de passe (6+ car.)"
	_auth_pass_in.secret = true
	av.add_child(_auth_pass_in)

	_auth_msg = PixelTheme.make_label("", 9, GameData.PALETTE["ember"])
	_auth_msg.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	av.add_child(_auth_msg)

	var row_auth := HBoxContainer.new()
	row_auth.add_theme_constant_override("separation", 6)
	av.add_child(row_auth)

	var login_b := Button.new()
	login_b.text = "Connexion"
	login_b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	PixelTheme.style_button(login_b, "copper")
	login_b.pressed.connect(func():
		CloudClient.server_url = _server_url_in.text.strip_edges()
		_auth_msg.text = "Connexion au serveur..."
		CloudClient.auth_login(_auth_user_in.text.strip_edges(), _auth_pass_in.text)
	)
	row_auth.add_child(login_b)

	var reg_b := Button.new()
	reg_b.text = "S'inscrire"
	reg_b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	PixelTheme.style_button(reg_b, "gold")
	reg_b.pressed.connect(func():
		CloudClient.server_url = _server_url_in.text.strip_edges()
		_auth_msg.text = "Création du compte..."
		CloudClient.auth_register(_auth_user_in.text.strip_edges(), _auth_pass_in.text)
	)
	row_auth.add_child(reg_b)

	var guest_b := Button.new()
	guest_b.text = "JOUER EN INVITÉ (Cloud Auto)"
	PixelTheme.style_button(guest_b, "gold")
	guest_b.pressed.connect(func():
		CloudClient.server_url = _server_url_in.text.strip_edges()
		_auth_msg.text = "Initialisation invité Cloud..."
		CloudClient.auth_guest(_auth_user_in.text.strip_edges())
	)
	av.add_child(guest_b)

	var local_b := Button.new()
	local_b.text = "Entrer en Mode Local (Hors-Ligne)"
	PixelTheme.style_button(local_b, "dark")
	local_b.pressed.connect(func():
		AudioManager.play_sfx("anvil_hit")
		_title_overlay.visible = false
	)
	av.add_child(local_b)

func _on_auth_completed(success: bool, data: Dictionary) -> void:
	if success:
		AudioManager.play_sfx("forge_legendary")
		_title_overlay.visible = false
		_cloud_badge.text = str(data.get("user", {}).get("username", "Cloud"))
		_show_toast("Connecté au Cloud : %s !" % _cloud_badge.text, GameData.PALETTE["gold"])
		CloudClient.fetch_save()
	else:
		_auth_msg.text = str(data.get("error", "Échec de connexion (vérifiez que le backend tourne)."))

func _build_offline_modal() -> void:
	_offline_modal = PixelTheme.make_panel("res://assets/ui/panel_gold_ornate.png", 10)
	_offline_modal.visible = false
	_offline_modal.position = Vector2(30, 190)
	_offline_modal.size = Vector2(300, 180)
	add_child(_offline_modal)

	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 8)
	_offline_modal.add_child(v)
	v.add_child(PixelTheme.make_label("RÉCOMPENSES HORS-LIGNE", 13, GameData.PALETTE["gold"]))
	_offline_lbl = PixelTheme.make_label("", 10, GameData.PALETTE["ash"])
	_offline_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	v.add_child(_offline_lbl)

	var claim_b := Button.new()
	claim_b.text = "RÉCUPÉRER LE BUTIN"
	PixelTheme.style_button(claim_b, "gold")
	claim_b.pressed.connect(func():
		GameState.claim_offline_rewards()
		_offline_modal.visible = false
		_offline_btn.visible = false
	)
	v.add_child(claim_b)

func _on_offline_ready(rw: Dictionary) -> void:
	var mins := int(rw.get("elapsedSeconds", 0)) / 60
	_offline_lbl.text = "Durée d'absence : %d min\n+%d Or  •  +%d Braises\n+%d Éclats Draconiques  •  +%d Charges d'Enclume" % [
		mins, int(rw.get("gold", 0)), int(rw.get("embers", 0)), int(rw.get("dragonShards", 0)), int(rw.get("anvilCharges", 0))
	]
	_offline_btn.visible = true
	if not _title_overlay.visible:
		_offline_modal.visible = true

func _build_toast() -> void:
	_toast_lbl = PixelTheme.make_label("", 11, GameData.PALETTE["gold"])
	_toast_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_toast_lbl.position = Vector2(12, 54)
	_toast_lbl.size = Vector2(336, 26)
	_toast_lbl.visible = false
	add_child(_toast_lbl)

func _show_toast(txt: String, col: Color) -> void:
	_toast_lbl.text = txt
	_toast_lbl.add_theme_color_override("font_color", col)
	_toast_lbl.visible = true
	_toast_lbl.modulate.a = 1.0
	var tw := create_tween()
	tw.tween_interval(1.9)
	tw.tween_property(_toast_lbl, "modulate:a", 0.0, 0.5)
	tw.tween_callback(func(): _toast_lbl.visible = false)
