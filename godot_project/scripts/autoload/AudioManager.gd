extends Node

var _bgm_player: AudioStreamPlayer
var _sfx_players: Array[AudioStreamPlayer] = []
var _current_bgm: String = ""
var muted: bool = false

const BGM_TRACKS := {
	"era1": "res://assets/audio/bgm_era1_calcinated.wav",
	"forge": "res://assets/audio/bgm_forge_sanctum.wav",
	"boss": "res://assets/audio/bgm_boss_ignis.wav",
}

const SFX_TRACKS := {
	"anvil_hit": "res://assets/audio/sfx_anvil_hit.wav",
	"forge_legendary": "res://assets/audio/sfx_forge_legendary.wav",
	"sword_slash": "res://assets/audio/sfx_sword_slash.wav",
	"crit_hit": "res://assets/audio/sfx_crit_hit.wav",
	"enemy_die": "res://assets/audio/sfx_enemy_die.wav",
	"boss_roar": "res://assets/audio/sfx_boss_roar.wav",
	"ui_click": "res://assets/audio/sfx_ui_click.wav",
	"level_up": "res://assets/audio/sfx_level_up.wav",
}

func _ready() -> void:
	_bgm_player = AudioStreamPlayer.new()
	_bgm_player.volume_db = -8.0
	add_child(_bgm_player)
	for i in range(6):
		var p := AudioStreamPlayer.new()
		p.volume_db = -5.0
		add_child(p)
		_sfx_players.append(p)

func play_bgm(track_key: String) -> void:
	if track_key == _current_bgm and _bgm_player.playing:
		return
	if not BGM_TRACKS.has(track_key):
		return
	var stream := load(BGM_TRACKS[track_key])
	if stream == null:
		return
	if stream is AudioStreamWAV:
		stream.loop_mode = AudioStreamWAV.LOOP_FORWARD
		stream.loop_begin = 0
		stream.loop_end = int(stream.get_length() * stream.mix_rate)
	_current_bgm = track_key
	_bgm_player.stream = stream
	_bgm_player.volume_db = -80.0 if muted else -9.0
	_bgm_player.play()

func play_sfx(sfx_key: String, pitch_jitter: float = 0.06) -> void:
	if muted or not SFX_TRACKS.has(sfx_key):
		return
	var stream := load(SFX_TRACKS[sfx_key])
	if stream == null:
		return
	for p in _sfx_players:
		if not p.playing:
			p.stream = stream
			p.pitch_scale = 1.0 + randf_range(-pitch_jitter, pitch_jitter)
			p.volume_db = -4.0
			p.play()
			return
	# Steal oldest player if pool full
	var first := _sfx_players[0]
	first.stream = stream
	first.pitch_scale = 1.0
	first.play()

func toggle_mute() -> bool:
	muted = not muted
	_bgm_player.volume_db = -80.0 if muted else -9.0
	return muted
