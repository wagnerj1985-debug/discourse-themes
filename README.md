# Discourse Forum Themes – W-MAKE & Discourse Ecosystem

Kompletter, lokaler Export und Theme-Manager aller Discourse Themes für [info-board.win](https://info-board.win) & [w-make.org](https://w-make.org).

---

## 📁 Struktur

- `themes/`:
  - `39_w-make_theme/`: **W-MAKE Theme (ID 39)** – Primäres Custom Theme mit Cyber Glassmorphism, Farbverlauf-Akzentlinie im Header und angepassten Darkmode-Komponenten.
  - `41_air_theme/`: **Air Theme (ID 41)** – Aktives Standardtheme mit Showcase-Kategorien, Chat-Stylings und Sidebar-Komponenten.
  - `42_modern_category___group_boxes/`: Moderne Kategoriematrix & Group-Boxen Component.
  - `43_clickable_topic/`: Clickable Topic Row Component.
  - `40_discourse_phosphor_icons/`: Phosphor Icons Sprite & Map.
  - `45_custom_background/`: Custom Background Extension.
  - `35_dracula_pro_ultra/`, `36_tokyo_night_storm/`, `37_onyx/`, `38_catppuccin_mocha_ultra/`: Zusätzliche Darkmode-Themes.
  - `-1_foundation/`, `-2_horizon/`, `23_material_design_theme/`, `24_mint_theme/`: Weitere Core- und Community-Themes.
  - `all_color_schemes.json`: Vollständiger Export aller 34 Farbschemata (HEX-Werte, Zuordnungen).
- `deploy.sh`: Synchronisiert SCSS-/Codeänderungen direkt in die Discourse-Datenbank und leert den Cache.

---

## 🚀 Deployment & Synchronisation

```bash
# W-MAKE Theme (39) auf den VPS deployen:
./deploy.sh

# Spezifisches Theme (z. B. Air Theme 41) deployen:
./deploy.sh 41
```
