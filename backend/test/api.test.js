import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { createApp } from '../src/server.js';
import { computeDerivedStats } from '../src/game_logic.js';

const tmpDb = path.join(os.tmpdir(), `forgebound-test-${Date.now()}.sqlite`);
const { server, db } = createApp(tmpDb);

await new Promise((resolve) => server.listen(0, '127.0.0.1', resolve));
const port = server.address().port;
const base = `http://127.0.0.1:${port}`;

async function api(method, route, body = null, token = null) {
  const headers = { 'Content-Type': 'application/json' };
  if (token) headers.Authorization = `Bearer ${token}`;
  const res = await fetch(`${base}${route}`, {
    method,
    headers,
    body: body ? JSON.stringify(body) : undefined,
  });
  const json = await res.json();
  return { status: res.status, json };
}

try {
  // 1. Health check
  const h = await api('GET', '/api/health');
  assert.equal(h.status, 200);
  assert.equal(h.json.ok, true);

  // Familiar bonuses must stack up to the same level-gated slots as the Godot client.
  const familiar = (bonusAtkPct, bonusCrit) => ({
    unlocked: true, equipped: true, level: 1, evolution: 1, bonusAtkPct, bonusCrit,
  });
  const defenseParity = computeDerivedStats({
    level: 1,
    equipped: {
      helmet: { level: 1, evolution: 0, stats: { def: 1.4 } },
      chestplate: { level: 1, evolution: 0, stats: { def: 1.4 } },
    },
  });
  assert.equal(defenseParity.def, 13, 'Defense should be rounded after summing all equipped items, as in the Godot client');

  const twoSlotStats = computeDerivedStats({
    level: 8,
    familiars: [familiar(0.08, 0.02), familiar(0.05, 0.06), familiar(0.12, 0.03)],
  });
  assert.equal(twoSlotStats.atk, Math.round(62 * 1.13), 'Level 8 should apply exactly two familiar attack bonuses');
  assert.equal(twoSlotStats.crit, 0.14, 'Level 8 should apply exactly two familiar critical bonuses');

  const threeSlotStats = computeDerivedStats({
    level: 24,
    familiars: [familiar(0.08, 0.02), familiar(0.05, 0.06), familiar(0.12, 0.03)],
  });
  assert.equal(threeSlotStats.atk, Math.round(142 * 1.25), 'Level 24 should apply all three familiar attack bonuses');
  assert.equal(threeSlotStats.crit, 0.17, 'Level 24 should apply all three familiar critical bonuses');

  // 2. Register & login
  const reg = await api('POST', '/api/auth/register', {
    username: 'KaelForgeron',
    password: 'ash-password-123',
    email: 'kael@forgebound.local',
  });
  assert.equal(reg.status, 201);
  assert.ok(reg.json.token);
  const token = reg.json.token;

  const login = await api('POST', '/api/auth/login', {
    username: 'KaelForgeron',
    password: 'ash-password-123',
  });
  assert.equal(login.status, 200);

  // 3. Player profile customization is persisted and sanitized server-side.
  const profileUpdate = await api('PUT', '/api/profile', {
    avatarId: 'avatar_spectral_raven',
    frameId: 'frame_obsidian',
    bannerId: 'banner_dragon',
    title: 'Gardien des Braises',
    bio: 'Maître de la forge <script>alert(1)</script>',
  }, token);
  assert.equal(profileUpdate.status, 200);
  assert.equal(profileUpdate.json.profile.avatarId, 'avatar_spectral_raven');
  assert.equal(profileUpdate.json.profile.frameId, 'frame_obsidian');
  assert.equal(profileUpdate.json.profile.title, 'Gardien des Braises');
  assert.equal(profileUpdate.json.profile.bio.includes('<'), false);
  const ownProfile = await api('GET', '/api/profile', null, token);
  assert.equal(ownProfile.json.profile.bannerId, 'banner_dragon');
  const publicProfile = await api('GET', '/api/profiles/KaelForgeron', null, token);
  assert.equal(publicProfile.status, 200);
  assert.equal(publicProfile.json.user.profile.title, 'Gardien des Braises');

  // 4. Cloud save + offline rewards simulation (rewind last_seen_at by 1 hour)
  db.prepare('UPDATE users SET last_seen_at = last_seen_at - 3600 WHERE username = ?').run('KaelForgeron');
  const loaded = await api('GET', '/api/save', null, token);
  assert.equal(loaded.status, 200);
  assert.ok(loaded.json.offlineRewards.gold > 0, 'Offline gold should accrue after 1 hour');

  const claimed = await api('POST', '/api/save/claim-offline', {}, token);
  assert.equal(claimed.status, 200);
  assert.ok(claimed.json.claimed.gold > 0);

  // 5. Server Forge craft
  const forged = await api('POST', '/api/forge/craft', { slot: 'main_weapon' }, token);
  assert.equal(forged.status, 200);
  assert.equal(forged.json.item.slot, 'main_weapon');

  // 6. Clans list, create, chat, raid
  const clans = await api('GET', '/api/clans', null, token);
  assert.equal(clans.status, 200);
  assert.ok(clans.json.clans.length >= 3);

  const createdClan = await api(
    'POST',
    '/api/clans',
    { name: 'Forgerons de Braise', tag: 'BRAIS', motto: 'Le feu ancien ne meurt jamais.' },
    token
  );
  assert.equal(createdClan.status, 201);

  const chatRes = await api('POST', '/api/clans/my/chat', { message: 'En avant pour le raid !' }, token);
  assert.equal(chatRes.status, 201);

  const raidRes = await api('POST', '/api/clans/my/raid', {}, token);
  assert.equal(raidRes.status, 200);
  assert.ok(raidRes.json.damage > 0);

  // 7. Ranked PvP matchmaking, fight, leaderboard
  const mm = await api('GET', '/api/pvp/matchmake', null, token);
  assert.equal(mm.status, 200);
  assert.ok(mm.json.opponents.length >= 3);

  const fight = await api('POST', '/api/pvp/fight', { defenderId: mm.json.opponents[0].id }, token);
  assert.equal(fight.status, 200);
  assert.ok(fight.json.log.length > 0);
  assert.ok(typeof fight.json.eloDelta === 'number');

  const lb = await api('GET', '/api/pvp/leaderboard', null, token);
  assert.equal(lb.status, 200);
  assert.ok(lb.json.leaderboard.length >= 7);

  console.log('ALL FORGEBOUND BACKEND API TESTS PASSED!');
} finally {
  server.close();
  db.close();
  try {
    fs.unlinkSync(tmpDb);
  } catch {}
}
