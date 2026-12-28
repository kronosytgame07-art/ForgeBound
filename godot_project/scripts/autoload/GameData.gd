extends Node

# FORGEBOUND Official Palette
const PALETTE := {
	"charcoal": Color("#151419"),
	"steel": Color("#45434B"),
	"copper": Color("#A65E37"),
	"ember": Color("#F07832"),
	"blood": Color("#782E35"),
	"abyss": Color("#48335F"),
	"gold": Color("#C5A35C"),
	"ash": Color("#D4D0C8"),
}

const RARITY_INFO := {
	"common": {"label": "Commun", "color": Color("#B5B2BE"), "slot_tex": "res://assets/ui/slot_common.png", "mult": 1.0},
	"rare": {"label": "Rare", "color": Color("#CC7D4F"), "slot_tex": "res://assets/ui/slot_rare.png", "mult": 1.45},
	"epic": {"label": "Épique", "color": Color("#A478D4"), "slot_tex": "res://assets/ui/slot_epic.png", "mult": 2.15},
	"legendary": {"label": "Légendaire", "color": Color("#E5C982"), "slot_tex": "res://assets/ui/slot_legendary.png", "mult": 3.3},
	"mythic": {"label": "Mythique", "color": Color("#F07832"), "slot_tex": "res://assets/ui/slot_mythic.png", "mult": 4.8},
}

const EQUIPMENT_SLOTS := [
	"helmet",
	"pauldrons",
	"chestplate",
	"gloves",
	"belt",
	"greaves",
	"boots",
	"main_weapon",
	"offhand",
	"accessory",
]

const SLOT_LABELS := {
	"helmet": "Casque",
	"pauldrons": "Épaulières",
	"chestplate": "Plastron",
	"gloves": "Gants",
	"belt": "Ceinture",
	"greaves": "Jambières",
	"boots": "Bottes",
	"main_weapon": "Arme Principale",
	"offhand": "Arme Secondaire",
	"accessory": "Accessoire",
}

const ERAS := [
	{
		"id": 1,
		"name": "Les Terres Calcinées",
		"subtitle": "Ère I — Ruines & Volcans",
		"unlocked_in_slice": true,
		"accent": Color("#F07832"),
		"lore": "Sur les côtes pétrifiées des Dragons Anciens, les cendres brûlent encore. Les premiers Héritiers de la Forge y récoltent les braises primitives.",
		"resources": "Cendres Ardentes, Fer Calciné",
		"boss": "Ignis-Vael, Vestige du Dragon des Cendres",
	},
	{
		"id": 2,
		"name": "Le Royaume des Cendres",
		"subtitle": "Ère II — Cités Gothiques",
		"unlocked_in_slice": false,
		"accent": Color("#782E35"),
		"lore": "Forteresses déchues bâties sur des vertèbres titanesques, hantées par les chevaliers forgés dans le sang ancien.",
		"resources": "Acier Sanglant, Reliques Gothiques",
		"boss": "Seigneur Malakor le Parjure",
	},
	{
		"id": 3,
		"name": "Les Profondeurs Draconiques",
		"subtitle": "Ère III — Cavernes des Anciens",
		"unlocked_in_slice": false,
		"accent": Color("#A65E37"),
		"lore": "Gouffres abyssaux où reposent les cœurs pétrifiés des Dragons et les veines de métal vivant.",
		"resources": "Minerai d'Os Ancien, Braise Pure",
		"boss": "Vorthax, Gardien des Veines",
	},
	{
		"id": 4,
		"name": "L'Empire d'Obsidienne",
		"subtitle": "Ère IV — Machines & Magie Noire",
		"unlocked_in_slice": false,
		"accent": Color("#48335F"),
		"lore": "Citadelle monumentale d'obsidienne où d'anciens mages-forgerons asservirent les fragments d'âmes draconiques.",
		"resources": "Obsidienne Runique, Éclats Abyssaux",
		"boss": "L'Archiforgeron d'Obsidienne",
	},
	{
		"id": 5,
		"name": "Le Trône des Anciens",
		"subtitle": "Ère V — La Vérité sur l'Extinction",
		"unlocked_in_slice": false,
		"accent": Color("#C5A35C"),
		"lore": "Royaume oublié au-delà des nuages de suie, où dort le secret de la Première Extinction et la Forge Ultime.",
		"resources": "Or Primordial, Âme Draconique",
		"boss": "Aurelion-Noct, le Premier Dragon",
	},
]

const ERA1_ENEMIES := [
	{
		"id": "ash_ghoul",
		"name": "Goule des Cendres",
		"sprite": "res://assets/sprites/enemies/enemy_ash_ghoul.png",
		"frame_w": 72, "frame_h": 72,
		"hp": 95, "atk": 13, "gold": 18, "xp": 14, "embers": 2,
		"loco": "ground", "atk_type": "melee", "min_stage": 1, "is_boss": false,
	},
	{
		"id": "ember_hound",
		"name": "Molosse de Braise",
		"sprite": "res://assets/sprites/enemies/enemy_ember_hound.png",
		"frame_w": 72, "frame_h": 72,
		"hp": 125, "atk": 17, "gold": 24, "xp": 19, "embers": 3,
		"loco": "ground", "atk_type": "melee", "min_stage": 1, "is_boss": false,
	},
	{
		"id": "ash_archer",
		"name": "Archer des Cendres",
		"sprite": "res://assets/sprites/enemies/enemy_ash_archer.png",
		"frame_w": 72, "frame_h": 72,
		"hp": 110, "atk": 20, "gold": 27, "xp": 22, "embers": 3,
		"loco": "ground", "atk_type": "fire_arrow", "min_stage": 1, "is_boss": false,
	},
	{
		"id": "abyssal_raven",
		"name": "Corbeau du Néant",
		"sprite": "res://assets/sprites/enemies/enemy_abyssal_raven.png",
		"frame_w": 76, "frame_h": 76,
		"hp": 120, "atk": 21, "gold": 30, "xp": 24, "embers": 4,
		"loco": "air", "atk_type": "shadow_blade", "min_stage": 2, "is_boss": false,
	},
	{
		"id": "blood_cultist",
		"name": "Cultiste du Sang",
		"sprite": "res://assets/sprites/enemies/enemy_blood_cultist.png",
		"frame_w": 76, "frame_h": 76,
		"hp": 148, "atk": 24, "gold": 34, "xp": 28, "embers": 4,
		"loco": "ground", "atk_type": "blood_orb", "min_stage": 2, "is_boss": false,
	},
	{
		"id": "calcinated_knight",
		"name": "Chevalier Calciné",
		"sprite": "res://assets/sprites/enemies/enemy_calcinated_knight.png",
		"frame_w": 76, "frame_h": 76,
		"hp": 215, "atk": 25, "gold": 40, "xp": 33, "embers": 5,
		"loco": "ground", "atk_type": "melee", "min_stage": 2, "is_boss": false,
	},
	{
		"id": "cinder_wyvern",
		"name": "Wyverne de Cendre",
		"sprite": "res://assets/sprites/enemies/enemy_cinder_wyvern.png",
		"frame_w": 84, "frame_h": 84,
		"hp": 200, "atk": 28, "gold": 46, "xp": 38, "embers": 6,
		"loco": "air", "atk_type": "enemy_fireball", "min_stage": 3, "is_boss": false,
	},
	{
		"id": "ember_wraith",
		"name": "Spectre de Braise",
		"sprite": "res://assets/sprites/enemies/enemy_ember_wraith.png",
		"frame_w": 76, "frame_h": 76,
		"hp": 188, "atk": 31, "gold": 50, "xp": 41, "embers": 6,
		"loco": "air", "atk_type": "blood_orb", "min_stage": 3, "is_boss": false,
	},
	{
		"id": "fenrir_alpha",
		"name": "Fenrir Alpha des Cendres",
		"sprite": "res://assets/sprites/enemies/enemy_fenrir_alpha.png",
		"frame_w": 80, "frame_h": 80,
		"hp": 255, "atk": 34, "gold": 56, "xp": 46, "embers": 7,
		"loco": "ground", "atk_type": "melee", "min_stage": 4, "is_boss": false,
	},
	{
		"id": "slag_golem",
		"name": "Golem de Scories",
		"sprite": "res://assets/sprites/enemies/enemy_slag_golem.png",
		"frame_w": 88, "frame_h": 88,
		"hp": 330, "atk": 33, "gold": 62, "xp": 50, "embers": 8,
		"loco": "ground", "atk_type": "boulder", "min_stage": 4, "is_boss": false,
	},
	{
		"id": "blood_berserker",
		"name": "Berserker Sanglant",
		"sprite": "res://assets/sprites/enemies/enemy_blood_berserker.png",
		"frame_w": 84, "frame_h": 84,
		"hp": 315, "atk": 40, "gold": 72, "xp": 58, "embers": 9,
		"loco": "ground", "atk_type": "crimson_wave", "min_stage": 5, "is_boss": false,
	},
	{
		"id": "obsidian_sentinel",
		"name": "Sentinelle d'Obsidienne",
		"sprite": "res://assets/sprites/enemies/enemy_obsidian_sentinel.png",
		"frame_w": 84, "frame_h": 84,
		"hp": 390, "atk": 42, "gold": 84, "xp": 66, "embers": 10,
		"loco": "ground", "atk_type": "shadow_blade", "min_stage": 6, "is_boss": false,
	},
]

const STAGE_BOSSES := [
	{
		"id": "boss_pyroclast",
		"name": "Pyroclast, Titan de Scories",
		"sprite": "res://assets/sprites/enemies/boss_pyroclast.png",
		"frame_w": 124, "frame_h": 124,
		"hp": 760, "atk": 44, "gold": 220, "xp": 150, "embers": 28, "shards": 5,
		"loco": "ground", "atk_type": "boss_pyroclast", "is_boss": true,
	},
	{
		"id": "boss_malakor",
		"name": "Seigneur Malakor le Parjure",
		"sprite": "res://assets/sprites/enemies/boss_malakor.png",
		"frame_w": 124, "frame_h": 124,
		"hp": 920, "atk": 52, "gold": 270, "xp": 185, "embers": 34, "shards": 6,
		"loco": "ground", "atk_type": "boss_malakor", "is_boss": true,
	},
	{
		"id": "boss_vorthax",
		"name": "Vorthax, Archimage Abyssal",
		"sprite": "res://assets/sprites/enemies/boss_vorthax.png",
		"frame_w": 124, "frame_h": 124,
		"hp": 1040, "atk": 58, "gold": 320, "xp": 220, "embers": 40, "shards": 7,
		"loco": "air", "atk_type": "boss_vorthax", "is_boss": true,
	},
	{
		"id": "boss_ignis_remnant",
		"name": "Ignis-Vael, Vestige du Dragon",
		"sprite": "res://assets/sprites/enemies/boss_ignis_remnant.png",
		"frame_w": 136, "frame_h": 136,
		"hp": 1240, "atk": 64, "gold": 390, "xp": 265, "embers": 48, "shards": 9,
		"loco": "air", "atk_type": "boss_dragon", "is_boss": true,
	},
]

const ERA1_BOSS := STAGE_BOSSES[3]

const SLOT_CATALOG := {
	"helmet": [
		{"tier": 1, "spriteId": "helmet_ash_hood", "name": "Capuche de Cendre"},
		{"tier": 2, "spriteId": "helmet_steel_helm", "name": "Heaume d'Acier Forgé"},
		{"tier": 3, "spriteId": "helmet_copper_horned", "name": "Casque Cornu de Cuivre"},
		{"tier": 4, "spriteId": "helmet_obsidian_crown", "name": "Couronne d'Obsidienne"},
		{"tier": 5, "spriteId": "helmet_ancient_dragon", "name": "Heaume du Dragon Ancien"},
	],
	"pauldrons": [
		{"tier": 1, "spriteId": "pauldrons_iron_plates", "name": "Épaulières de Fer Brut"},
		{"tier": 2, "spriteId": "pauldrons_copper_mantle", "name": "Mantelet de Cuivre Ancien"},
		{"tier": 3, "spriteId": "pauldrons_blood_spikes", "name": "Spallières de Sang"},
		{"tier": 4, "spriteId": "pauldrons_abyssal_guard", "name": "Garde Abyssale"},
		{"tier": 5, "spriteId": "pauldrons_draconic_wings", "name": "Épaulières des Écailles Anciennes"},
	],
	"chestplate": [
		{"tier": 1, "spriteId": "chest_forger_tunic", "name": "Tunique de Forgeron"},
		{"tier": 2, "spriteId": "chest_steel_cuirass", "name": "Cuirasse d'Acier Cendré"},
		{"tier": 3, "spriteId": "chest_crimson_plate", "name": "Plastron Rouge Sang"},
		{"tier": 4, "spriteId": "chest_obsidian_mail", "name": "Armure d'Obsidienne"},
		{"tier": 5, "spriteId": "chest_dragonheart_plate", "name": "Cuirasse Cœur-de-Dragon"},
	],
	"gloves": [
		{"tier": 1, "spriteId": "gloves_leather_wraps", "name": "Gants de Suie"},
		{"tier": 2, "spriteId": "gloves_iron_gauntlets", "name": "Gantelets d'Acier"},
		{"tier": 3, "spriteId": "gloves_copper_claws", "name": "Gantelets de Cuivre Ardent"},
		{"tier": 4, "spriteId": "gloves_abyssal_grasp", "name": "Poigne Abyssale"},
		{"tier": 5, "spriteId": "gloves_ember_sovereign", "name": "Gantelets du Souverain"},
	],
	"belt": [
		{"tier": 1, "spriteId": "belt_forger_strap", "name": "Sangle de Forgeron"},
		{"tier": 2, "spriteId": "belt_steel_chain", "name": "Ceinture d'Acier"},
		{"tier": 3, "spriteId": "belt_copper_rune", "name": "Ceinturon Runique"},
		{"tier": 4, "spriteId": "belt_blood_sigil", "name": "Ceinture du Sceau Sanglant"},
		{"tier": 5, "spriteId": "belt_ancient_scale", "name": "Ceinture des Anciens"},
	],
	"greaves": [
		{"tier": 1, "spriteId": "greaves_ash_cloth", "name": "Jambières de Cendre"},
		{"tier": 2, "spriteId": "greaves_steel_plates", "name": "Cuissards d'Acier"},
		{"tier": 3, "spriteId": "greaves_copper_guard", "name": "Jambières de Cuivre"},
		{"tier": 4, "spriteId": "greaves_obsidian_stride", "name": "Jambières d'Obsidienne"},
		{"tier": 5, "spriteId": "greaves_dragon_bone", "name": "Jambières en Os de Dragon"},
	],
	"boots": [
		{"tier": 1, "spriteId": "boots_soot", "name": "Bottes de Suie"},
		{"tier": 2, "spriteId": "boots_iron_sabatons", "name": "Solerets de Fer"},
		{"tier": 3, "spriteId": "boots_ember_tread", "name": "Bottes Marche-Braise"},
		{"tier": 4, "spriteId": "boots_abyssal_greaves", "name": "Solerets Abyssaux"},
		{"tier": 5, "spriteId": "boots_ash_king", "name": "Bottes du Roi des Cendres"},
	],
	"main_weapon": [
		{"tier": 1, "spriteId": "weapon_iron_blade", "name": "Épée de Fer Calciné"},
		{"tier": 2, "spriteId": "weapon_copper_hammer", "name": "Marteau de Cuivre Ancien"},
		{"tier": 3, "spriteId": "weapon_blood_axe", "name": "Hache Rouge Sang"},
		{"tier": 4, "spriteId": "weapon_obsidian_blade", "name": "Lame d'Obsidienne"},
		{"tier": 5, "spriteId": "weapon_dragon_cleaver", "name": "Fendoir des Anciens"},
	],
	"offhand": [
		{"tier": 1, "spriteId": "offhand_iron_buckler", "name": "Pavois de Fer"},
		{"tier": 2, "spriteId": "offhand_copper_shield", "name": "Écu Runique de Cuivre"},
		{"tier": 3, "spriteId": "offhand_ember_dagger", "name": "Dague de Braise"},
		{"tier": 4, "spriteId": "offhand_abyssal_tome", "name": "Grimoire Abyssal"},
		{"tier": 5, "spriteId": "offhand_draconic_aegis", "name": "Égide Draconique"},
	],
	"accessory": [
		{"tier": 1, "spriteId": "acc_ash_cloak", "name": "Cape de Cendre"},
		{"tier": 2, "spriteId": "acc_ember_pendant", "name": "Éclat de Braise"},
		{"tier": 3, "spriteId": "acc_rune_halo", "name": "Halo de Runes Anciennes"},
		{"tier": 4, "spriteId": "acc_soul_chains", "name": "Chaînes d'Âmes"},
		{"tier": 5, "spriteId": "acc_draconic_wings", "name": "Ailes de Braise Draconique"},
	],
}

const FAMILIAR_META := {
	"ember_dragon": {
		"title": "Dragonnet de Braise",
		"evo_names": ["Dragonnet de Braise", "Drake des Cendres", "Wyrm de l'Extinction"],
		"desc": "Crache des étincelles primitives qui embrasent les armures ennemies.",
		"unlock_shards": 0,
	},
	"spectral_raven": {
		"title": "Corbeau Spectral",
		"evo_names": ["Corbeau Spectral", "Augure Abyssal", "Souverain des Ombres"],
		"desc": "Révèle les failles des monstres (+Critique élevé).",
		"unlock_shards": 10,
	},
	"ash_wolf": {
		"title": "Loup des Cendres",
		"evo_names": ["Loup des Cendres", "Traqueur de Suie", "Fenrir Calciné"],
		"desc": "Féroce chasseur des terres volcaniques (+ATQ massive).",
		"unlock_shards": 16,
	},
	"obsidian_golem": {
		"title": "Golem d'Obsidienne",
		"evo_names": ["Golem d'Obsidienne", "Sentinelle Runique", "Colosse Draconique"],
		"desc": "Forteresse vivante gravée de runes anciennes (+DEF & PV).",
		"unlock_shards": 22,
	},
	"ember_spirit": {
		"title": "Esprit de Braise",
		"evo_names": ["Esprit de Braise", "Phénix de Cendre", "Âme Draconique Pure"],
		"desc": "Fragment éveillé d'un Dragon Ancien (+ATQ & +Critique).",
		"unlock_shards": 30,
	},
	"basalt_basilisk": {
		"title": "Basilic de Basalte",
		"evo_names": ["Basilic de Basalte", "Hydre de Scories", "Léviathan Calciné"],
		"desc": "Reptile volcanique crachant des globes de venin brûlant en zone.",
		"unlock_shards": 18,
	},
	"iron_griffin": {
		"title": "Griffon de Fer",
		"evo_names": ["Griffon de Fer", "Griffon des Cendres", "Souverain Griffon d'Or"],
		"desc": "Rapace cuirassé qui projette des volées de plumes d'acier acérées.",
		"unlock_shards": 24,
	},
	"cinder_stag": {
		"title": "Faon des Cendres",
		"evo_names": ["Faon des Cendres", "Cerf de Braise", "Monarque des Cendres"],
		"desc": "Esprit forestier calciné chargeant les ennemis de ses bois enflammés.",
		"unlock_shards": 20,
	},
	"abyssal_owl": {
		"title": "Chouette des Cendres",
		"evo_names": ["Chouette des Cendres", "Hibou de l'Abîme", "Oracle de l'Extinction"],
		"desc": "Gardienne nocturne lançant des éclairs runiques de haute précision.",
		"unlock_shards": 26,
	},
}

const FAMILIAR_SLOT_LEVELS := [1, 8, 24]

const EGG_TIERS := {
	1: {"name": "Œuf Commun", "rarity": "common", "duration_sec": 7200},
	2: {"name": "Œuf Rare", "rarity": "rare", "duration_sec": 18000},
	3: {"name": "Œuf Épique", "rarity": "epic", "duration_sec": 43200},
	4: {"name": "Œuf Légendaire", "rarity": "legendary", "duration_sec": 86400},
}

const TECH_TREE := [
	{
		"id": "furnace_heat",
		"name": "Chaleur du Fourneau",
		"desc": "+1.5% chance Épique/Légendaire par rang à la Forge.",
		"max_level": 10,
		"base_cost_gold": 80,
		"base_cost_embers": 12,
		"base_dur": 120,
		"branch": "Forge",
	},
	{
		"id": "draconic_temper",
		"name": "Trempe Draconique",
		"desc": "+10% PV Max et +7% DEF par rang.",
		"max_level": 10,
		"base_cost_gold": 90,
		"base_cost_embers": 14,
		"base_dur": 1800,
		"branch": "Armure",
	},
	{
		"id": "obsidian_edge",
		"name": "Tranchant d'Obsidienne",
		"desc": "+8% ATQ totale de toutes les armes par rang.",
		"max_level": 10,
		"base_cost_gold": 95,
		"base_cost_embers": 15,
		"base_dur": 600,
		"branch": "Combat",
	},
	{
		"id": "blood_precision",
		"name": "Précision Sanglante",
		"desc": "+2.5% Chance de Coup Critique par rang.",
		"max_level": 8,
		"base_cost_gold": 110,
		"base_cost_embers": 18,
		"base_dur": 2400,
		"branch": "Combat",
	},
	{
		"id": "ash_harvest",
		"name": "Récolte de Cendres",
		"desc": "+14% Or et Braises obtenus au combat par rang.",
		"max_level": 10,
		"base_cost_gold": 75,
		"base_cost_embers": 10,
		"base_dur": 600,
		"branch": "Idle",
	},
	{
		"id": "offline_echo",
		"name": "Écho Hors-Ligne",
		"desc": "+15% Récompenses Hors-Ligne par rang (jusqu'à 12h).",
		"max_level": 8,
		"base_cost_gold": 100,
		"base_cost_embers": 16,
		"base_dur": 1800,
		"branch": "Idle",
	},
	{
		"id": "familiar_bond",
		"name": "Lien Draconique",
		"desc": "+12% Puissance des Familiers équipés par rang.",
		"max_level": 8,
		"base_cost_gold": 120,
		"base_cost_embers": 20,
		"base_dur": 900,
		"branch": "Âme",
	},
	{
		"id": "ancient_runes",
		"name": "Runes de l'Extinction",
		"desc": "+6% ATQ et +6% PV globaux par rang.",
		"max_level": 10,
		"base_cost_gold": 150,
		"base_cost_embers": 26,
		"base_dur": 3600,
		"branch": "Âme",
	},
]

func get_item_icon_path(sprite_id: String) -> String:
	return "res://assets/sprites/icons/items/%s.png" % sprite_id

# Resolve equipment through the official item-icon directory. Old cloud saves
# with an unknown spriteId fall back to the catalog entry for their slot and tier.
func get_item_icon_path_for_item(item: Dictionary) -> String:
	var sprite_id := str(item.get("spriteId", ""))
	var direct_path := get_item_icon_path(sprite_id)
	if not sprite_id.is_empty() and ResourceLoader.exists(direct_path):
		return direct_path
	var slot := str(item.get("slot", ""))
	var catalog: Array = SLOT_CATALOG.get(slot, [])
	if catalog.is_empty():
		return get_item_icon_path("weapon_iron_blade")
	var tier := clampi(int(item.get("tier", 1)), 1, catalog.size())
	var fallback_id := str(catalog[tier - 1].get("spriteId", catalog[0].get("spriteId", "weapon_iron_blade")))
	var fallback_path := get_item_icon_path(fallback_id)
	return fallback_path if ResourceLoader.exists(fallback_path) else get_item_icon_path(str(catalog[0].get("spriteId", "weapon_iron_blade")))

func get_familiar_sheet_path(species: String, evo: int) -> String:
	var clamped_evo := clampi(evo, 1, 3)
	return "res://assets/sprites/familiars/fam_%s_e%d.png" % [species, clamped_evo]
