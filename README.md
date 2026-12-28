# FORGEBOUND — L'Ère des Cendres

RPG Idle 2D en **pixel art haute définition Dark Fantasy** développé sous **Godot 4 (GDScript)** avec un **backend multijoueur & cloud autonome** (Node.js 22 + SQLite).

## Architecture du projet

```
forgebound/
├── godot_project/                 # Projet Godot 4.3+ (Mobile-First 360x640, Nearest Pixel Art)
│   ├── project.godot              # Configuration Viewport 9:16, Autoloads, rendu pixel-perfect
│   ├── scenes/Main.tscn           # Scène principale
│   ├── scripts/
│   │   ├── autoload/              # GameData.gd, AudioManager.gd, CloudClient.gd, GameState.gd
│   │   ├── entities/              # ModularHero.gd (Vue HD 5 paliers + Vue 10 calques ancrés)
│   │   ├── world/                 # BattleArena.gd (Parallaxe Ère I, Auto-Combat, Boss Ignis-Vael)
│   │   └── ui/                    # PixelTheme, ForgePanel, HeroPanel, FamiliarsPanel, TechPanel, ClansPanel, PvpPanel, CodexErasPanel
│   └── assets/
│       ├── sprites/               # Environnements, Héros, 50 calques d'équipement + icônes, Ennemis, Boss, 5x3 Familiers, Forge & VFX
│       ├── ui/                    # Cadres 9-slice acier/cuivre/or, boutons sculptés, bordures de rareté, icônes 24x24
│       ├── audio/                 # 3 boucles musicales 16-bit orchestrales + 8 bruitages WAV
│       └── data/hero_anchors.json # Points d'ancrage squelettiques pixel par pixel (tête, mains, épaules, pieds)
├── backend/                       # Backend Multijoueur & Cloud (Node.js 22 + SQLite WAL, zéro dépendance native)
│   ├── src/                       # server.js, db.js, auth.js (scrypt + JWT), game_logic.js, config.js
│   ├── test/api.test.js           # Suite de tests d'intégration complète
│   └── Dockerfile                 # Prêt pour déploiement sur n'importe quel VPS / Docker host
└── tools/                         # Pipelines reproductibles de génération pixel art & audio 16-bit
```

## Lancer le Backend Multijoueur / Cloud

Prérequis : **Node.js 22+** (utilise `node:sqlite` natif, aucune installation `npm` nécessaire).

```bash
cd backend
npm test    # Exécute la suite complète de tests (Auth, Cloud Save, Hors-Ligne, Forge, Clans, PvP ELO)
npm start   # Démarre l'API sur http://0.0.0.0:8787
```

Déploiement Docker :
```bash
cd backend
docker build -t forgebound-backend .
docker run -p 8787:8787 -v forgebound_data:/data -e JWT_SECRET="votre-secret" forgebound-backend
```

## Ouvrir et jouer dans Godot 4

1. Ouvrez **Godot 4.3+** et importez `godot_project/project.godot`.
2. Lancez la scène principale (`F5` — `res://scenes/Main.tscn`).
3. Sur l'écran titre **FORGEBOUND**, saisissez l'URL de votre backend (par défaut `http://127.0.0.1:8787`) et cliquez sur **Jouer en Invité (Cloud Auto)** ou créez un compte Forgeron — ou entrez directement en **Mode Local (Hors-Ligne)**.
