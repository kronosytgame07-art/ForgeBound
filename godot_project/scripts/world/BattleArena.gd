class_name BattleArena
extends Node2D

signal boss_encountered(boss_name: String)

const ARENA_W := 360.0
const ARENA_H := 230.0
const GROUND_Y := 204.0
const COMBAT_VFX_ATLAS := "res://assets/sprites/vfx/vfx_combat_atlas.svg"

var _bg_far_1: Sprite2D
var _bg_far_2: Sprite2D
var _ground_1: Sprite2D
var _ground_2: Sprite2D
var _ash_particles: CPUParticles2D
var _ember_particles: CPUParticles2D

var _hero: ModularHero
var _familiar_sprite: Sprite2D
var _familiar_sprites: Array[Sprite2D] = []
var _familiar_species: Array[String] = []
var _familiar_frames: Array[int] = [0, 0, 0]
var _familiar_frame_timers: Array[float] = [0.0, 0.0, 0.0]
var _familiar_attack_cds: Array[float] = [1.0, 1.55, 2.1]
var _familiar_attack_flares: Array[float] = [0.0, 0.0, 0.0]
var _familiar_home_positions: Array[Vector2] = [Vector2(24, GROUND_Y - 52), Vector2(53, GROUND_Y - 70), Vector2(78, GROUND_Y - 48)]
var _enemy_sprite: Sprite2D
var _slash_vfx: Sprite2D

var _hero_hp_bar: ProgressBar
var _enemy_hp_bar: ProgressBar
var _enemy_name_lbl: Label
var _stage_banner_lbl: Label

var _hero_hp: float = 200.0
var _hero_max_hp: float = 200.0
var _enemy_hp: float = 100.0
var _enemy_max_hp: float = 100.0
var _enemy_data: Dictionary = {}

var _scroll_speed: float = 34.0
var _in_combat: bool = false
var _walk_timer: float = 0.0
var _hero_atk_cd: float = 0.0
var _enemy_atk_cd: float = 0.0
var _fam_atk_cd: float = 1.6
var _fam_atk_flare: float = 0.0
var _fam_frame: int = 0
var _fam_frame_timer: float = 0.0
var _fam_species: String = "ember_dragon"
var _enemy_anim_row: int = 0
var _enemy_frame: int = 0
var _enemy_frame_timer: float = 0.0
var _enemy_base_x: float = 264.0
var _enemy_lunge: float = 0.0
var _slash_active: bool = false
var _slash_frame: int = 0
var _slash_timer: float = 0.0
var _shake_time: float = 0.0
var _shake_mag: float = 0.0

func _ready() -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_build_environment()
	_build_entities()
	_build_arena_hud()
	GameState.familiar_changed.connect(_refresh_familiar)
	GameState.equipment_changed.connect(_sync_hero_max_hp)
	_sync_hero_max_hp()
	_refresh_familiar()
	_start_march_to_next_enemy()

func _build_environment() -> void:
	var far_tex: Texture2D = load("res://assets/sprites/environments/era1_parallax_far_contrast.png")
	_bg_far_1 = Sprite2D.new()
	_bg_far_1.texture = far_tex
	_bg_far_1.centered = false
	_bg_far_1.position = Vector2(0, 0)
	_bg_far_1.scale = Vector2(0.85, 0.85)
	add_child(_bg_far_1)

	_bg_far_2 = Sprite2D.new()
	_bg_far_2.texture = far_tex
	_bg_far_2.centered = false
	_bg_far_2.position = Vector2(far_tex.get_width() * 0.85, 0)
	_bg_far_2.scale = Vector2(0.85, 0.85)
	add_child(_bg_far_2)

	var grd_tex: Texture2D = load("res://assets/sprites/environments/era1_ground_contrast.png")
	_ground_1 = Sprite2D.new()
	_ground_1.texture = grd_tex
	_ground_1.centered = false
	_ground_1.position = Vector2(0, 174)
	_ground_1.scale = Vector2(0.92, 0.92)
	add_child(_ground_1)

	_ground_2 = Sprite2D.new()
	_ground_2.texture = grd_tex
	_ground_2.centered = false
	_ground_2.position = Vector2(grd_tex.get_width() * 0.92, 174)
	_ground_2.scale = Vector2(0.92, 0.92)
	add_child(_ground_2)

	# Drifting volcanic ash & incandescent embers (pixel-art atmospheric depth)
	_ash_particles = CPUParticles2D.new()
	_ash_particles.position = Vector2(ARENA_W * 0.5, 40)
	_ash_particles.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
	_ash_particles.emission_rect_extents = Vector2(190, 45)
	_ash_particles.amount = 22
	_ash_particles.lifetime = 3.2
	_ash_particles.direction = Vector2(-1, 0.5)
	_ash_particles.spread = 25.0
	_ash_particles.initial_velocity_min = 12.0
	_ash_particles.initial_velocity_max = 26.0
	_ash_particles.gravity = Vector2(-4, 6)
	_ash_particles.scale_amount_min = 1.0
	_ash_particles.scale_amount_max = 2.0
	_ash_particles.color = Color("#D4D0C8", 0.55)
	add_child(_ash_particles)

	_ember_particles = CPUParticles2D.new()
	_ember_particles.position = Vector2(ARENA_W * 0.5, 215)
	_ember_particles.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
	_ember_particles.emission_rect_extents = Vector2(180, 12)
	_ember_particles.amount = 18
	_ember_particles.lifetime = 2.2
	_ember_particles.direction = Vector2(-0.3, -1)
	_ember_particles.spread = 30.0
	_ember_particles.initial_velocity_min = 16.0
	_ember_particles.initial_velocity_max = 36.0
	_ember_particles.gravity = Vector2(0, -10)
	_ember_particles.scale_amount_min = 1.5
	_ember_particles.scale_amount_max = 2.5
	_ember_particles.color = GameData.PALETTE["ember"]
	add_child(_ember_particles)

func _build_entities() -> void:
	# Three visible combat companions, arranged beside the hero.
	for i in range(3):
		var fam_sprite := Sprite2D.new()
		fam_sprite.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		fam_sprite.hframes = 8
		fam_sprite.vframes = 2
		fam_sprite.position = _familiar_home_positions[i]
		var fam_scale := 0.62 if i == 1 else 0.58
		fam_sprite.scale = Vector2(fam_scale, fam_scale)
		fam_sprite.z_index = 2 + i
		fam_sprite.visible = false
		add_child(fam_sprite)
		_familiar_sprites.append(fam_sprite)
	_familiar_sprite = _familiar_sprites[0]

	_hero = ModularHero.new()
	_hero.position = Vector2(96, GROUND_Y)
	_hero.attack_impact.connect(_on_hero_attack_impact)
	add_child(_hero)

	_enemy_sprite = Sprite2D.new()
	_enemy_sprite.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_enemy_sprite.hframes = 8
	_enemy_sprite.vframes = 4
	_enemy_sprite.position = Vector2(265, GROUND_Y - 36)
	add_child(_enemy_sprite)

	_slash_vfx = Sprite2D.new()
	_slash_vfx.texture = load("res://assets/sprites/vfx/vfx_slash.png")
	_slash_vfx.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_slash_vfx.hframes = 6
	_slash_vfx.vframes = 1
	_slash_vfx.visible = false
	_slash_vfx.position = Vector2(226, GROUND_Y - 40)
	_slash_vfx.scale = Vector2(1.25, 1.25)
	add_child(_slash_vfx)

func _build_arena_hud() -> void:
	_stage_banner_lbl = PixelTheme.make_label("Ère I — Les Terres Calcinées  •  1-1 (Vague 1/5)", 10, GameData.PALETTE["gold"])
	_stage_banner_lbl.position = Vector2(10, 6)
	add_child(_stage_banner_lbl)

	_hero_hp_bar = PixelTheme.make_progress_bar(GameData.PALETTE["ember"], 7)
	_hero_hp_bar.position = Vector2(56, GROUND_Y + 6)
	_hero_hp_bar.size = Vector2(82, 7)
	add_child(_hero_hp_bar)

	_enemy_name_lbl = PixelTheme.make_label("Goule des Cendres", 10, GameData.PALETTE["ash"])
	_enemy_name_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_enemy_name_lbl.position = Vector2(170, 22)
	_enemy_name_lbl.size = Vector2(180, 16)
	add_child(_enemy_name_lbl)

	_enemy_hp_bar = PixelTheme.make_progress_bar(GameData.PALETTE["blood"], 8)
	_enemy_hp_bar.position = Vector2(212, GROUND_Y + 6)
	_enemy_hp_bar.size = Vector2(106, 8)
	add_child(_enemy_hp_bar)

func _sync_hero_max_hp() -> void:
	var stats := GameState.get_derived_stats()
	_hero_max_hp = float(stats["hp"])
	if _hero_hp <= 0.0 or _hero_hp > _hero_max_hp:
		_hero_hp = _hero_max_hp
	_hero_hp_bar.max_value = _hero_max_hp
	_hero_hp_bar.value = _hero_hp

func _refresh_familiar() -> void:
	var equipped: Array = GameState.get_equipped_familiars()
	_familiar_species.clear()
	for i in range(3):
		var sprite: Sprite2D = _familiar_sprites[i]
		if i >= equipped.size():
			sprite.visible = false
			_familiar_species.append("")
			continue
		var fam: Dictionary = equipped[i]
		var species := str(fam.get("species", "ember_dragon"))
		_familiar_species.append(species)
		var p := GameData.get_familiar_sheet_path(species, int(fam.get("evolution", 1)))
		if ResourceLoader.exists(p):
			sprite.texture = load(p)
			sprite.hframes = 8
			sprite.vframes = 2
			sprite.frame_coords = Vector2i.ZERO
			sprite.position = _familiar_home_positions[i]
			sprite.visible = true
		else:
			sprite.visible = false
	_fam_species = _familiar_species[0] if not _familiar_species.is_empty() else "ember_dragon"

func _start_march_to_next_enemy() -> void:
	_in_combat = false
	_walk_timer = 1.05
	_hero.play_anim("walk", 11.5, false)
	_spawn_next_enemy()
	_enemy_sprite.position.x = 398.0

func _spawn_next_enemy() -> void:
	var era := int(GameState.state.get("era", 1))
	var stage := int(GameState.state.get("stage", 1))
	var wave := int(GameState.state.get("wave", 1))
	var g_stage := (era - 1) * 10 + stage
	var is_boss := (wave == 5)
	var is_elite := (wave == 4)

	var base: Dictionary
	if is_boss:
		var boss_idx := (g_stage - 1) % GameData.STAGE_BOSSES.size()
		base = GameData.STAGE_BOSSES[boss_idx].duplicate(true)
	else:
		var pool: Array = []
		for e in GameData.ERA1_ENEMIES:
			if int(e.get("min_stage", 1)) <= g_stage:
				pool.append(e)
		if pool.is_empty():
			pool = GameData.ERA1_ENEMIES
		var idx := (g_stage * 3 + wave * 2 - 1) % pool.size()
		base = pool[idx].duplicate(true)

	# Exponential progressive difficulty across stages & eras
	var hp_mult := pow(1.44, float(g_stage - 1)) * (1.0 + (wave - 1) * 0.14) * (1.85 if is_elite else 1.0)
	var atk_mult := pow(1.33, float(g_stage - 1)) * (1.0 + (wave - 1) * 0.09) * (1.35 if is_elite else 1.0)
	var rew_mult := pow(1.32, float(g_stage - 1)) * (1.75 if is_elite else 1.0)

	_enemy_data = base
	_enemy_data["is_boss"] = is_boss
	_enemy_data["is_elite"] = is_elite
	_enemy_max_hp = round(float(base["hp"]) * hp_mult)
	_enemy_hp = _enemy_max_hp
	_enemy_data["scaled_atk"] = round(float(base["atk"]) * atk_mult)
	_enemy_data["scaled_gold"] = int(round(float(base["gold"]) * rew_mult))
	_enemy_data["scaled_xp"] = int(round(float(base["xp"]) * rew_mult))
	_enemy_data["scaled_embers"] = int(round(float(base["embers"]) * pow(1.20, float(g_stage - 1)) * (1.5 if is_elite else 1.0)))
	if is_elite:
		_enemy_data["shards"] = int(base.get("shards", 0)) + 2

	_enemy_sprite.texture = load(str(base["sprite"]))
	_enemy_sprite.hframes = 8
	_enemy_sprite.vframes = 4
	var fh := int(base.get("frame_h", 72))
	var is_air := str(base.get("loco", "ground")) == "air"
	_enemy_sprite.position.y = (GROUND_Y - fh * 0.5 - 22.0) if is_air else (GROUND_Y - fh * 0.5 + 4.0)
	_enemy_sprite.modulate = Color("#FFE3A3") if is_elite else Color.WHITE
	_enemy_anim_row = 0
	_enemy_frame = 0
	_enemy_lunge = 0.0

	_enemy_hp_bar.max_value = _enemy_max_hp
	_enemy_hp_bar.value = _enemy_hp
	var display_name := str(base["name"])
	if is_boss:
		display_name = "[BOSS] " + display_name
	elif is_elite:
		display_name = "[ÉLITE] " + display_name
	_enemy_name_lbl.text = display_name
	_enemy_name_lbl.add_theme_color_override("font_color", GameData.PALETTE["ember"] if is_boss else (GameData.PALETTE["gold"] if is_elite else GameData.PALETTE["ash"]))

	var era_info: Dictionary = GameData.ERAS[clampi(era - 1, 0, GameData.ERAS.size() - 1)]
	_stage_banner_lbl.text = "Ère %d — %s  •  %d-%d (Vague %d/5)" % [era, str(era_info["name"]), era, stage, wave]

	if is_boss:
		AudioManager.play_sfx("boss_roar")
		AudioManager.play_bgm("boss")
		boss_encountered.emit(str(base["name"]))
	else:
		AudioManager.play_bgm("era1")

func _process(delta: float) -> void:
	# Subtle camera hit shake
	if _shake_time > 0.0:
		_shake_time = maxf(0.0, _shake_time - delta)
		position = Vector2(randf_range(-_shake_mag, _shake_mag), randf_range(-_shake_mag, _shake_mag))
	else:
		position = Vector2.ZERO

	if _fam_atk_flare > 0.0:
		_fam_atk_flare = maxf(0.0, _fam_atk_flare - delta)
	for i in range(3):
		var fam_sprite: Sprite2D = _familiar_sprites[i]
		if not fam_sprite.visible:
			continue
		_familiar_attack_flares[i] = maxf(0.0, _familiar_attack_flares[i] - delta)
		_familiar_frame_timers[i] += delta
		var species := _familiar_species[i] if i < _familiar_species.size() else ""
		var fam_rate := 0.088 if species in ["ember_dragon", "spectral_raven"] else 0.095
		if _familiar_frame_timers[i] >= fam_rate:
			_familiar_frame_timers[i] = 0.0
			_familiar_frames[i] = (_familiar_frames[i] + 1) % 8
			var fam_row := 1 if _familiar_attack_flares[i] > 0.0 else 0
			fam_sprite.frame_coords = Vector2i(_familiar_frames[i], fam_row)
		if species in ["ash_wolf", "obsidian_golem"]:
			if not (species == "ash_wolf" and fam_sprite.position.x > _familiar_home_positions[i].x + 4.0):
				fam_sprite.position.y = GROUND_Y - 24.0 - float(i % 2) * 2.0
		else:
			fam_sprite.position.y = _familiar_home_positions[i].y + sin(Time.get_ticks_msec() * 0.0052 + float(i)) * 4.0
	if _enemy_lunge > 0.0:
		_enemy_lunge = maxf(0.0, _enemy_lunge - delta * 2.8)

	# Enemy 8-frame x 4-row animation (0=walk/wing-flap, 1=combat idle, 2=attack, 3=hurt)
	var is_boss := bool(_enemy_data.get("is_boss", false))
	var e_rate := 0.084 if is_boss else (0.088 if not _in_combat else 0.105)
	_enemy_frame_timer += delta
	if _enemy_frame_timer >= e_rate:
		_enemy_frame_timer = 0.0
		_enemy_frame = (_enemy_frame + 1) % 8
		if _enemy_frame == 0 and (_enemy_anim_row == 2 or _enemy_anim_row == 3):
			_enemy_anim_row = 1 if _in_combat else 0
		_enemy_sprite.frame_coords = Vector2i(_enemy_frame, _enemy_anim_row)

	# Slash VFX animation
	if _slash_active:
		_slash_timer += delta
		if _slash_timer >= 0.045:
			_slash_timer = 0.0
			_slash_frame += 1
			if _slash_frame >= 6:
				_slash_active = false
				_slash_vfx.visible = false
			else:
				_slash_vfx.frame = _slash_frame

	if not _in_combat:
		_scroll_parallax(delta)
		_walk_timer -= delta
		_enemy_base_x = 252.0 if is_boss else 264.0
		_enemy_sprite.position.x = lerpf(_enemy_sprite.position.x, _enemy_base_x, minf(1.0, delta * 4.5))
		_enemy_anim_row = 0
		if _walk_timer <= 0.0:
			_enemy_sprite.position.x = _enemy_base_x
			_in_combat = true
			_enemy_anim_row = 1
			_hero_atk_cd = 0.35
			_enemy_atk_cd = 1.15
			_hero.play_anim("idle", 7.0, false)
		return

	# Enemy lunge horizontal displacement during melee attack
	if _enemy_lunge > 0.0:
		_enemy_sprite.position.x = _enemy_base_x - sin(_enemy_lunge * PI) * 32.0
	else:
		_enemy_sprite.position.x = _enemy_base_x

	# Auto-combat loop (Hero + Familiar + Enemy)
	_hero_atk_cd -= delta
	if _hero_atk_cd <= 0.0:
		_hero_atk_cd = 0.92
		_hero.play_anim("attack", 11.0, true)

	for i in range(3):
		if not _familiar_sprites[i].visible:
			continue
		_familiar_attack_cds[i] -= delta
		if _familiar_attack_cds[i] <= 0.0:
			_familiar_attack_cds[i] = 1.75 + float(i) * 0.18
			_familiar_attack(i)

	_enemy_atk_cd -= delta
	if _enemy_atk_cd <= 0.0:
		_enemy_atk_cd = 1.55 if is_boss else 1.48
		_enemy_attack()

func _scroll_parallax(delta: float) -> void:
	var far_w := _bg_far_1.texture.get_width() * _bg_far_1.scale.x
	for sp in [_bg_far_1, _bg_far_2]:
		sp.position.x -= _scroll_speed * 0.45 * delta
		if sp.position.x <= -far_w:
			sp.position.x += far_w * 2.0

	var grd_w := _ground_1.texture.get_width() * _ground_1.scale.x
	for sp in [_ground_1, _ground_2]:
		sp.position.x -= _scroll_speed * 1.4 * delta
		if sp.position.x <= -grd_w:
			sp.position.x += grd_w * 2.0

func _familiar_attack(index: int) -> void:
	if not _in_combat or _enemy_hp <= 0.0 or index < 0 or index >= _familiar_sprites.size():
		return
	var fam_sprite: Sprite2D = _familiar_sprites[index]
	if not fam_sprite.visible:
		return
	_familiar_attack_flares[index] = 0.55
	_fam_atk_flare = 0.55
	var species := _familiar_species[index]
	var stats := GameState.get_derived_stats()
	var dmg_i := maxi(4, int(round(float(stats["atk"]) * 0.45)))
	if species == "ash_wolf":
		var home_x := _familiar_home_positions[index].x
		var tw := create_tween()
		tw.tween_property(fam_sprite, "position:x", _enemy_base_x - 36.0 - float(index) * 8.0, 0.22)
		tw.tween_callback(func(): _apply_enemy_damage(dmg_i, false))
		tw.tween_property(fam_sprite, "position:x", home_x, 0.24)
	else:
		var col := GameData.PALETTE["ember"] if species == "ember_dragon" else (Color("#B98FF0") if species in ["spectral_raven", "abyssal_owl"] else Color("#A9B6C5"))
		_spawn_ranged_bolt(fam_sprite.position + Vector2(12, 0), _enemy_sprite.position, col, func(): _apply_enemy_damage(dmg_i, false))

func _combat_vfx_texture(column: int, row: int) -> AtlasTexture:
	var atlas := load(COMBAT_VFX_ATLAS) as Texture2D
	var frame := AtlasTexture.new()
	frame.atlas = atlas
	frame.region = Rect2(column * 256.0, row * 160.0, 256.0, 160.0)
	return frame

func _spawn_attack_arc(at: Vector2, theme: int = 0, facing_left: bool = false) -> void:
	var arc := Sprite2D.new()
	arc.texture = _combat_vfx_texture(clampi(theme, 0, 3), 0)
	arc.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	arc.position = at
	arc.rotation = PI if facing_left else 0.0
	arc.scale = Vector2(0.22, 0.22)
	arc.z_index = 17
	add_child(arc)
	var tw := create_tween().set_parallel(true)
	tw.tween_property(arc, "scale", Vector2(0.34, 0.34), 0.12).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_property(arc, "modulate:a", 0.0, 0.18)
	tw.chain().tween_callback(arc.queue_free)

func _spawn_impact_vfx(at: Vector2, theme: int = 0, size: float = 0.20) -> void:
	var impact := Sprite2D.new()
	impact.texture = _combat_vfx_texture(clampi(theme, 0, 3), 2)
	impact.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	impact.position = at
	impact.scale = Vector2(size * 0.72, size * 0.72)
	impact.z_index = 18
	add_child(impact)
	var tw := create_tween().set_parallel(true)
	tw.tween_property(impact, "scale", Vector2(size, size), 0.16).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_property(impact, "modulate:a", 0.0, 0.24)
	tw.chain().tween_callback(impact.queue_free)

func _spawn_ranged_bolt(from_pos: Vector2, to_pos: Vector2, col: Color, on_hit: Callable) -> void:
	# Use dedicated pixel-art projectile sprites instead of flat ColorRect blocks.
	var theme := 0
	if col.b > 0.62 and col.r < 0.8:
		theme = 2
	elif col.r > 0.65 and col.g < 0.42:
		theme = 1
	elif col.b > 0.72 and col.g > 0.55:
		theme = 3
	var bolt := Sprite2D.new()
	bolt.texture = _combat_vfx_texture(theme, 1)
	bolt.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	bolt.position = from_pos
	bolt.z_index = 16
	var travel := to_pos - from_pos
	bolt.rotation = travel.angle()
	bolt.scale = Vector2(0.16, 0.16)
	add_child(bolt)
	var tw := create_tween().set_parallel(true)
	tw.tween_property(bolt, "position", to_pos, 0.34).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tw.tween_property(bolt, "scale", Vector2(0.13, 0.13), 0.34)
	tw.chain().tween_callback(func():
		bolt.queue_free()
		_spawn_impact_vfx(to_pos, theme, 0.18)
		if on_hit.is_valid():
			on_hit.call()
	)

func _apply_enemy_damage(dmg_i: int, is_crit: bool, prefix: String = "") -> void:
	if not _in_combat or _enemy_hp <= 0.0:
		return
	_enemy_hp = maxf(0.0, _enemy_hp - dmg_i)
	_enemy_hp_bar.value = _enemy_hp
	_spawn_impact_vfx(_enemy_sprite.position + Vector2(-14, -30), 0 if not is_crit else 2, 0.24 if is_crit else 0.18)
	_enemy_anim_row = 3
	_enemy_frame = 0
	if is_crit:
		AudioManager.play_sfx("crit_hit")
		_trigger_shake(0.14, 3.2)
		_spawn_floating_text("%sCRIT %d!" % [prefix, dmg_i], _enemy_sprite.position + Vector2(-10, -34), GameData.PALETTE["ember"], 13)
	else:
		AudioManager.play_sfx("sword_slash")
		_spawn_floating_text("%s%d" % [prefix, dmg_i], _enemy_sprite.position + Vector2(-6, -28), GameData.PALETTE["ash"], 11)
	if _enemy_hp <= 0.0:
		_on_enemy_defeated()

func _on_hero_attack_impact() -> void:
	if not _in_combat:
		return
	var stats := GameState.get_derived_stats()
	var is_crit := randf() < float(stats["crit"])
	var dmg := float(stats["atk"]) * randf_range(0.92, 1.12) * (1.85 if is_crit else 1.0)
	var dmg_i := maxi(2, int(round(dmg)))
	_slash_active = true
	_slash_frame = 0
	_slash_vfx.frame = 0
	_slash_vfx.visible = true
	_slash_vfx.position = _enemy_sprite.position + Vector2(-18, 0)
	_spawn_attack_arc(_enemy_sprite.position + Vector2(-10, -34), 0, false)
	_apply_enemy_damage(dmg_i, is_crit)

func _enemy_attack() -> void:
	if not _in_combat or _enemy_hp <= 0.0:
		return
	_enemy_anim_row = 2
	_enemy_frame = 0
	var stats := GameState.get_derived_stats()
	var raw := float(_enemy_data.get("scaled_atk", 12))
	var dmg := maxi(1, int(round(raw - float(stats["def"]) * 0.42)))
	var at := str(_enemy_data.get("atk_type", "melee"))
	if at != "melee":
		var col := GameData.PALETTE["ember"]
		if at in ["blood_orb", "crimson_wave", "boss_malakor"]:
			col = Color("#D94A5A")
		elif at in ["shadow_blade", "boss_vorthax"]:
			col = Color("#B98FF0")
		_spawn_ranged_bolt(_enemy_sprite.position + Vector2(-24, -10), _hero.position + Vector2(0, -34), col, func(): _damage_hero(dmg))
	else:
		_enemy_lunge = 1.0
		# Delay melee damage until the weapon visually reaches the hero.
		var hit_theme := 1 if str(_enemy_data.get("atk_type", "")) in ["blood", "blood_orb", "crimson_wave"] else 2
		var hit_tween := create_tween()
		hit_tween.tween_interval(0.18)
		hit_tween.tween_callback(func():
			if _in_combat and _enemy_hp > 0.0:
				_spawn_attack_arc(_hero.position + Vector2(12, -38), hit_theme, true)
				_damage_hero(dmg)
		)

func _damage_hero(dmg: int) -> void:
	_hero_hp = maxf(0.0, _hero_hp - dmg)
	_hero_hp_bar.value = _hero_hp
	_spawn_impact_vfx(_hero.position + Vector2(0, -38), 1, 0.18)
	_spawn_floating_text("-%d" % dmg, _hero.position + Vector2(-8, -68), Color("#D95763"), 10)
	if _hero_hp <= 0.0:
		_hero_hp = _hero_max_hp
		_hero_hp_bar.value = _hero_hp
		if int(GameState.state.get("wave", 1)) >= 4:
			GameState.state["wave"] = 1
		GameState.toast_message.emit("Défaite ! Mode Farm activé — Forgez un meilleur équipement avant de défier le Boss !", GameData.PALETTE["copper"])
		_start_march_to_next_enemy()

func _on_enemy_defeated() -> void:
	_in_combat = false
	AudioManager.play_sfx("enemy_die")
	var g := int(_enemy_data.get("scaled_gold", 20))
	var xp := int(_enemy_data.get("scaled_xp", 15))
	var emb := int(_enemy_data.get("scaled_embers", 2))
	var sh := int(_enemy_data.get("shards", 0))
	GameState.grant_combat_rewards(g, xp, emb, sh)
	_spawn_floating_text("+%d Or" % g, _enemy_sprite.position + Vector2(-12, -48), GameData.PALETTE["gold"], 11)

	# Heal 25% HP between waves
	_sync_hero_max_hp()
	_hero_hp = minf(_hero_max_hp, _hero_hp + _hero_max_hp * 0.28)
	_hero_hp_bar.value = _hero_hp

	if bool(_enemy_data.get("is_boss", false)):
		_hero.play_anim("victory", 8.0, true)
		GameState.toast_message.emit("BOSS TERRASSÉ ! +%d Éclats Draconiques !" % sh, GameData.PALETTE["gold"])

	GameState.advance_wave()
	_start_march_to_next_enemy()

func _trigger_shake(duration: float, magnitude: float) -> void:
	_shake_time = duration
	_shake_mag = magnitude

func _spawn_floating_text(txt: String, world_pos: Vector2, color: Color, fsize: int) -> void:
	var lbl := PixelTheme.make_label(txt, fsize, color)
	lbl.position = world_pos
	add_child(lbl)
	var tw := create_tween()
	tw.set_parallel(true)
	tw.tween_property(lbl, "position:y", world_pos.y - 26.0, 0.72)
	tw.tween_property(lbl, "modulate:a", 0.0, 0.72)
	tw.chain().tween_callback(lbl.queue_free)
