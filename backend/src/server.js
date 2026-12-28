import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import http from 'node:http';
import crypto from 'node:crypto';
import { CONFIG } from './config.js';
import { initDatabase, createDefaultSave } from './db.js';
import { hashPassword, verifyPassword, signToken, verifyToken } from './auth.js';
import {
  computeDerivedStats,
  computeOfflineRewards,
  rollForgeEquipment,
  getForgeDropRates,
  getForgeUpgradeCost,
  getDivisionFromElo,
  simulatePvpBattle,
} from './game_logic.js';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const PUBLIC_DIR = path.resolve(__dirname, '..', 'public');
const ASSETS_DIR = path.resolve(__dirname, '..', '..', 'godot_project', 'assets');

const MIME_TYPES = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'application/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.png': 'image/png',
  '.jpg': 'image/jpeg',
  '.wav': 'audio/wav',
  '.json': 'application/json; charset=utf-8',
  '.svg': 'image/svg+xml',
};

function tryServeStatic(req, res, pathname) {
  if (req.method !== 'GET' && req.method !== 'HEAD') return false;
  let targetFile = null;
  if (pathname === '/' || pathname === '/index.html') {
    targetFile = path.join(PUBLIC_DIR, 'index.html');
  } else if (pathname === '/favicon.ico') {
    targetFile = path.join(ASSETS_DIR, 'ui', 'icons', 'tab_forge.png');
  } else if (pathname.startsWith('/assets/')) {
    const rel = path.normalize(pathname.slice('/assets/'.length)).replace(/^(\.\.(\/|\\|$))+/, '');
    const candidate = path.join(ASSETS_DIR, rel);
    if (candidate.startsWith(ASSETS_DIR)) targetFile = candidate;
  }
  if (!targetFile || !fs.existsSync(targetFile) || !fs.statSync(targetFile).isFile()) {
    return false;
  }
  const ext = path.extname(targetFile).toLowerCase();
  res.writeHead(200, {
    'Content-Type': MIME_TYPES[ext] || 'application/octet-stream',
    'Cache-Control': ext === '.html' ? 'no-cache' : 'public, max-age=3600',
  });
  if (req.method === 'HEAD') {
    res.end();
  } else {
    fs.createReadStream(targetFile).pipe(res);
  }
  return true;
}

function sendJson(res, status, data) {
  const payload = JSON.stringify(data);
  res.writeHead(status, {
    'Content-Type': 'application/json; charset=utf-8',
    'Access-Control-Allow-Origin': '*',
    'Access-Control-Allow-Headers': 'Content-Type, Authorization',
    'Access-Control-Allow-Methods': 'GET, POST, PUT, DELETE, OPTIONS',
  });
  res.end(payload);
}

async function readBody(req) {
  const chunks = [];
  let total = 0;
  for await (const chunk of req) {
    total += chunk.length;
    if (total > 1024 * 512) throw new Error('Payload too large');
    chunks.push(chunk);
  }
  const raw = Buffer.concat(chunks).toString('utf8').trim();
  if (!raw) return {};
  return JSON.parse(raw);
}

export function createApp(dbPath = CONFIG.dbPath) {
  const db = initDatabase(dbPath);

  function getAuthUser(req) {
    const auth = req.headers.authorization || '';
    if (!auth.startsWith('Bearer ')) return null;
    const payload = verifyToken(auth.slice(7).trim());
    if (!payload || !payload.uid) return null;
    return db.prepare('SELECT * FROM users WHERE id = ?').get(payload.uid) || null;
  }

  function loadUserSave(userId) {
    const row = db.prepare('SELECT * FROM saves WHERE user_id = ?').get(userId);
    if (!row) return null;
    return {
      revision: row.revision,
      updatedAt: row.updated_at,
      state: JSON.parse(row.state_json),
    };
  }

  function saveUserState(userId, state, nextRevision) {
    const now = Math.floor(Date.now() / 1000);
    const derived = computeDerivedStats(state);
    db.prepare(
      'UPDATE saves SET revision = ?, state_json = ?, updated_at = ? WHERE user_id = ?'
    ).run(nextRevision, JSON.stringify(state), now, userId);
    db.prepare(
      'UPDATE users SET power_score = ?, last_seen_at = ? WHERE id = ?'
    ).run(derived.power, now, userId);
    return { derived, updatedAt: now };
  }

  function publicProfile(user) {
    let clan = null;
    if (user.clan_id) {
      const c = db.prepare('SELECT id, name, tag, emblem_id, level FROM clans WHERE id = ?').get(user.clan_id);
      if (c) clan = c;
    }
    const profile = db.prepare(
      'SELECT avatar_id, frame_id, banner_id, title, bio FROM profiles WHERE user_id = ?'
    ).get(user.id) || {
      avatar_id: 'avatar_ash_knight',
      frame_id: 'frame_iron',
      banner_id: 'banner_ashes',
      title: 'Héritier des Cendres',
      bio: '',
    };
    return {
      id: user.id,
      username: user.username,
      isGuest: Boolean(user.is_guest),
      profile: {
        avatarId: profile.avatar_id,
        frameId: profile.frame_id,
        bannerId: profile.banner_id,
        title: profile.title,
        bio: profile.bio,
      },
      elo: user.elo,
      division: getDivisionFromElo(user.elo),
      pvpWins: user.pvp_wins,
      pvpLosses: user.pvp_losses,
      powerScore: user.power_score,
      clan,
    };
  }

  const server = http.createServer(async (req, res) => {
    try {
      if (req.method === 'OPTIONS') {
        res.writeHead(204, {
          'Access-Control-Allow-Origin': '*',
          'Access-Control-Allow-Headers': 'Content-Type, Authorization',
          'Access-Control-Allow-Methods': 'GET, POST, PUT, DELETE, OPTIONS',
        });
        return res.end();
      }

      const url = new URL(req.url, `http://${req.headers.host || 'localhost'}`);
      const pathname = url.pathname;

      if (tryServeStatic(req, res, pathname)) return;

      // Health
      if (req.method === 'GET' && pathname === '/api/health') {
        return sendJson(res, 200, { ok: true, service: 'forgebound-backend', era: 'L’Ère des Cendres' });
      }

      // Auth: Guest
      if (req.method === 'POST' && pathname === '/api/auth/guest') {
        const body = await readBody(req);
        const now = Math.floor(Date.now() / 1000);
        const rawName = String(body.username || '').trim().slice(0, 20);
        const suffix = crypto.randomBytes(2).toString('hex').toUpperCase();
        const username = rawName ? `${rawName}_${suffix}` : `Heritier_${suffix}`;
        const uRes = db.prepare(
          'INSERT INTO users (username, is_guest, is_bot, elo, power_score, created_at, last_seen_at) VALUES (?, 1, 0, 1000, 155, ?, ?)'
        ).run(username, now, now);
        const uid = Number(uRes.lastInsertRowid);
        const state = createDefaultSave(username);
        const derived = computeDerivedStats(state);
        db.prepare('INSERT INTO saves (user_id, revision, state_json, updated_at) VALUES (?, 1, ?, ?)').run(
          uid,
          JSON.stringify(state),
          now
        );
        db.prepare('UPDATE users SET power_score = ? WHERE id = ?').run(derived.power, uid);
        const user = db.prepare('SELECT * FROM users WHERE id = ?').get(uid);
        return sendJson(res, 201, {
          token: signToken({ uid }),
          user: publicProfile(user),
          save: { revision: 1, state },
        });
      }

      // Auth: Register
      if (req.method === 'POST' && pathname === '/api/auth/register') {
        const body = await readBody(req);
        const username = String(body.username || '').trim();
        const password = String(body.password || '');
        const email = body.email ? String(body.email).trim().toLowerCase() : null;
        if (username.length < 3 || username.length > 24) {
          return sendJson(res, 400, { error: 'Le nom doit contenir entre 3 et 24 caractères.' });
        }
        if (password.length < 6) {
          return sendJson(res, 400, { error: 'Le mot de passe doit contenir au moins 6 caractères.' });
        }
        const exists = db.prepare('SELECT id FROM users WHERE lower(username) = lower(?)').get(username);
        if (exists) {
          return sendJson(res, 409, { error: 'Ce nom de forgeron est déjà pris.' });
        }
        const now = Math.floor(Date.now() / 1000);
        const uRes = db.prepare(
          'INSERT INTO users (username, email, password_hash, is_guest, is_bot, elo, power_score, created_at, last_seen_at) VALUES (?, ?, ?, 0, 0, 1000, 155, ?, ?)'
        ).run(username, email, hashPassword(password), now, now);
        const uid = Number(uRes.lastInsertRowid);
        const state = createDefaultSave(username);
        const derived = computeDerivedStats(state);
        db.prepare('INSERT INTO saves (user_id, revision, state_json, updated_at) VALUES (?, 1, ?, ?)').run(
          uid,
          JSON.stringify(state),
          now
        );
        db.prepare('UPDATE users SET power_score = ? WHERE id = ?').run(derived.power, uid);
        const user = db.prepare('SELECT * FROM users WHERE id = ?').get(uid);
        return sendJson(res, 201, {
          token: signToken({ uid }),
          user: publicProfile(user),
          save: { revision: 1, state },
        });
      }

      // Auth: Login
      if (req.method === 'POST' && pathname === '/api/auth/login') {
        const body = await readBody(req);
        const username = String(body.username || '').trim();
        const password = String(body.password || '');
        const user = db.prepare('SELECT * FROM users WHERE lower(username) = lower(?) AND is_bot = 0').get(username);
        if (!user || !verifyPassword(password, user.password_hash)) {
          return sendJson(res, 401, { error: 'Identifiants invalides.' });
        }
        const save = loadUserSave(user.id);
        return sendJson(res, 200, {
          token: signToken({ uid: user.id }),
          user: publicProfile(user),
          save,
        });
      }

      // Authenticated routes below
      const user = getAuthUser(req);
      if (!user) {
        return sendJson(res, 401, { error: 'Authentification requise.' });
      }

      if (req.method === 'GET' && pathname === '/api/auth/me') {
        return sendJson(res, 200, { user: publicProfile(user) });
      }

      // Player profile: private edit endpoint, public read endpoint.
      if (req.method === 'GET' && pathname === '/api/profile') {
        const profile = publicProfile(user).profile;
        return sendJson(res, 200, { user: publicProfile(user), profile });
      }

      if (req.method === 'PUT' && pathname === '/api/profile') {
        const body = await readBody(req);
        const current = db.prepare(
          'SELECT avatar_id, frame_id, banner_id, title, bio FROM profiles WHERE user_id = ?'
        ).get(user.id) || {
          avatar_id: 'avatar_ash_knight',
          frame_id: 'frame_iron',
          banner_id: 'banner_ashes',
          title: 'Héritier des Cendres',
          bio: '',
        };
        const safeId = (value, fallback) => {
          const candidate = String(value ?? fallback).trim();
          return /^[a-z0-9_]{1,48}$/.test(candidate) ? candidate : fallback;
        };
        const title = String(body.title ?? current.title).trim().slice(0, 32);
        const bio = String(body.bio ?? current.bio).replace(/[<>\\u0000-\\u001f]/g, '').trim().slice(0, 160);
        const avatarId = safeId(body.avatarId, current.avatar_id);
        const frameId = safeId(body.frameId, current.frame_id);
        const bannerId = safeId(body.bannerId, current.banner_id);
        const now = Math.floor(Date.now() / 1000);
        db.prepare(
          `INSERT INTO profiles (user_id, avatar_id, frame_id, banner_id, title, bio, updated_at)
           VALUES (?, ?, ?, ?, ?, ?, ?)
           ON CONFLICT(user_id) DO UPDATE SET
             avatar_id = excluded.avatar_id,
             frame_id = excluded.frame_id,
             banner_id = excluded.banner_id,
             title = excluded.title,
             bio = excluded.bio,
             updated_at = excluded.updated_at`
        ).run(user.id, avatarId, frameId, bannerId, title || 'Héritier des Cendres', bio, now);
        return sendJson(res, 200, { profile: publicProfile(user).profile });
      }

      const publicProfileMatch = pathname.match(/^\\/api\\/profiles\\/([^/]+)$/);
      if (req.method === 'GET' && publicProfileMatch) {
        const username = decodeURIComponent(publicProfileMatch[1]).slice(0, 24);
        const target = db.prepare('SELECT * FROM users WHERE lower(username) = lower(?) AND is_bot = 0').get(username);
        if (!target) return sendJson(res, 404, { error: 'Profil introuvable.' });
        return sendJson(res, 200, { user: publicProfile(target) });
      }

      // Cloud Save: GET (with server-calculated offline rewards)
      if (req.method === 'GET' && pathname === '/api/save') {
        const save = loadUserSave(user.id);
        const now = Math.floor(Date.now() / 1000);
        const elapsed = Math.max(0, now - Number(user.last_seen_at || now));
        const offlineRewards = computeOfflineRewards(save.state, elapsed);
        return sendJson(res, 200, {
          user: publicProfile(user),
          revision: save.revision,
          updatedAt: save.updatedAt,
          state: save.state,
          offlineRewards,
        });
      }

      // Cloud Save: PUT
      if (req.method === 'PUT' && pathname === '/api/save') {
        const body = await readBody(req);
        const current = loadUserSave(user.id);
        if (!body.state || typeof body.state !== 'object') {
          return sendJson(res, 400, { error: 'Champ state invalide.' });
        }
        const nextRev = current.revision + 1;
        const { derived, updatedAt } = saveUserState(user.id, body.state, nextRev);
        return sendJson(res, 200, {
          revision: nextRev,
          updatedAt,
          powerScore: derived.power,
          derivedStats: derived,
        });
      }

      // Cloud Save: Claim Offline Rewards
      if (req.method === 'POST' && pathname === '/api/save/claim-offline') {
        const current = loadUserSave(user.id);
        const now = Math.floor(Date.now() / 1000);
        const elapsed = Math.max(0, now - Number(user.last_seen_at || now));
        const rewards = computeOfflineRewards(current.state, elapsed);
        current.state.gold = Number(current.state.gold || 0) + rewards.gold;
        current.state.embers = Number(current.state.embers || 0) + rewards.embers;
        current.state.dragonShards = Number(current.state.dragonShards || 0) + rewards.dragonShards;
        current.state.anvilCharges = Number(current.state.anvilCharges || 0) + rewards.anvilCharges;
        const nextRev = current.revision + 1;
        saveUserState(user.id, current.state, nextRev);
        return sendJson(res, 200, {
          claimed: rewards,
          revision: nextRev,
          state: current.state,
        });
      }

      // Authoritative Server Forge Craft
      if (req.method === 'POST' && pathname === '/api/forge/craft') {
        const body = await readBody(req);
        const current = loadUserSave(user.id);
        const state = current.state;
        const goldCost = 35 + (Number(state.forgeLevel || 1) - 1) * 15;
        if (Number(state.anvilCharges || 0) <= 0 && Number(state.gold || 0) < goldCost) {
          return sendJson(res, 400, { error: 'Pas assez d’or ou de charges d’enclume.' });
        }
        if (Number(state.anvilCharges || 0) > 0) {
          state.anvilCharges -= 1;
        } else {
          state.gold -= goldCost;
        }
        const item = rollForgeEquipment(state, body.slot || null);
        if (!Array.isArray(state.inventory)) state.inventory = [];
        state.inventory.unshift(item);
        if (state.inventory.length > 60) state.inventory = state.inventory.slice(0, 60);
        if (!Array.isArray(state.codex)) state.codex = [];
        if (!state.codex.includes(item.spriteId)) state.codex.push(item.spriteId);

        const nextRev = current.revision + 1;
        saveUserState(user.id, state, nextRev);
        return sendJson(res, 200, {
          item,
          forgeLevel: state.forgeLevel,
          rates: getForgeDropRates(state.forgeLevel, Number(state.tech?.furnace_heat || 0)),
          upgradeCost: getForgeUpgradeCost(state.forgeLevel),
          gold: state.gold,
          anvilCharges: state.anvilCharges,
          revision: nextRev,
        });
      }

      // Upgrade Forge Level with accumulated Gold coins
      if (req.method === 'POST' && pathname === '/api/forge/upgrade') {
        const current = loadUserSave(user.id);
        const state = current.state;
        const curLvl = Math.max(1, Number(state.forgeLevel || 1));
        if (curLvl >= 10) {
          return sendJson(res, 400, { error: 'La Forge est déjà au niveau maximal (Niv. 10).' });
        }
        const cost = getForgeUpgradeCost(curLvl);
        if (Number(state.gold || 0) < cost) {
          return sendJson(res, 400, { error: `Il faut ${cost} pièces d'Or pour améliorer la Forge.` });
        }
        state.gold -= cost;
        state.forgeLevel = curLvl + 1;
        const nextRev = current.revision + 1;
        saveUserState(user.id, state, nextRev);
        return sendJson(res, 200, {
          forgeLevel: state.forgeLevel,
          gold: state.gold,
          rates: getForgeDropRates(state.forgeLevel, Number(state.tech?.furnace_heat || 0)),
          nextUpgradeCost: getForgeUpgradeCost(state.forgeLevel),
          revision: nextRev,
        });
      }

      // Clans: List
      if (req.method === 'GET' && pathname === '/api/clans') {
        const rows = db.prepare(`
          SELECT c.*, COUNT(u.id) AS member_count, COALESCE(SUM(u.power_score), 0) AS total_power
          FROM clans c
          LEFT JOIN users u ON u.clan_id = c.id
          GROUP BY c.id
          ORDER BY total_power DESC
          LIMIT 30
        `).all();
        return sendJson(res, 200, { clans: rows });
      }

      // Clans: Create
      if (req.method === 'POST' && pathname === '/api/clans') {
        const body = await readBody(req);
        const name = String(body.name || '').trim();
        const tag = String(body.tag || '').trim().toUpperCase().replace(/[^A-Z0-9]/g, '').slice(0, 5);
        const motto = String(body.motto || 'Forgés dans les cendres.').trim().slice(0, 120);
        const emblemId = String(body.emblemId || 'emblem_anvil');
        if (name.length < 3 || name.length > 28 || tag.length < 2) {
          return sendJson(res, 400, { error: 'Nom (3-28 car.) et tag (2-5 car.) requis.' });
        }
        const dup = db.prepare('SELECT id FROM clans WHERE lower(name) = lower(?) OR tag = ?').get(name, tag);
        if (dup) return sendJson(res, 409, { error: 'Ce nom ou tag de clan existe déjà.' });
        const now = Math.floor(Date.now() / 1000);
        const cRes = db.prepare(
          'INSERT INTO clans (name, tag, motto, emblem_id, leader_user_id, created_at) VALUES (?, ?, ?, ?, ?, ?)'
        ).run(name, tag, motto, emblemId, user.id, now);
        const clanId = Number(cRes.lastInsertRowid);
        db.prepare('UPDATE users SET clan_id = ? WHERE id = ?').run(clanId, user.id);
        db.prepare(
          'INSERT INTO clan_messages (clan_id, user_id, username, message, created_at) VALUES (?, ?, ?, ?, ?)'
        ).run(clanId, user.id, user.username, `Le clan ${name} [${tag}] vient d'être fondé !`, now);
        const clan = db.prepare('SELECT * FROM clans WHERE id = ?').get(clanId);
        return sendJson(res, 201, { clan });
      }

      // Clans: Join
      const joinMatch = pathname.match(/^\/api\/clans\/(\d+)\/join$/);
      if (req.method === 'POST' && joinMatch) {
        const clanId = Number(joinMatch[1]);
        const clan = db.prepare('SELECT * FROM clans WHERE id = ?').get(clanId);
        if (!clan) return sendJson(res, 404, { error: 'Clan introuvable.' });
        db.prepare('UPDATE users SET clan_id = ? WHERE id = ?').run(clanId, user.id);
        const now = Math.floor(Date.now() / 1000);
        db.prepare(
          'INSERT INTO clan_messages (clan_id, user_id, username, message, created_at) VALUES (?, ?, ?, ?, ?)'
        ).run(clanId, user.id, user.username, `${user.username} a rejoint le clan !`, now);
        return sendJson(res, 200, { joined: true, clan });
      }

      // Clans: Leave
      if (req.method === 'POST' && pathname === '/api/clans/leave') {
        db.prepare('UPDATE users SET clan_id = NULL WHERE id = ?').run(user.id);
        return sendJson(res, 200, { left: true });
      }

      // Clans: My Clan
      if (req.method === 'GET' && pathname === '/api/clans/my') {
        if (!user.clan_id) return sendJson(res, 200, { clan: null });
        const clan = db.prepare('SELECT * FROM clans WHERE id = ?').get(user.clan_id);
        const members = db.prepare(
          'SELECT id, username, elo, power_score, is_bot FROM users WHERE clan_id = ? ORDER BY power_score DESC'
        ).all(user.clan_id);
        const messages = db.prepare(
          'SELECT id, username, message, created_at FROM clan_messages WHERE clan_id = ? ORDER BY id DESC LIMIT 25'
        ).all(user.clan_id).reverse();
        const perks = {
          goldBonusPct: clan.level * 5,
          forgeSpeedPct: clan.level * 4,
          atkBonusPct: clan.level * 3,
        };
        return sendJson(res, 200, { clan, perks, members, messages });
      }

      // Clans: Chat
      if (req.method === 'POST' && pathname === '/api/clans/my/chat') {
        if (!user.clan_id) return sendJson(res, 400, { error: 'Vous n’appartenez à aucun clan.' });
        const body = await readBody(req);
        const message = String(body.message || '').trim().slice(0, 240);
        if (!message) return sendJson(res, 400, { error: 'Message vide.' });
        const now = Math.floor(Date.now() / 1000);
        db.prepare(
          'INSERT INTO clan_messages (clan_id, user_id, username, message, created_at) VALUES (?, ?, ?, ?, ?)'
        ).run(user.clan_id, user.id, user.username, message, now);
        return sendJson(res, 201, { ok: true, username: user.username, message, created_at: now });
      }

      // Clans: Raid Boss Strike
      if (req.method === 'POST' && pathname === '/api/clans/my/raid') {
        if (!user.clan_id) return sendJson(res, 400, { error: 'Vous n’appartenez à aucun clan.' });
        const clan = db.prepare('SELECT * FROM clans WHERE id = ?').get(user.clan_id);
        const save = loadUserSave(user.id);
        const stats = computeDerivedStats(save.state);
        const damage = Math.round(stats.atk * 14 * (1 + stats.crit * 0.6));
        let remaining = clan.raid_boss_hp - damage;
        let defeated = false;
        let nextLevel = clan.level;
        let nextMaxHp = clan.raid_boss_max_hp;
        if (remaining <= 0) {
          defeated = true;
          nextLevel += 1;
          nextMaxHp = 40000 + nextLevel * 18000;
          remaining = nextMaxHp;
        }
        db.prepare(
          'UPDATE clans SET level = ?, raid_boss_hp = ?, raid_boss_max_hp = ? WHERE id = ?'
        ).run(nextLevel, remaining, nextMaxHp, clan.id);

        const rewardGold = defeated ? 450 : 95;
        const rewardShards = defeated ? 12 : 3;
        save.state.gold = Number(save.state.gold || 0) + rewardGold;
        save.state.dragonShards = Number(save.state.dragonShards || 0) + rewardShards;
        saveUserState(user.id, save.state, save.revision + 1);

        const now = Math.floor(Date.now() / 1000);
        db.prepare(
          'INSERT INTO clan_messages (clan_id, user_id, username, message, created_at) VALUES (?, ?, ?, ?, ?)'
        ).run(
          clan.id,
          user.id,
          user.username,
          defeated
            ? `A TERRASSÉ ${clan.raid_boss_name} (${damage} dégâts) ! Le clan passe niveau ${nextLevel} !`
            : `A infligé ${damage} dégâts à ${clan.raid_boss_name}.`,
          now
        );

        return sendJson(res, 200, {
          damage,
          defeated,
          clanLevel: nextLevel,
          raidBossHp: remaining,
          raidBossMaxHp: nextMaxHp,
          rewards: { gold: rewardGold, dragonShards: rewardShards },
        });
      }

      // PvP: Leaderboard
      if (req.method === 'GET' && pathname === '/api/pvp/leaderboard') {
        const rows = db.prepare(`
          SELECT u.id, u.username, u.elo, u.pvp_wins, u.pvp_losses, u.power_score, c.tag AS clan_tag
          FROM users u
          LEFT JOIN clans c ON c.id = u.clan_id
          ORDER BY u.elo DESC, u.power_score DESC
          LIMIT 30
        `).all();
        const leaderboard = rows.map((r, idx) => ({
          rank: idx + 1,
          ...r,
          division: getDivisionFromElo(r.elo),
        }));
        return sendJson(res, 200, { leaderboard, me: publicProfile(user) });
      }

      // PvP: Matchmaking
      if (req.method === 'GET' && pathname === '/api/pvp/matchmake') {
        const opponents = db.prepare(`
          SELECT u.id, u.username, u.elo, u.pvp_wins, u.pvp_losses, u.power_score, c.tag AS clan_tag
          FROM users u
          LEFT JOIN clans c ON c.id = u.clan_id
          WHERE u.id != ?
          ORDER BY ABS(u.elo - ?) ASC, ABS(u.power_score - ?) ASC
          LIMIT 4
        `).all(user.id, user.elo, user.power_score);
        return sendJson(res, 200, {
          me: publicProfile(user),
          opponents: opponents.map((o) => ({ ...o, division: getDivisionFromElo(o.elo) })),
        });
      }

      // PvP: Fight
      if (req.method === 'POST' && pathname === '/api/pvp/fight') {
        const body = await readBody(req);
        const defenderId = Number(body.defenderId);
        const defender = db.prepare('SELECT * FROM users WHERE id = ? AND id != ?').get(defenderId, user.id);
        if (!defender) return sendJson(res, 404, { error: 'Adversaire introuvable.' });

        const aSave = loadUserSave(user.id);
        const dSave = loadUserSave(defender.id);
        const result = simulatePvpBattle(user, aSave.state, defender, dSave.state);

        const newAElo = Math.max(600, user.elo + result.attackerDelta);
        const newDElo = Math.max(600, defender.elo + result.defenderDelta);

        db.prepare('UPDATE users SET elo = ?, pvp_wins = pvp_wins + ?, pvp_losses = pvp_losses + ? WHERE id = ?').run(
          newAElo,
          result.attackerWon ? 1 : 0,
          result.attackerWon ? 0 : 1,
          user.id
        );
        db.prepare('UPDATE users SET elo = ?, pvp_wins = pvp_wins + ?, pvp_losses = pvp_losses + ? WHERE id = ?').run(
          newDElo,
          result.attackerWon ? 0 : 1,
          result.attackerWon ? 1 : 0,
          defender.id
        );

        aSave.state.gold = Number(aSave.state.gold || 0) + result.rewards.gold;
        aSave.state.honor = Number(aSave.state.honor || 0) + result.rewards.honor;
        aSave.state.dragonShards = Number(aSave.state.dragonShards || 0) + result.rewards.dragonShards;
        saveUserState(user.id, aSave.state, aSave.revision + 1);

        const now = Math.floor(Date.now() / 1000);
        db.prepare(
          `INSERT INTO pvp_matches (attacker_id, defender_id, winner_id, attacker_elo_delta, defender_elo_delta, log_json, created_at)
           VALUES (?, ?, ?, ?, ?, ?, ?)`
        ).run(user.id, defender.id, result.winnerId, result.attackerDelta, result.defenderDelta, JSON.stringify(result.log), now);

        return sendJson(res, 200, {
          victory: result.attackerWon,
          eloBefore: user.elo,
          eloAfter: newAElo,
          eloDelta: result.attackerDelta,
          division: getDivisionFromElo(newAElo),
          opponent: {
            id: defender.id,
            username: defender.username,
            powerScore: defender.power_score,
            eloAfter: newDElo,
          },
          attackerStats: result.attackerStats,
          defenderStats: result.defenderStats,
          rewards: result.rewards,
          log: result.log,
        });
      }

      // PvP: History
      if (req.method === 'GET' && pathname === '/api/pvp/history') {
        const rows = db.prepare(`
          SELECT m.id, m.winner_id, m.attacker_elo_delta, m.created_at,
                 ua.username AS attacker_name, ud.username AS defender_name
          FROM pvp_matches m
          JOIN users ua ON ua.id = m.attacker_id
          JOIN users ud ON ud.id = m.defender_id
          WHERE m.attacker_id = ? OR m.defender_id = ?
          ORDER BY m.id DESC
          LIMIT 15
        `).all(user.id, user.id);
        return sendJson(res, 200, { history: rows });
      }

      return sendJson(res, 404, { error: 'Route inconnue.' });
    } catch (err) {
      return sendJson(res, 500, { error: err?.message || 'Erreur interne du serveur.' });
    }
  });

  return { server, db };
}

if (process.argv[1] && process.argv[1].endsWith('server.js')) {
  const { server } = createApp();
  server.listen(CONFIG.port, CONFIG.host, () => {
    console.log(`[FORGEBOUND Backend] Listening on http://${CONFIG.host}:${CONFIG.port}`);
  });
}
