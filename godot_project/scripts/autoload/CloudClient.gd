extends Node

signal auth_completed(success: bool, data: Dictionary)
signal cloud_save_loaded(success: bool, data: Dictionary)
signal cloud_save_pushed(success: bool, data: Dictionary)
signal offline_claimed(success: bool, data: Dictionary)
signal server_forge_completed(success: bool, data: Dictionary)
signal clans_listed(success: bool, data: Dictionary)
signal my_clan_loaded(success: bool, data: Dictionary)
signal clan_action_completed(action: String, success: bool, data: Dictionary)
signal pvp_matchmake_loaded(success: bool, data: Dictionary)
signal pvp_fight_completed(success: bool, data: Dictionary)
signal pvp_leaderboard_loaded(success: bool, data: Dictionary)
signal connection_status_changed(connected: bool, status_text: String)

const SESSION_FILE := "user://cloud_session.json"

var server_url: String = "http://127.0.0.1:8787"
var token: String = ""
var user_profile: Dictionary = {}
var is_connected: bool = false

func _ready() -> void:
	_load_session()

func _load_session() -> void:
	if not FileAccess.file_exists(SESSION_FILE):
		return
	var f := FileAccess.open(SESSION_FILE, FileAccess.READ)
	if f == null:
		return
	var parsed = JSON.parse_string(f.get_as_text())
	if typeof(parsed) == TYPE_DICTIONARY:
		server_url = str(parsed.get("server_url", server_url))
		token = str(parsed.get("token", ""))
		user_profile = parsed.get("user", {})

func save_session() -> void:
	var f := FileAccess.open(SESSION_FILE, FileAccess.WRITE)
	if f == null:
		return
	f.store_string(JSON.stringify({
		"server_url": server_url,
		"token": token,
		"user": user_profile,
	}))

func logout() -> void:
	token = ""
	user_profile = {}
	is_connected = false
	save_session()
	connection_status_changed.emit(false, "Hors ligne (Local)")

func _request(method: int, endpoint: String, body: Variant, callback: Callable) -> void:
	var req := HTTPRequest.new()
	req.timeout = 8.0
	add_child(req)
	var headers := PackedStringArray(["Content-Type: application/json"])
	if token != "":
		headers.append("Authorization: Bearer " + token)
	var payload := ""
	if body != null:
		payload = JSON.stringify(body)

	req.request_completed.connect(func(result: int, response_code: int, _resp_headers: PackedStringArray, resp_body: PackedByteArray):
		req.queue_free()
		var text := resp_body.get_string_from_utf8()
		var data: Dictionary = {}
		if text != "":
			var parsed = JSON.parse_string(text)
			if typeof(parsed) == TYPE_DICTIONARY:
				data = parsed
		var ok := (result == HTTPRequest.RESULT_SUCCESS and response_code >= 200 and response_code < 300)
		if result != HTTPRequest.RESULT_SUCCESS:
			is_connected = false
			data["error"] = "Serveur Cloud injoignable (%s)" % server_url
			connection_status_changed.emit(false, "Mode Local")
		elif ok:
			is_connected = true
			connection_status_changed.emit(true, "Cloud Connecté")
		callback.call(ok, data)
	)

	var url := server_url.trim_suffix("/") + endpoint
	var err := req.request(url, headers, method, payload)
	if err != OK:
		req.queue_free()
		is_connected = false
		connection_status_changed.emit(false, "Mode Local")
		callback.call(false, {"error": "Impossible de lancer la requête réseau."})

func auth_guest(preferred_name: String = "") -> void:
	_request(HTTPClient.METHOD_POST, "/api/auth/guest", {"username": preferred_name}, func(ok: bool, data: Dictionary):
		if ok:
			token = str(data.get("token", ""))
			user_profile = data.get("user", {})
			save_session()
		auth_completed.emit(ok, data)
	)

func auth_register(username: String, password: String, email: String = "") -> void:
	_request(HTTPClient.METHOD_POST, "/api/auth/register", {
		"username": username,
		"password": password,
		"email": email,
	}, func(ok: bool, data: Dictionary):
		if ok:
			token = str(data.get("token", ""))
			user_profile = data.get("user", {})
			save_session()
		auth_completed.emit(ok, data)
	)

func auth_login(username: String, password: String) -> void:
	_request(HTTPClient.METHOD_POST, "/api/auth/login", {
		"username": username,
		"password": password,
	}, func(ok: bool, data: Dictionary):
		if ok:
			token = str(data.get("token", ""))
			user_profile = data.get("user", {})
			save_session()
		auth_completed.emit(ok, data)
	)

func fetch_save() -> void:
	if token == "":
		cloud_save_loaded.emit(false, {"error": "Non connecté."})
		return
	_request(HTTPClient.METHOD_GET, "/api/save", null, func(ok: bool, data: Dictionary):
		if ok and data.has("user"):
			user_profile = data["user"]
			save_session()
		cloud_save_loaded.emit(ok, data)
	)

func push_save(state_dict: Dictionary) -> void:
	if token == "":
		return
	_request(HTTPClient.METHOD_PUT, "/api/save", {"state": state_dict}, func(ok: bool, data: Dictionary):
		cloud_save_pushed.emit(ok, data)
	)

func claim_offline() -> void:
	if token == "":
		return
	_request(HTTPClient.METHOD_POST, "/api/save/claim-offline", {}, func(ok: bool, data: Dictionary):
		offline_claimed.emit(ok, data)
	)

func forge_craft_server(slot: String = "") -> void:
	if token == "":
		server_forge_completed.emit(false, {"error": "Non connecté."})
		return
	var body := {}
	if slot != "":
		body["slot"] = slot
	_request(HTTPClient.METHOD_POST, "/api/forge/craft", body, func(ok: bool, data: Dictionary):
		server_forge_completed.emit(ok, data)
	)

func list_clans() -> void:
	_request(HTTPClient.METHOD_GET, "/api/clans", null, func(ok: bool, data: Dictionary):
		clans_listed.emit(ok, data)
	)

func get_my_clan() -> void:
	_request(HTTPClient.METHOD_GET, "/api/clans/my", null, func(ok: bool, data: Dictionary):
		my_clan_loaded.emit(ok, data)
	)

func create_clan(clan_name: String, tag: String, motto: String, emblem_id: String = "emblem_anvil") -> void:
	_request(HTTPClient.METHOD_POST, "/api/clans", {
		"name": clan_name,
		"tag": tag,
		"motto": motto,
		"emblemId": emblem_id,
	}, func(ok: bool, data: Dictionary):
		clan_action_completed.emit("create", ok, data)
	)

func join_clan(clan_id: int) -> void:
	_request(HTTPClient.METHOD_POST, "/api/clans/%d/join" % clan_id, {}, func(ok: bool, data: Dictionary):
		clan_action_completed.emit("join", ok, data)
	)

func leave_clan() -> void:
	_request(HTTPClient.METHOD_POST, "/api/clans/leave", {}, func(ok: bool, data: Dictionary):
		clan_action_completed.emit("leave", ok, data)
	)

func send_clan_chat(message: String) -> void:
	_request(HTTPClient.METHOD_POST, "/api/clans/my/chat", {"message": message}, func(ok: bool, data: Dictionary):
		clan_action_completed.emit("chat", ok, data)
	)

func clan_raid_strike() -> void:
	_request(HTTPClient.METHOD_POST, "/api/clans/my/raid", {}, func(ok: bool, data: Dictionary):
		clan_action_completed.emit("raid", ok, data)
	)

func get_pvp_matchmake() -> void:
	_request(HTTPClient.METHOD_GET, "/api/pvp/matchmake", null, func(ok: bool, data: Dictionary):
		pvp_matchmake_loaded.emit(ok, data)
	)

func pvp_fight(defender_id: int) -> void:
	_request(HTTPClient.METHOD_POST, "/api/pvp/fight", {"defenderId": defender_id}, func(ok: bool, data: Dictionary):
		pvp_fight_completed.emit(ok, data)
	)

func get_pvp_leaderboard() -> void:
	_request(HTTPClient.METHOD_GET, "/api/pvp/leaderboard", null, func(ok: bool, data: Dictionary):
		pvp_leaderboard_loaded.emit(ok, data)
	)
