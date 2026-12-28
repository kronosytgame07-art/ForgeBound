import fs from 'node:fs';
import path from 'node:path';
import { DatabaseSync } from 'node:sqlite';
import { CONFIG } from './config.js';

export function createDefaultSave(username) {
  return {
    version: 1,
    heroName: username,
    level: 1,
    xp: 0,
    gold: 180,
    embers: 45,
    dragonShards: 12,
    honor: 0,
    era: 1,
    stage: 1,
    wave: 1,
    maxEra: 1,
    maxStage: 1,
    forgeLevel: 1,
    forgeXp: 0,
    anvilCharges: 15,
    equipped: {
      helmet: {
        id: 'eq_starter_helmet',
        slot: 'helmet',
        tier: 1,
        rarity: 'common',
        name: 'Capuche de Cendre',
        spriteId: 'helmet_ash_hood',
        level: 1,
        evolution: 0,
        stats: { hp: 35, def: 6, atk: 0, crit: 0.01 },
      },
      pauldrons: null,
      chestplate: {
        id: 'eq_starter_chest',
        slot: 'chestplate',
        tier: 1,
        rarity: 'common',
        name: 'Tunique de Forgeron',
        spriteId: 'chest_forger_tunic',
        level: 1,
        evolution: 0,
        stats: { hp: 65, def: 10, atk: 2, crit: 0 },
      },
      gloves: null,
      belt: null,
      greaves: null,
      boots: {
        id: 'eq_starter_boots',
        slot: 'boots',
        tier: 1,
        rarity: 'common',
        name: 'Bottes de Suie',
        spriteId: 'boots_soot',
        level: 1,
        evolution: 0,
        stats: { hp: 20, def: 4, atk: 0, crit: 0 },
      },
      main_weapon: {
        id: 'eq_starter_weapon',
        slot: 'main_weapon',
        tier: 1,
        rarity: 'common',
        name: 'Épée de Fer Calciné',
        spriteId: 'weapon_iron_blade',
        level: 1,
        evolution: 0,
        stats: { hp: 0, def: 0, atk: 18, crit: 0.04 },
      },
      offhand: null,
      accessory: null,
    },
    inventory: [],
    familiars: [
      {
        id: 'fam_ember_whelp',
        species: 'ember_dragon',
        name: 'Dragonnet de Braise',
        level: 1,
        evolution: 1,
        unlocked: true,
        equipped: true,
        bonusAtkPct: 0.08,
        bonusCrit: 0.02,
      },
      {
        id: 'fam_spectral_raven',
        species: 'spectral_raven',
        name: 'Corbeau Spectral',
        level: 1,
        evolution: 1,
        unlocked: false,
        equipped: false,
        bonusAtkPct: 0.05,
        bonusCrit: 0.06,
      },
      {
        id: 'fam_ash_wolf',
        species: 'ash_wolf',
        name: 'Loup des Cendres',
        level: 1,
        evolution: 1,
        unlocked: false,
        equipped: false,
        bonusAtkPct: 0.12,
        bonusCrit: 0.03,
      },
      {
        id: 'fam_obsidian_golem',
        species: 'obsidian_golem',
        name: "Golem d'Obsidienne",
        level: 1,
        evolution: 1,
        unlocked: false,
        equipped: false,
        bonusAtkPct: 0.06,
        bonusCrit: 0.01,
      },
      {
        id: 'fam_ember_spirit',
        species: 'ember_spirit',
        name: 'Esprit de Braise',
        level: 1,
        evolution: 1,
        unlocked: false,
        equipped: false,
        bonusAtkPct: 0.1,
        bonusCrit: 0.05,
      },
      {
        id: 'fam_basalt_basilisk',
        species: 'basalt_basilisk',
        name: 'Basilic de Basalte',
        level: 1,
        evolution: 1,
        unlocked: false,
        equipped: false,
        bonusAtkPct: 0.11,
        bonusCrit: 0.03,
      },
      {
        id: 'fam_iron_griffin',
        species: 'iron_griffin',
        name: 'Griffon de Fer',
        level: 1,
        evolution: 1,
        unlocked: false,
        equipped: false,
        bonusAtkPct: 0.09,
        bonusCrit: 0.06,
      },
      {
        id: 'fam_cinder_stag',
        species: 'cinder_stag',
        name: 'Faon des Cendres',
        level: 1,
        evolution: 1,
        unlocked: false,
        equipped: false,
        bonusAtkPct: 0.1,
        bonusCrit: 0.04,
      },
      {
        id: 'fam_abyssal_owl',
        species: 'abyssal_owl',
        name: 'Chouette des Cendres',
        level: 1,
        evolution: 1,
        unlocked: false,
        equipped: false,
        bonusAtkPct: 0.07,
        bonusCrit: 0.08,
      },
    ],
    tech: {
      furnace_heat: 0,
      draconic_temper: 0,
      ash_harvest: 0,
      obsidian_edge: 0,
      offline_echo: 0,
      familiar_bond: 0,
      blood_precision: 0,
      ancient_runes: 0,
    },
    codex: [
      'helmet_ash_hood',
      'chest_forger_tunic',
      'boots_soot',
      'weapon_iron_blade',
      'ember_dragon',
    ],
  };
}

export function initDatabase(dbPath = CONFIG.dbPath) {
  fs.mkdirSync(path.dirname(dbPath), { recursive: true });
  const db = new DatabaseSync(dbPath);
  db.exec('PRAGMA journal_mode = WAL;');
  db.exec('PRAGMA foreign_keys = ON;');

  db.exec(`
    CREATE TABLE IF NOT EXISTS users (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      username TEXT UNIQUE NOT NULL,
      email TEXT UNIQUE,
      password_hash TEXT,
      is_guest INTEGER NOT NULL DEFAULT 0,
      is_bot INTEGER NOT NULL DEFAULT 0,
      clan_id INTEGER,
      elo INTEGER NOT NULL DEFAULT 1000,
      pvp_wins INTEGER NOT NULL DEFAULT 0,
      pvp_losses INTEGER NOT NULL DEFAULT 0,
      power_score INTEGER NOT NULL DEFAULT 120,
      created_at INTEGER NOT NULL,
      last_seen_at INTEGER NOT NULL
    );

    CREATE TABLE IF NOT EXISTS profiles (
      user_id INTEGER PRIMARY KEY,
      avatar_id TEXT NOT NULL DEFAULT 'avatar_ash_knight',
      frame_id TEXT NOT NULL DEFAULT 'frame_iron',
      banner_id TEXT NOT NULL DEFAULT 'banner_ashes',
      title TEXT NOT NULL DEFAULT 'Héritier des Cendres',
      bio TEXT NOT NULL DEFAULT '',
      updated_at INTEGER NOT NULL,
      FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
    );

    CREATE TABLE IF NOT EXISTS saves (
      user_id INTEGER PRIMARY KEY,
      revision INTEGER NOT NULL DEFAULT 1,
      state_json TEXT NOT NULL,
      updated_at INTEGER NOT NULL,
      FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
    );

    CREATE TABLE IF NOT EXISTS clans (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      name TEXT UNIQUE NOT NULL,
      tag TEXT UNIQUE NOT NULL,
      motto TEXT NOT NULL DEFAULT '',
      emblem_id TEXT NOT NULL DEFAULT 'emblem_anvil',
      leader_user_id INTEGER,
      level INTEGER NOT NULL DEFAULT 1,
      raid_boss_name TEXT NOT NULL DEFAULT 'Pyroclaste, Cœur de Scorie',
      raid_boss_hp INTEGER NOT NULL DEFAULT 50000,
      raid_boss_max_hp INTEGER NOT NULL DEFAULT 50000,
      created_at INTEGER NOT NULL
    );

    CREATE TABLE IF NOT EXISTS clan_messages (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      clan_id INTEGER NOT NULL,
      user_id INTEGER,
      username TEXT NOT NULL,
      message TEXT NOT NULL,
      created_at INTEGER NOT NULL,
      FOREIGN KEY (clan_id) REFERENCES clans(id) ON DELETE CASCADE
    );

    CREATE TABLE IF NOT EXISTS pvp_matches (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      attacker_id INTEGER NOT NULL,
      defender_id INTEGER NOT NULL,
      winner_id INTEGER NOT NULL,
      attacker_elo_delta INTEGER NOT NULL,
      defender_elo_delta INTEGER NOT NULL,
      log_json TEXT NOT NULL,
      created_at INTEGER NOT NULL
    );
  `);

  seedWorldIfEmpty(db);
  return db;
}

function seedWorldIfEmpty(db) {
  const countRow = db.prepare('SELECT COUNT(*) AS c FROM users').get();
  if (countRow.c > 0) return;

  const now = Math.floor(Date.now() / 1000);
  const seedClans = [
    {
      name: "L'Ordre de l'Enclume",
      tag: 'ENCL',
      motto: 'Forgés dans les cendres des Dragons Anciens.',
      emblem: 'emblem_anvil',
      level: 4,
    },
    {
      name: 'Veilleurs des Cendres',
      tag: 'CEND',
      motto: 'Nul feu ne s’éteint sous notre garde.',
      emblem: 'emblem_dragon',
      level: 3,
    },
    {
      name: "Légion d'Obsidienne",
      tag: 'OBSI',
      motto: 'Du sang draconique naît l’acier éternel.',
      emblem: 'emblem_obsidian',
      level: 5,
    },
  ];

  const insertClan = db.prepare(
    `INSERT INTO clans (name, tag, motto, emblem_id, level, raid_boss_hp, raid_boss_max_hp, created_at)
     VALUES (?, ?, ?, ?, ?, ?, ?, ?)`
  );
  const clanIds = seedClans.map((c) => {
    const maxHp = 40000 + c.level * 15000;
    const res = insertClan.run(c.name, c.tag, c.motto, c.emblem, c.level, Math.floor(maxHp * 0.72), maxHp, now);
    return Number(res.lastInsertRowid);
  });

  const seedRivals = [
    { name: 'Kaelen le Cendré', elo: 940, power: 165, stage: 2, clanIdx: 0, tier: 1, rarity: 'common' },
    { name: 'Morvath la Braise', elo: 1015, power: 260, stage: 4, clanIdx: 1, tier: 2, rarity: 'rare' },
    { name: 'Sera d’Acier Noir', elo: 1090, power: 420, stage: 6, clanIdx: 0, tier: 2, rarity: 'rare' },
    { name: 'Vaelor le Marteau', elo: 1180, power: 680, stage: 8, clanIdx: 2, tier: 3, rarity: 'epic' },
    { name: 'Nyxis d’Obsidienne', elo: 1295, power: 1120, stage: 10, clanIdx: 2, tier: 4, rarity: 'epic' },
    { name: 'Aldric, Héritier Ancien', elo: 1460, power: 1950, stage: 10, clanIdx: 1, tier: 5, rarity: 'legendary' },
  ];

  const insertUser = db.prepare(
    `INSERT INTO users (username, is_guest, is_bot, clan_id, elo, pvp_wins, pvp_losses, power_score, created_at, last_seen_at)
     VALUES (?, 0, 1, ?, ?, ?, ?, ?, ?, ?)`
  );
  const insertSave = db.prepare(
    `INSERT INTO saves (user_id, revision, state_json, updated_at) VALUES (?, 1, ?, ?)`
  );
  const insertMsg = db.prepare(
    `INSERT INTO clan_messages (clan_id, user_id, username, message, created_at) VALUES (?, ?, ?, ?, ?)`
  );

  for (const r of seedRivals) {
    const clanId = clanIds[r.clanIdx];
    const wins = Math.max(2, Math.floor((r.elo - 850) / 25));
    const losses = Math.max(1, Math.floor(wins * 0.45));
    const uRes = insertUser.run(r.name, clanId, r.elo, wins, losses, r.power, now - 86400, now - 300);
    const uid = Number(uRes.lastInsertRowid);

    const save = createDefaultSave(r.name);
    save.level = r.stage * 3;
    save.stage = r.stage;
    save.maxStage = r.stage;
    save.forgeLevel = r.tier * 2;
    save.equipped.main_weapon = {
      id: `bot_wpn_${uid}`,
      slot: 'main_weapon',
      tier: r.tier,
      rarity: r.rarity,
      name: r.tier >= 5 ? 'Fendoir des Anciens' : r.tier >= 3 ? "Lame d'Obsidienne" : 'Hache de Cuivre Ancien',
      spriteId: r.tier >= 5 ? 'weapon_dragon_cleaver' : r.tier >= 3 ? 'weapon_obsidian_blade' : 'weapon_copper_hammer',
      level: r.stage * 2,
      evolution: Math.min(3, r.tier - 1),
      stats: { hp: 20 * r.tier, def: 8 * r.tier, atk: Math.floor(r.power * 0.35), crit: 0.05 + r.tier * 0.03 },
    };
    save.equipped.chestplate.stats = {
      hp: Math.floor(r.power * 1.8),
      def: Math.floor(r.power * 0.22),
      atk: Math.floor(r.power * 0.08),
      crit: 0.02,
    };
    insertSave.run(uid, JSON.stringify(save), now);
    insertMsg.run(clanId, uid, r.name, `Que les flammes de la Forge guident ${seedClans[r.clanIdx].name} !`, now - 600);
  }
}
