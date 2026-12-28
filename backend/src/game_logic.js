import crypto from 'node:crypto';
import { CONFIG } from './config.js';

export const EQUIPMENT_SLOTS = [
  'helmet',
  'pauldrons',
  'chestplate',
  'gloves',
  'belt',
  'greaves',
  'boots',
  'main_weapon',
  'offhand',
  'accessory',
];

const RARITY_ORDER = ['common', 'rare', 'epic', 'legendary', 'mythic'];

const RARITY_MULT = {
  common: 1.0,
  rare: 1.45,
  epic: 2.15,
  legendary: 3.3,
  mythic: 4.8,
};

const SLOT_CATALOG = {
  helmet: [
    { tier: 1, spriteId: 'helmet_ash_hood', name: 'Capuche de Cendre' },
    { tier: 2, spriteId: 'helmet_steel_helm', name: "Heaume d'Acier Forgé" },
    { tier: 3, spriteId: 'helmet_copper_horned', name: 'Casque Cornu de Cuivre' },
    { tier: 4, spriteId: 'helmet_obsidian_crown', name: "Couronne d'Obsidienne" },
    { tier: 5, spriteId: 'helmet_ancient_dragon', name: 'Heaume du Dragon Ancien' },
  ],
  pauldrons: [
    { tier: 1, spriteId: 'pauldrons_iron_plates', name: 'Épaulières de Fer Brut' },
    { tier: 2, spriteId: 'pauldrons_copper_mantle', name: 'Mantelet de Cuivre Ancien' },
    { tier: 3, spriteId: 'pauldrons_blood_spikes', name: 'Spallières de Sang' },
    { tier: 4, spriteId: 'pauldrons_abyssal_guard', name: 'Garde Abyssale' },
    { tier: 5, spriteId: 'pauldrons_draconic_wings', name: 'Épaulières des Écailles Anciennes' },
  ],
  chestplate: [
    { tier: 1, spriteId: 'chest_forger_tunic', name: 'Tunique de Forgeron' },
    { tier: 2, spriteId: 'chest_steel_cuirass', name: "Cuirasse d'Acier Cendré" },
    { tier: 3, spriteId: 'chest_crimson_plate', name: 'Plastron Rouge Sang' },
    { tier: 4, spriteId: 'chest_obsidian_mail', name: "Armure d'Obsidienne" },
    { tier: 5, spriteId: 'chest_dragonheart_plate', name: 'Cuirasse Cœur-de-Dragon' },
  ],
  gloves: [
    { tier: 1, spriteId: 'gloves_leather_wraps', name: 'Gants de Suie' },
    { tier: 2, spriteId: 'gloves_iron_gauntlets', name: "Gantelets d'Acier" },
    { tier: 3, spriteId: 'gloves_copper_claws', name: 'Gantelets de Cuivre Ardent' },
    { tier: 4, spriteId: 'gloves_abyssal_grasp', name: 'Poigne Abyssale' },
    { tier: 5, spriteId: 'gloves_ember_sovereign', name: 'Gantelets du Souverain des Braises' },
  ],
  belt: [
    { tier: 1, spriteId: 'belt_forger_strap', name: 'Sangle de Forgeron' },
    { tier: 2, spriteId: 'belt_steel_chain', name: "Ceinture d'Acier" },
    { tier: 3, spriteId: 'belt_copper_rune', name: 'Ceinturon Runique de Cuivre' },
    { tier: 4, spriteId: 'belt_blood_sigil', name: 'Ceinture du Sceau Sanglant' },
    { tier: 5, spriteId: 'belt_ancient_scale', name: 'Ceinture des Anciens' },
  ],
  greaves: [
    { tier: 1, spriteId: 'greaves_ash_cloth', name: 'Jambières de Cendre' },
    { tier: 2, spriteId: 'greaves_steel_plates', name: "Cuissards d'Acier" },
    { tier: 3, spriteId: 'greaves_copper_guard', name: 'Jambières de Cuivre' },
    { tier: 4, spriteId: 'greaves_obsidian_stride', name: "Jambières d'Obsidienne" },
    { tier: 5, spriteId: 'greaves_dragon_bone', name: 'Jambières en Os de Dragon' },
  ],
  boots: [
    { tier: 1, spriteId: 'boots_soot', name: 'Bottes de Suie' },
    { tier: 2, spriteId: 'boots_iron_sabatons', name: 'Solerets de Fer' },
    { tier: 3, spriteId: 'boots_ember_tread', name: 'Bottes Marche-Braise' },
    { tier: 4, spriteId: 'boots_abyssal_greaves', name: 'Solerets Abyssaux' },
    { tier: 5, spriteId: 'boots_ash_king', name: 'Bottes du Roi des Cendres' },
  ],
  main_weapon: [
    { tier: 1, spriteId: 'weapon_iron_blade', name: 'Épée de Fer Calciné' },
    { tier: 2, spriteId: 'weapon_copper_hammer', name: 'Marteau de Cuivre Ancien' },
    { tier: 3, spriteId: 'weapon_blood_axe', name: 'Hache Rouge Sang' },
    { tier: 4, spriteId: 'weapon_obsidian_blade', name: "Lame d'Obsidienne" },
    { tier: 5, spriteId: 'weapon_dragon_cleaver', name: 'Fendoir des Anciens' },
  ],
  offhand: [
    { tier: 1, spriteId: 'offhand_iron_buckler', name: 'Pavois de Fer' },
    { tier: 2, spriteId: 'offhand_copper_shield', name: 'Écu Runique de Cuivre' },
    { tier: 3, spriteId: 'offhand_ember_dagger', name: 'Dague de Braise' },
    { tier: 4, spriteId: 'offhand_abyssal_tome', name: 'Grimoire Abyssal' },
    { tier: 5, spriteId: 'offhand_draconic_aegis', name: 'Égide Draconique' },
  ],
  accessory: [
    { tier: 1, spriteId: 'acc_ash_cloak', name: 'Cape de Cendre' },
    { tier: 2, spriteId: 'acc_ember_pendant', name: 'Éclat de Braise' },
    { tier: 3, spriteId: 'acc_rune_halo', name: 'Halo de Runes Anciennes' },
    { tier: 4, spriteId: 'acc_soul_chains', name: "Chaînes d'Âmes" },
    { tier: 5, spriteId: 'acc_draconic_wings', name: 'Ailes de Braise Draconique' },
  ],
};

const LEGENDARY_AFFIXES = [
  'Souffle de la Première Extinction (+18% Dégâts Critiques)',
  'Sang des Dragons Anciens (+12% PV Max & Brûlure)',
  'Écho de l’Enclume Primordiale (+15% Vitesse d’Attaque)',
  'Fureur d’Obsidienne (+20% Pénétration d’Armure)',
];

export function computeDerivedStats(state) {
  const level = Math.max(1, Number(state?.level || 1));
  let hp = 160 + level * 28;
  let atk = 22 + level * 5;
  let def = 8 + level * 2.2;
  let crit = 0.06;

  const equipped = state?.equipped || {};
  for (const slot of EQUIPMENT_SLOTS) {
    const item = equipped[slot];
    if (!item || !item.stats) continue;
    const lvlScale = 1 + (Math.max(1, Number(item.level || 1)) - 1) * 0.14;
    const evoScale = 1 + Math.max(0, Number(item.evolution || 0)) * 0.28;
    const mult = lvlScale * evoScale;
    hp += Math.round((item.stats.hp || 0) * mult);
    atk += Math.round((item.stats.atk || 0) * mult);
    def += Math.round((item.stats.def || 0) * mult);
    crit += Number(item.stats.crit || 0);
  }

  const tech = state?.tech || {};
  const atkTechPct = (Number(tech.obsidian_edge || 0) * 0.08) + (Number(tech.ancient_runes || 0) * 0.06);
  const hpTechPct = (Number(tech.draconic_temper || 0) * 0.1) + (Number(tech.ancient_runes || 0) * 0.06);
  crit += Number(tech.blood_precision || 0) * 0.025;

  // Keep server calculations in lockstep with GameState.get_equipped_familiars():
  // one slot at level 1, two at level 8, and three at level 24.
  const familiars = Array.isArray(state?.familiars) ? state.familiars : [];
  const familiarSlots = level >= 24 ? 3 : level >= 8 ? 2 : 1;
  const equippedFamiliars = familiars
    .filter((f) => f && f.unlocked && f.equipped)
    .slice(0, familiarSlots);
  let famAtkPct = 0;
  for (const familiar of equippedFamiliars) {
    const famScale =
      1 +
      (Math.max(1, Number(familiar.level || 1)) - 1) * 0.08 +
      (Math.max(1, Number(familiar.evolution || 1)) - 1) * 0.35;
    famAtkPct +=
      Number(familiar.bonusAtkPct || 0.08) *
      famScale *
      (1 + Number(tech.familiar_bond || 0) * 0.12);
    crit +=
      Number(familiar.bonusCrit || 0.02) *
      (1 + (Math.max(1, Number(familiar.evolution || 1)) - 1) * 0.25);
  }

  hp = Math.round(hp * (1 + hpTechPct));
  atk = Math.round(atk * (1 + atkTechPct + famAtkPct));
  def = Math.round(def * (1 + Number(tech.draconic_temper || 0) * 0.07));
  crit = Math.min(0.75, Math.max(0.05, Number(crit.toFixed(4))));

  const power = Math.round(atk * 4.2 + def * 3.1 + hp * 0.45 + crit * 420);
  return { hp, atk, def, crit, power };
}

export function computeOfflineRewards(state, elapsedSeconds) {
  const capped = Math.max(0, Math.min(CONFIG.maxOfflineSeconds, Math.floor(elapsedSeconds)));
  if (capped < 30) {
    return { elapsedSeconds: capped, gold: 0, embers: 0, dragonShards: 0, anvilCharges: 0 };
  }
  const era = Math.max(1, Number(state?.era || 1));
  const stage = Math.max(1, Number(state?.maxStage || state?.stage || 1));
  const echoLevel = Number(state?.tech?.offline_echo || 0);
  const mult = (1 + (era - 1) * 1.4 + (stage - 1) * 0.24) * (1 + echoLevel * 0.15);
  const minutes = capped / 60;
  return {
    elapsedSeconds: capped,
    gold: Math.max(5, Math.round(minutes * 14 * mult)),
    embers: Math.max(1, Math.round(minutes * 2.2 * mult)),
    dragonShards: Math.floor((minutes / 20) * (1 + era * 0.5)),
    anvilCharges: Math.min(25, Math.floor(minutes / 6)),
  };
}

export const FORGE_LEVEL_TABLE = [
  { level: 1, upgradeCost: 250,   rates: { common: 82.0, rare: 16.0, epic: 1.9,  legendary: 0.1,  mythic: 0.0 } },
  { level: 2, upgradeCost: 650,   rates: { common: 70.0, rare: 24.0, epic: 5.5,  legendary: 0.5,  mythic: 0.0 } },
  { level: 3, upgradeCost: 1500,  rates: { common: 58.0, rare: 30.0, epic: 10.8, legendary: 1.2,  mythic: 0.0 } },
  { level: 4, upgradeCost: 3400,  rates: { common: 45.0, rare: 35.0, epic: 17.3, legendary: 2.5,  mythic: 0.2 } },
  { level: 5, upgradeCost: 7500,  rates: { common: 32.0, rare: 37.0, epic: 25.0, legendary: 5.2,  mythic: 0.8 } },
  { level: 6, upgradeCost: 16000, rates: { common: 20.0, rare: 36.0, epic: 32.0, legendary: 10.0, mythic: 2.0 } },
  { level: 7, upgradeCost: 35000, rates: { common: 10.0, rare: 32.0, epic: 38.0, legendary: 16.0, mythic: 4.0 } },
  { level: 8, upgradeCost: 75000, rates: { common: 4.0,  rare: 24.0, epic: 42.0, legendary: 23.0, mythic: 7.0 } },
  { level: 9, upgradeCost: 160000,rates: { common: 0.0,  rare: 15.0, epic: 43.0, legendary: 30.0, mythic: 12.0 } },
  { level: 10, upgradeCost: 0,    rates: { common: 0.0,  rare: 8.0,  epic: 36.0, legendary: 38.0, mythic: 18.0 } },
];

export function getForgeDropRates(forgeLevel = 1, furnaceHeatRank = 0) {
  const idx = Math.max(0, Math.min(FORGE_LEVEL_TABLE.length - 1, Math.floor(forgeLevel) - 1));
  const base = { ...FORGE_LEVEL_TABLE[idx].rates };
  // Furnace Heat tech grants a subtle controlled boost without ruining rarity scarcity
  const legBoost = Number((furnaceHeatRank * 0.25).toFixed(2));
  const epicBoost = Number((furnaceHeatRank * 0.75).toFixed(2));
  const mythBoost = forgeLevel >= 4 ? Number((furnaceHeatRank * 0.08).toFixed(2)) : 0;
  let take = legBoost + epicBoost + mythBoost;
  const fromCommon = Math.min(base.common, take);
  base.common = Number((base.common - fromCommon).toFixed(2));
  take -= fromCommon;
  if (take > 0) {
    const fromRare = Math.min(base.rare, take);
    base.rare = Number((base.rare - fromRare).toFixed(2));
  }
  base.epic = Number((base.epic + epicBoost).toFixed(2));
  base.legendary = Number((base.legendary + legBoost).toFixed(2));
  base.mythic = Number((base.mythic + mythBoost).toFixed(2));
  return base;
}

export function getForgeUpgradeCost(forgeLevel = 1) {
  const idx = Math.max(0, Math.min(FORGE_LEVEL_TABLE.length - 1, Math.floor(forgeLevel) - 1));
  return FORGE_LEVEL_TABLE[idx].upgradeCost;
}

export function rollForgeEquipment(state, preferredSlot = null) {
  const forgeLevel = Math.max(1, Math.min(10, Number(state?.forgeLevel || 1)));
  const heroLevel = Math.max(1, Number(state?.level || 1));
  const heatLevel = Number(state?.tech?.furnace_heat || 0);

  const slot =
    preferredSlot && EQUIPMENT_SLOTS.includes(preferredSlot)
      ? preferredSlot
      : EQUIPMENT_SLOTS[Math.floor(Math.random() * EQUIPMENT_SLOTS.length)];

  const rates = getForgeDropRates(forgeLevel, heatLevel);
  const roll = Math.random() * 100.0;
  let rarity = 'common';
  if (roll < rates.mythic) rarity = 'mythic';
  else if (roll < rates.mythic + rates.legendary) rarity = 'legendary';
  else if (roll < rates.mythic + rates.legendary + rates.epic) rarity = 'epic';
  else if (roll < rates.mythic + rates.legendary + rates.epic + rates.rare) rarity = 'rare';

  const rarityIdx = RARITY_ORDER.indexOf(rarity);
  const pool = SLOT_CATALOG[slot];
  const entry = pool[Math.min(pool.length - 1, rarityIdx)];

  const baseScale = (1 + (heroLevel - 1) * 0.16 + (forgeLevel - 1) * 0.14) * RARITY_MULT[rarity];
  const variance = 0.92 + Math.random() * 0.18;
  const s = baseScale * variance;

  const isOffense = slot === 'main_weapon' || slot === 'gloves' || slot === 'accessory';
  const isShield = slot === 'offhand' || slot === 'chestplate' || slot === 'helmet' || slot === 'pauldrons';

  const stats = {
    hp: Math.round((isShield ? 62 : 26) * s),
    def: Math.round((isShield ? 11 : 5) * s),
    atk: Math.round((isOffense ? 24 : 7) * s),
    crit: Number(((isOffense ? 0.03 : 0.012) * (1 + rarityIdx * 0.55)).toFixed(3)),
  };

  return {
    id: `eq_${crypto.randomBytes(6).toString('hex')}`,
    slot,
    tier: entry.tier,
    rarity,
    name: entry.name,
    spriteId: entry.spriteId,
    level: Math.max(1, heroLevel),
    evolution: 0,
    stats,
    affix:
      rarity === 'legendary' || rarity === 'mythic'
        ? LEGENDARY_AFFIXES[Math.floor(Math.random() * LEGENDARY_AFFIXES.length)]
        : '',
  };
}

export function getDivisionFromElo(elo) {
  if (elo >= 1600) return 'Dragon Ancien';
  if (elo >= 1400) return 'Obsidienne';
  if (elo >= 1250) return 'Braise';
  if (elo >= 1100) return 'Cuivre Ancien';
  if (elo >= 950) return 'Acier';
  return 'Cendre';
}

export function simulatePvpBattle(attackerUser, attackerState, defenderUser, defenderState) {
  const aStats = computeDerivedStats(attackerState);
  const dStats = computeDerivedStats(defenderState);

  let aHp = aStats.hp;
  let dHp = dStats.hp;
  const log = [];
  let turn = 0;

  while (aHp > 0 && dHp > 0 && turn < 24) {
    turn += 1;

    // Attacker strikes
    const aCrit = Math.random() < aStats.crit;
    const aRaw = aStats.atk * (0.9 + Math.random() * 0.2) * (aCrit ? 1.75 : 1.0);
    const aDmg = Math.max(4, Math.round(aRaw - dStats.def * 0.42));
    dHp = Math.max(0, dHp - aDmg);
    log.push({
      turn,
      actor: attackerUser.username,
      target: defenderUser.username,
      damage: aDmg,
      crit: aCrit,
      targetHp: dHp,
      targetMaxHp: dStats.hp,
    });
    if (dHp <= 0) break;

    // Defender strikes
    const dCrit = Math.random() < dStats.crit;
    const dRaw = dStats.atk * (0.9 + Math.random() * 0.2) * (dCrit ? 1.75 : 1.0);
    const dDmg = Math.max(4, Math.round(dRaw - aStats.def * 0.42));
    aHp = Math.max(0, aHp - dDmg);
    log.push({
      turn,
      actor: defenderUser.username,
      target: attackerUser.username,
      damage: dDmg,
      crit: dCrit,
      targetHp: aHp,
      targetMaxHp: aStats.hp,
    });
  }

  const attackerWon = dHp <= 0 || aHp / aStats.hp >= dHp / dStats.hp;
  const expectedA = 1 / (1 + Math.pow(10, (defenderUser.elo - attackerUser.elo) / 400));
  const k = 32;
  const attackerDelta = Math.round(k * ((attackerWon ? 1 : 0) - expectedA));
  const defenderDelta = -attackerDelta;

  return {
    attackerWon,
    winnerId: attackerWon ? attackerUser.id : defenderUser.id,
    attackerDelta,
    defenderDelta,
    attackerStats: aStats,
    defenderStats: dStats,
    rewards: {
      honor: attackerWon ? 25 : 8,
      gold: attackerWon ? 140 : 45,
      dragonShards: attackerWon ? 4 : 1,
    },
    log,
  };
}
