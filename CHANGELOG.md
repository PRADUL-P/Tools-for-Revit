# Changelog

All notable changes to the **LUDARP PyRevit Toolkit** are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and released milestones correspond to annotated Git tags and [GitHub Releases](https://github.com/PRADUL-P/Tools-for-Revit/releases).

---

## [Unreleased] — Testing Phase (`BIMToolkit`)

Active tools being tested before graduating into upcoming **LUDARP** releases:
- **Auto Dimension & Complete Detailing**: 4-tier non-overlapping dimension chains, local door/window opening chains, selection-based category auto-check, Check All / Uncheck All controls, `SubTransaction` reference pruning, and view-plane `(u, v)` rotation support.
- **Filter Creator**: Workset auto-detection, 7 discipline presets, multi-category rule builder, and direct view/template assignment.
- **Workset Creator & Editor (v1.1)**: Batch create worksets from 5 presets / multiline paste with `Find`/`Replace`/Prefix/Suffix modifiers, inline queue editing, smart Link/CAD default visibility, plus an **Edit Existing Worksets** tab for safe 2-pass renaming and default view visibility toggles.
- **Hyperlink & Smart PDF Suite** (`Attach Link`, `Open Link`, `Place Link Note`, `Link Manager`, `Export PDF With Links` + `file-exported.py` hook).
- **Inspect & Model QA** (`Parameter Inspector`, `View Audit` with clickable `linkify` views, `Count Elements`, `Select By Category`).
- **Utilities** (`Batch Rename Views & Sheets` with natural alphanumeric sorting, 1-click `Reload`).

---

## [2.2.0] — 2026-12-14

### Added
- **Level Creator (`v2.0` / Engine Upgrade):**
  - Pure-Python geometry & formatting engine ([`level_engine.py`](Ludarp.extension/LUDARP.tab/Levels%20%26%20Grids.panel/LevelCreator.pushbutton/level_engine.py)) supporting all **10 Revit Length units** (`mm`, `cm`, `dm`, `m`, `m-cm`, `ft`, `ft-in`, `in`, `frac-in`, `US Survey ft`) with live unit switching and mixed-unit input parsing (`12'-6"`, `3.5m`).
  - **Inline Preview Editing**: Edit Level Name, Absolute Elevation, or Floor-to-Floor cells directly in the preview table (`Use` / `Check All` / `Uncheck All` / `↺ Reset Edits`).
  - **Auto Dimensions Between Levels**: Optional automatic floor-to-floor and overall elevation dimensions placed inside chosen Elevation/Section views (`Left`, `Right`, or `Both Sides`).
- **Grid Generator (`v1.2` Upgrade):**
  - **Inline Preview Editing**: Edit X/Y Grid Names, Axis Positions, or Bay Spacing inline (`Use` / `Check All` / `Uncheck All` / `↺ Reset Edits`).
  - **Auto Dimensions Between Grids**: Place continuous bay-by-bay and overall dimension strings across any Floor/Structural Plan view (`Top`/`Bottom` for X grids, `Left`/`Right` for Y grids, or `Both Sides`).
- **Repository & Documentation Polish:**
  - Embedded custom `96x96` tool icons across every released and upcoming tool in [`README.md`](README.md), added promotional hero banner & ribbon screenshot, `extension.json`, `LICENSE`, `CHANGELOG.md`, `CONTRIBUTING.md`, `.gitignore`, and GitHub issue templates.

---

## [2.1.1] — 2026-12-09

### Added
- Added detailed **Upcoming Tools (In Testing Phase)** roadmap covering `Auto Dimension`, `Filter Creator`, `Workset Creator`, `Links & Smart PDF`, `Inspect`, `Model`, and `Utilities` in [`README.md`](README.md) and [`Toolkit_Documentation.md`](Toolkit_Documentation.md).

---

## [2.1.0] — 2026-12-09

### Added
- **Grid Generator** (`Levels & Grids` panel): Orthogonal Vertical (X) and Horizontal (Y) structural grid generation across all 10 Revit Length unit types, uniform spacing & custom bay shorthand patterns (`3x6000, 4500`), origin modes (`(0,0)`, Pick Point, Align to Existing Grid), configurable bubble tail overhang, hover tooltips, and built-in **Field Guide & How to Use** window.
- Unified `96x96` custom dark-navy ribbon icons across all **12 tools** on the **LUDARP** tab.

---

## [2.0.0] — 2026-11-02

### Added
- **Levels & Grids Panel**: Initial **Level Creator** and **Grid Rename** (directional geometric auto-sorting with safe 2-pass renaming).
- **Views Panel**:
  - **Views Generator**: Multi-discipline Floor Plan and RCP creation with 6 naming presets including ISO 19650 (`[Project]-[Role]-[Level]-[Type]-[Seq]`).
  - **Views Renamer**: Interactive view rename workbench with natural alphanumeric sorting (`Level 1, 2 ... 10`), discipline filtering, and ISO 19650 automation.

---

## [1.6.0] — 2026-06-21

### Added
- **Calc History** (`Calculator` panel): Custom `icon.png`, recent calculation history table (`%TEMP%\calculator_history.json`), result clipboard copying, log clearing, and structured CSV export.
- Integrated automatic calculation logging inside **Calculator**.

---

## [1.5.0] — 2026-05-10

### Changed
- Renamed ribbon tab to **LUDARP** and renamed Elevation Calculator to **Calculator** with Imperial unit support and expanded `bundle.yaml` tooltips.

---

## [1.2.0] — 2026-05-10

### Added & Changed
- Added **Calculator** panel and initial Elevation Calculator.
- Standardized **FilterOverride** panel and **Manage** stack (`Change Colors`, `Duplicate Filter`, `Reset Filters`) with categorized view pickers, internal code docstrings, and practical documentation examples.

---

## [1.1.0] — 2025-09-07

### Changed
- Resolved view template issues and expanded step-by-step tool documentation.

---

## [1.0.0] — 2025-08-23

### Added
- Initial public release of the **LUDARP** pyRevit Filter & Coordinate automation scripts on GitHub.

[Unreleased]: https://github.com/PRADUL-P/Tools-for-Revit/compare/v2.2.0...HEAD
[2.2.0]: https://github.com/PRADUL-P/Tools-for-Revit/compare/v2.1.0...v2.2.0
[2.1.1]: https://github.com/PRADUL-P/Tools-for-Revit/compare/v2.1.0...3db725e
[2.1.0]: https://github.com/PRADUL-P/Tools-for-Revit/compare/v2.0.0...v2.1.0
[2.0.0]: https://github.com/PRADUL-P/Tools-for-Revit/compare/v1.6.0...v2.0.0
[1.6.0]: https://github.com/PRADUL-P/Tools-for-Revit/compare/v1.5.0...v1.6.0
[1.5.0]: https://github.com/PRADUL-P/Tools-for-Revit/compare/v1.2.0...v1.5.0
[1.2.0]: https://github.com/PRADUL-P/Tools-for-Revit/compare/v1.1.0...v1.2.0
[1.1.0]: https://github.com/PRADUL-P/Tools-for-Revit/compare/v1.0.0...v1.1.0
[1.0.0]: https://github.com/PRADUL-P/Tools-for-Revit/releases/tag/v1.0.0
