# Multiplayer Desync Fix (CK3 1.21.2+ Florin)

![Thumbnail](mod/Multiplayer%20Desync%20Fix/thumbnail.png)

A fast, locked-speed multiplayer stability and desync-fix mod for **Crusader Kings III (`1.21.2` Florin)**, designed to eliminate common Out-of-Sync (OOS) crashes, stop automatic lag speed drops, fix the 1.21.x Silk Road Hotjoin/Resync OOS bug, and keep late-game multiplayer sessions fast and stutter-free.

- **Current Version:** `v2.2`
- **Supported Game Version:** `1.21.2`
- **Steam Workshop:** [Multiplayer Desync Fix (ID: 3857993672)](https://steamcommunity.com/sharedfiles/filedetails/?id=3857993672)
- **Direct Download:** [Latest Release (`v2.2` ZIP)](https://github.com/over124/ck3-multiplayer-desync-fix/releases/latest)

---

## Key Features

### Locked Speed & Fast Ticks
- **No Auto Speed Drop:** Sets `LAG_DECREASE_SPEED_DAYS = 9999` so CK3 never automatically lowers your game speed due to client lag.
- **Freeze / Alt+Esc Safety Net:** Keeps `LAG_PAUSE_DAYS = 25` so if a player's window stalls temporarily (e.g., `Alt+Esc` / `Alt+Tab`), the game pauses briefly at the exact same speed instead of triggering an OOS.
- **Faster, Smooth Game Speeds:** `GAME_SPEED_TICKS = { 1.5, 0.75, 0.35, 0.15, 0.0 }` — faster and evenly stepped on Speeds 1–4 with uncapped Speed 5.

### 1.21.2 Desync (OOS) Fixes
- **Silk Road Hotjoin/Resync `Roads` OOS Fix (`v2.2`):** Clean LIOS override of Silk Road road modifiers (`common/modifiers/zz_mdf_road_modifiers.txt`) removes desync-prone `road_construction_speed` discrepancies after mid-session Hotjoin/Resync while keeping all other Silk Road province, trade, and travel bonuses intact.
- **MP Travel Event Sync Fix:** Synchronizes `mp_delay_travel_plan` (`common/scripted_effects/zz_mdf_travel_effects.txt`) to 180 days to match `MULTIPLAYER_EVENT_TIME_OUT = 180`, preventing characters from resuming travel mid-event and breaking scopes.
- **No Heavy Transitions or Bink Videos:** Sets Tournament and Chariot Race transition durations to `0.01` and disables the heavy `contest_reveal_fin.bk2` video masks at the proper 1.21.2 `gui/activity_window_widgets/` paths.
- **Sea-Storm Mass-Drowning Desync Disabled:** Cleanly disables `travel_events.4007` via `trigger = { always = no }` inside an up-to-date 1.21.2 `travel_events_james.txt` (zero error log references).
- **Zero-Conflict Incapable Replacement:** Overrides `upgrade_infirm_to_incapable_effect` via LIOS (`common/scripted_effects/zz_mdf_health_effects.txt`) without overwriting `events/harm_events.txt` — preserving full compatibility with 1.21.2 Florin mechanics and major overhauls.

### Anti-Stutter & Late-Game Performance
- **1.21 Florin AI Trade Optimization:** Reduces heavy AI trade-route market scans (`NTrade`) to eliminate monthly lag spikes.
- **Deterministic AI & War Smoothing:** Relaxes low-tier AI ticks, trims late-game marriage-search scans, and smooths war split/merge & retargeting bursts while keeping Kings, Emperors, and Hegemons at full vanilla responsiveness.
- **Faster Hotjoin & Resync Transfers:** Native C++ pool pruning (`NOldAge`, `NChildbirth`, `NCourt`) and reduced dead-character memory/weight storage (`NMemories`, `NPortrait`) keep save files leaner with zero script lag.
- **Activity & UI Smoothing:** Spreads activity guest invite-response bursts and trims HUD/map-mode refresh overhead.

---

## Installation (Manual / GitHub)

1. Download **`Multiplayer_Desync_Fix_v2.2.zip`** from the [Releases](https://github.com/over124/ck3-multiplayer-desync-fix/releases/latest) page (or subscribe via [Steam Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3857993672)).
2. Extract the contents into:
   ```text
   Documents\Paradox Interactive\Crusader Kings III\mod\Multiplayer Desync Fix\
   ```
3. Make sure your `Multiplayer Desync Fix.mod` file points to that folder (or create a local mod in Paradox Launcher and copy the extracted files inside).
4. Place **Multiplayer Desync Fix** at the **very bottom of your Load Order** and ensure all players use the exact same playset and load order.

---

## Repository Structure & Constructor Workflow

This repository separates the **playable CK3 mod** (`mod/Multiplayer Desync Fix/`) from the standalone **Python/`uv` constructor CLI (`mdf`)** used for validation, testing, guarded live deployment (Windows + WSL), and release packaging:

```text
ck3-multiplayer-desync-fix/
├── mod/Multiplayer Desync Fix/          # Source of truth for all CK3 mod files
│   ├── descriptor.mod
│   ├── thumbnail.png
│   ├── common/
│   ├── events/
│   └── gui/
├── src/mdf_constructor/                 # Standalone `mdf` CLI (zero external runtime deps)
├── tests/                               # Automated pytest integrity checks
├── constructor.toml                     # Central project, validation, and packaging config
├── constructor.local.example.toml       # Template for machine-local deploy target
└── constructor.load_order.example.toml  # Template for CK3 vanilla_root path
```

### Local Setup (WSL / Linux / Windows)

```bash
uv sync --dev
uv run mdf inspect
uv run mdf validate
uv run mdf test
```

### Live Deploy to Paradox Mod Folder (Guarded)

1. Copy `constructor.local.example.toml` to `constructor.local.toml` (ignored by Git) and set your Windows username:
   ```toml
   [deploy]
   target = "/mnt/c/Users/<windows-user>/Documents/Paradox Interactive/Crusader Kings III/mod/Multiplayer Desync Fix"
   write_outer_mod_file = true
   ```
2. Mirror the mod and auto-generate `Multiplayer Desync Fix.mod`:
   ```bash
   uv run mdf sync --yes
   ```

### Build a Release ZIP

```bash
uv run mdf package
# Output: dist/Multiplayer_Desync_Fix_v2.2.zip
```

### Publish Directly to Steam Workshop (via `steamcmd`)

1. Install `steamcmd` on Ubuntu/WSL once:
   ```bash
   sudo dpkg --add-architecture i386 && sudo apt update && sudo apt install -y steamcmd
   ```
2. Add your Steam login username to `constructor.local.toml` (ignored by Git; never store your password):
   ```toml
   [steam]
   username = "<steam-username>"
   ```
3. Run once to authenticate with Steam Guard (`steamcmd` caches your login afterward), or publish directly:
   ```bash
   uv run mdf publish-steam --changenote "Update description" --yes
   ```

---

## Recommended Multiplayer Settings (All Players)

- **Display Mode:** Use **Windowed Fullscreen (Borderless)** instead of Exclusive Fullscreen to avoid freezes/desyncs when pressing `Alt+Esc` or `Alt+Tab`.
- **Graphics:** Disable **Adaptive Framerate** and cap FPS at **60**.
- **Steam Launch Options:** Add `-noasync` under *Properties → General → Launch Options*.
- **Saves:** Disable **Steam Cloud Saves** and set in-game **Autosave** to **Never** (save manually while paused).
- **Lobby Transfer Speed:** Set **File Transfer Speed** to **Medium** or **High** (avoid *Ultra* on unstable connections).
- **Maintenance:** Clear `Documents\Paradox Interactive\Crusader Kings III\oos` before starting a new session.

---

## Credits

Updated, refactored, and expanded for CK3 `1.21.2+` based on **Multiplayer Stability Improved** by *ArchmaesterArthur*.
