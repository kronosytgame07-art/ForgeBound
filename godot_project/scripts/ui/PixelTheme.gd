class_name PixelTheme
extends RefCounted

static func panel_style(tex_path: String, margin: int = 8) -> StyleBoxTexture:
	var sb := StyleBoxTexture.new()
	sb.texture = load(tex_path)
	sb.texture_margin_left = margin
	sb.texture_margin_top = margin
	sb.texture_margin_right = margin
	sb.texture_margin_bottom = margin
	sb.content_margin_left = margin
	sb.content_margin_top = margin
	sb.content_margin_right = margin
	sb.content_margin_bottom = margin
	return sb

static func style_button(btn: Button, variant: String = "copper") -> void:
	var mapped := variant if variant in ["gold", "copper", "blood", "dark"] else "copper"
	var plate_path := "res://assets/ui/buttons/btn_px_%s.svg" % mapped
	var sb_n := panel_style(plate_path, 10)
	sb_n.content_margin_top = 5
	sb_n.content_margin_bottom = 5
	var sb_p := sb_n.duplicate()
	sb_p.modulate_color = Color(0.86, 0.82, 0.80, 1.0)
	sb_p.content_margin_top = 6
	sb_p.content_margin_bottom = 4
	var sb_h := sb_n.duplicate()
	sb_h.modulate_color = Color(1.14, 1.10, 1.04, 1.0)

	btn.add_theme_stylebox_override("normal", sb_n)
	btn.add_theme_stylebox_override("hover", sb_h)
	btn.add_theme_stylebox_override("pressed", sb_p)
	btn.add_theme_stylebox_override("focus", sb_h)
	btn.add_theme_color_override("font_color", Color("#FFF3D4") if mapped == "gold" else GameData.PALETTE["ash"])
	btn.add_theme_color_override("font_hover_color", Color("#FFF0BC"))
	btn.add_theme_color_override("font_pressed_color", GameData.PALETTE["gold"])
	btn.add_theme_color_override("font_outline_color", Color("#0B0A0D"))
	btn.add_theme_constant_override("outline_size", 2)
	btn.add_theme_font_size_override("font_size", 11)
	btn.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST

static func style_forge_medallion(btn: TextureButton) -> void:
	btn.texture_normal = load("res://assets/ui/buttons/btn_forge_medallion.png")
	btn.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	btn.stretch_mode = TextureButton.STRETCH_KEEP_ASPECT_CENTERED

static func make_panel(tex_path: String = "res://assets/ui/panel_dark_steel.png", margin: int = 8) -> PanelContainer:
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", panel_style(tex_path, margin))
	p.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	return p

static func make_label(text: String, size: int = 11, color: Color = Color("#D4D0C8")) -> Label:
	var lbl := Label.new()
	lbl.text = text
	lbl.add_theme_font_size_override("font_size", size)
	lbl.add_theme_color_override("font_color", color)
	lbl.add_theme_color_override("font_outline_color", Color("#0B0A0D"))
	lbl.add_theme_constant_override("outline_size", 2)
	return lbl

static func make_progress_bar(fill_color: Color, height: int = 10) -> ProgressBar:
	var pb := ProgressBar.new()
	pb.show_percentage = false
	pb.custom_minimum_size = Vector2(0, height)
	var bg := StyleBoxFlat.new()
	bg.bg_color = Color("#151419")
	bg.border_color = Color("#45434B")
	bg.set_border_width_all(1)
	var fg := StyleBoxFlat.new()
	fg.bg_color = fill_color
	fg.border_color = Color("#0B0A0D")
	fg.set_border_width_all(1)
	pb.add_theme_stylebox_override("background", bg)
	pb.add_theme_stylebox_override("fill", fg)
	return pb
