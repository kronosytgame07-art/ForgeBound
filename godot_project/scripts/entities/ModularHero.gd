class_name ModularHero
extends Node2D

signal attack_impact()

@export var use_full_paperdoll: bool = false

var _mode: String = "idle"
var _attack_p: float = 0.0
var _hit_done: bool = false
var _time: float = 0.0
var _equip_flash: float = 0.0

const ATK_TORSO_SEQ := [
	Vector3(-4.0, 1.0, 6.0),
	Vector3(-7.0, 2.0, 11.0),
	Vector3(6.0, -1.0, -14.0),
	Vector3(11.0, 1.0, -18.0),
	Vector3(10.0, 2.0, -14.0),
	Vector3(6.0, 1.0, -8.0),
	Vector3(2.0, 0.0, -3.0),
	Vector3(0.0, 0.0, 0.0),
]

var _rig_root: Node2D
var _back_waist_pivot: Node2D
var _waist_pivot: Node2D
var _acc_sp: Sprite2D
var _body_sp: Sprite2D
var _helm_sp: Sprite2D
var _gear_layers: Dictionary = {}
var _offhand_sp: Sprite2D
var _weapon_pivot: Node2D
var _weapon_sp: Sprite2D
var _ember_particles: CPUParticles2D

func _ready() -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_build_articulated_rig()
	GameState.equipment_changed.connect(_on_equipment_changed)
	refresh_equipment()

func _build_articulated_rig() -> void:
	_ember_particles = CPUParticles2D.new()
	_ember_particles.emitting = false
	_ember_particles.amount = 16
	_ember_particles.lifetime = 0.85
	_ember_particles.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
	_ember_particles.emission_rect_extents = Vector2(24, 30)
	_ember_particles.direction = Vector2(0, -1)
	_ember_particles.spread = 35.0
	_ember_particles.initial_velocity_min = 16.0
	_ember_particles.initial_velocity_max = 36.0
	_ember_particles.gravity = Vector2(0, -10)
	_ember_particles.scale_amount_min = 1.5
	_ember_particles.scale_amount_max = 2.6
	_ember_particles.color = GameData.PALETTE["ember"]
	_ember_particles.position = Vector2(0, -38)
	add_child(_ember_particles)

	_rig_root = Node2D.new()
	add_child(_rig_root)

	# 1. Back waist pivot (Cloak / Rune Halo / Soul Chains / Draconic Wings behind body)
	_back_waist_pivot = Node2D.new()
	_back_waist_pivot.position = Vector2(0, -33)
	_rig_root.add_child(_back_waist_pivot)

	_acc_sp = Sprite2D.new()
	_acc_sp.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	# Accessory sprites are centered on their own canvas. The cloak needs its
	# attachment point at the shoulders, with the fabric falling behind the torso.
	_acc_sp.position = Vector2(-15, -8)
	_acc_sp.centered = true
	_back_waist_pivot.add_child(_acc_sp)

	# 2. Articulated 8-frame x 3-row HD Armored Body (row 0=idle, row 1=walk, row 2=attack)
	_body_sp = Sprite2D.new()
	_body_sp.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_body_sp.hframes = 8
	_body_sp.vframes = 3
	_body_sp.position = Vector2(0, -42)
	_rig_root.add_child(_body_sp)

	# 3. Front waist pivot (0, -33) — welded rigidly to upper torso & head across ALL 24 frames!
	_waist_pivot = Node2D.new()
	_waist_pivot.position = Vector2(0, -33)
	_rig_root.add_child(_waist_pivot)

	# Head Anchor — Exact Equipped HD Helmet (+2, -39 relative to waist)
	_helm_sp = Sprite2D.new()
	_helm_sp.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_helm_sp.position = Vector2(2, -39)
	_helm_sp.centered = true
	_waist_pivot.add_child(_helm_sp)

	# Equipment overlays share the animated waist/torso anchor. Their positions
	# are authored in character space, not screen space, so they follow walk/attack.
	_create_gear_layer("pauldrons", Vector2(0, -7), Vector2(0.58, 0.58), 2)
	_create_gear_layer("gloves", Vector2(0, 3), Vector2(0.48, 0.48), 4)
	_create_gear_layer("belt", Vector2(0, 7), Vector2(0.52, 0.52), 3)
	_create_gear_layer("greaves", Vector2(0, 18), Vector2(0.50, 0.50), 2)
	_create_gear_layer("boots", Vector2(0, 29), Vector2(0.48, 0.48), 3)

	# Left Hand Anchor — Exact Equipped HD Offhand Shield / Dagger / Grimoire
	_offhand_sp = Sprite2D.new()
	_offhand_sp.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_offhand_sp.position = Vector2(-17, -8)
	_offhand_sp.centered = true
	_offhand_sp.z_index = 5
	_waist_pivot.add_child(_offhand_sp)

	# Right Hand Grip Pivot — Exact Equipped HD Main Weapon with full swing arc
	_weapon_pivot = Node2D.new()
	_weapon_pivot.position = Vector2(17, -6)
	_weapon_pivot.z_index = 6
	_waist_pivot.add_child(_weapon_pivot)

	_weapon_sp = Sprite2D.new()
	_weapon_sp.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_weapon_sp.position = Vector2(0, -13)
	_weapon_sp.centered = true
	_weapon_pivot.add_child(_weapon_sp)

func _create_gear_layer(slot: String, anchor: Vector2, layer_scale: Vector2, layer_z: int) -> void:
	var layer := Sprite2D.new()
	layer.name = "Gear_" + slot
	layer.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	layer.centered = true
	layer.position = anchor
	layer.scale = layer_scale
	layer.z_index = layer_z
	_waist_pivot.add_child(layer)
	_gear_layers[slot] = layer

func _refresh_gear_layer(slot: String, equipped: Dictionary) -> void:
	var layer: Sprite2D = _gear_layers.get(slot) as Sprite2D
	if layer == null:
		return
	var item = equipped.get(slot, null)
	if typeof(item) != TYPE_DICTIONARY or not item.has("spriteId"):
		layer.texture = null
		layer.visible = false
		return
	var sprite_path := GameData.get_item_icon_path(str(item["spriteId"]))
	layer.texture = load(sprite_path) if ResourceLoader.exists(sprite_path) else null
	layer.visible = layer.texture != null

func set_paperdoll_mode(enabled: bool) -> void:
	use_full_paperdoll = enabled
	_apply_equipment_layer_visibility()

func _apply_equipment_layer_visibility() -> void:
	# Never hide equipped visual layers when switching preview modes.
	for layer in [_helm_sp, _offhand_sp, _weapon_sp, _acc_sp]:
		layer.visible = layer.texture != null
	for slot in _gear_layers:
		var gear_layer: Sprite2D = _gear_layers[slot]
		gear_layer.visible = gear_layer.texture != null

func _on_equipment_changed() -> void:
	_equip_flash = 1.0
	refresh_equipment()

func _get_armor_body_tier() -> int:
	# The body sprite is the chestplate silhouette. Rings, boots and gloves must
	# never change the torso art tier as a side effect of their own tier.
	var eq: Dictionary = GameState.state.get("equipped", {})
	var chest = eq.get("chestplate", null)
	if typeof(chest) == TYPE_DICTIONARY:
		return clampi(int(chest.get("tier", 1)), 1, 5)
	return 1

func refresh_equipment() -> void:
	var eq: Dictionary = GameState.state.get("equipped", {})
	var body_tier := _get_armor_body_tier()
	var anim_path := "res://assets/sprites/hero/hero_body_%d_anim.png" % body_tier
	if ResourceLoader.exists(anim_path):
		_body_sp.texture = load(anim_path)
		_body_sp.hframes = 8
		_body_sp.vframes = 3
	else:
		var body_path := "res://assets/sprites/hero/hero_body_%d.png" % body_tier
		if ResourceLoader.exists(body_path):
			_body_sp.texture = load(body_path)
			_body_sp.hframes = 1
			_body_sp.vframes = 1

	# Helmet
	var helm = eq.get("helmet", null)
	if typeof(helm) == TYPE_DICTIONARY and helm.has("spriteId"):
		var p := "res://assets/sprites/equipment_hd/%s.png" % str(helm["spriteId"])
		_helm_sp.texture = load(p) if ResourceLoader.exists(p) else null
		_helm_sp.scale = Vector2(0.88, 0.88)
		_helm_sp.visible = _helm_sp.texture != null
	else:
		_helm_sp.visible = false

	# Armor pieces rendered as independent animated overlays.
	for slot in ["pauldrons", "gloves", "belt", "greaves", "boots"]:
		_refresh_gear_layer(slot, eq)

	# Main Weapon
	var wpn = eq.get("main_weapon", null)
	if typeof(wpn) == TYPE_DICTIONARY and wpn.has("spriteId"):
		var p := "res://assets/sprites/equipment_hd/%s.png" % str(wpn["spriteId"])
		_weapon_sp.texture = load(p) if ResourceLoader.exists(p) else null
		var sc := 1.15 if int(wpn.get("tier", 1)) >= 4 else 1.0
		_weapon_sp.scale = Vector2(sc, sc)
		_weapon_sp.offset = Vector2.ZERO
		_weapon_sp.visible = _weapon_sp.texture != null
	else:
		_weapon_sp.visible = false

	# Offhand
	var off = eq.get("offhand", null)
	if typeof(off) == TYPE_DICTIONARY and off.has("spriteId"):
		var p := "res://assets/sprites/equipment_hd/%s.png" % str(off["spriteId"])
		_offhand_sp.texture = load(p) if ResourceLoader.exists(p) else null
		_offhand_sp.scale = Vector2(0.88, 0.88)
		_offhand_sp.visible = _offhand_sp.texture != null
	else:
		_offhand_sp.visible = false

	# Accessory
	var acc = eq.get("accessory", null)
	if typeof(acc) == TYPE_DICTIONARY and acc.has("spriteId"):
		var sid := str(acc["spriteId"])
		var p := "res://assets/sprites/equipment_hd/%s.png" % sid
		_acc_sp.texture = load(p) if ResourceLoader.exists(p) else null
		_acc_sp.scale = Vector2(1.18, 1.12) if sid == "acc_draconic_wings" else Vector2(1.0, 1.0)
		# Cloak is anchored at the shoulders; jewelry and halo stay centered on the upper body.
		_acc_sp.position = Vector2(-21, -8) if sid == "acc_ash_cloak" else Vector2(-1, -18)
		_acc_sp.visible = _acc_sp.texture != null
	else:
		_acc_sp.visible = false

	var has_leg := body_tier >= 5
	for slot in GameData.EQUIPMENT_SLOTS:
		var it = eq.get(slot, null)
		if typeof(it) == TYPE_DICTIONARY and str(it.get("rarity", "")) in ["legendary", "mythic"]:
			has_leg = true
	_ember_particles.emitting = has_leg
	_apply_equipment_layer_visibility()

func play_anim(anim_name: String, _fps: float = 8.0, _one_shot: bool = false) -> void:
	if anim_name == "attack" or anim_name == "forge_strike":
		_mode = "attack"
		_attack_p = 0.0
		_hit_done = false
	else:
		_mode = anim_name

func _process(delta: float) -> void:
	_time += delta
	if _equip_flash > 0.0:
		_equip_flash = maxf(0.0, _equip_flash - delta * 2.0)
		_rig_root.modulate = Color(1.0 + _equip_flash * 0.8, 1.0 + _equip_flash * 0.65, 1.0 + _equip_flash * 0.2, 1.0)
	else:
		_rig_root.modulate = Color.WHITE

	var breath := sin(_time * 3.8)
	var row := 0
	var f_idx := int(floor(_time * 6.5)) % 8
	var root_x := 0.0
	var t_dx := 0.0
	var t_dy := 0.0
	var t_rot := 0.0
	var wpn_ang := -0.35 + breath * 0.08 + PI * 0.28

	if _mode == "walk":
		row = 1
		f_idx = int(floor(_time * 11.5)) % 8
		var s := sin((float(f_idx) / 8.0) * TAU)
		t_dx = 1.0
		t_dy = -absf(s) * 3.2
		t_rot = deg_to_rad(5.0 + s * 3.0)
		wpn_ang = -0.22 + s * 0.30 + PI * 0.28
	elif _mode == "attack":
		row = 2
		_attack_p += delta * 2.15
		f_idx = clampi(int(floor(_attack_p * 8.0)), 0, 7)
		var v: Vector3 = ATK_TORSO_SEQ[f_idx]
		t_dx = v.x
		t_dy = v.y
		t_rot = deg_to_rad(-v.z)
		if not _hit_done and _attack_p >= 0.44:
			_hit_done = true
			attack_impact.emit()
		if _attack_p < 0.30:
			var k := _attack_p / 0.30
			root_x = -3.0 * k
			wpn_ang = (-0.35 - 1.85 * k) + PI * 0.28
		elif _attack_p < 0.62:
			var k := (_attack_p - 0.30) / 0.32
			var ease_k := 1.0 - pow(1.0 - k, 3.0)
			root_x = -3.0 + 12.0 * ease_k
			wpn_ang = (-2.20 + 3.55 * ease_k) + PI * 0.28
		elif _attack_p < 1.0:
			var k := (_attack_p - 0.62) / 0.38
			root_x = 9.0 * (1.0 - k)
			wpn_ang = (1.35 * (1.0 - k) - 0.35 * k) + PI * 0.28
		else:
			_mode = "idle"
			_attack_p = 0.0
	else:
		var s := sin((float(f_idx) / 8.0) * TAU)
		t_dy = s * 1.4
		t_rot = deg_to_rad(-s * 1.2)

	if _body_sp.hframes == 8 and _body_sp.vframes == 3:
		_body_sp.frame_coords = Vector2i(f_idx, row)

	_rig_root.position = Vector2(root_x, 0.0)
	_waist_pivot.position = Vector2(t_dx, -33.0 + t_dy)
	_waist_pivot.rotation = t_rot
	_back_waist_pivot.position = _waist_pivot.position
	_back_waist_pivot.rotation = t_rot
	_weapon_pivot.rotation = wpn_ang
	_offhand_sp.position.y = -7.0 + breath * 1.2
	if _acc_sp.visible:
		_acc_sp.rotation = sin(_time * 5.0) * 0.08


