<p align="center">
  <img src="assets/ludarp_banner.jpg" alt="LUDARP pyRevit Toolkit for Autodesk Revit" width="100%" />
</p>

<h1 align="center">LUDARP — pyRevit Toolkit for Autodesk Revit</h1>

<p align="center">
  A production-ready pyRevit extension to automate <strong>View Filters &amp; Graphic Overrides</strong>, <strong>Numeric Calculations &amp; CSV Logs</strong>, <strong>Levels &amp; Grids across all 10 Revit Length Units</strong>, and <strong>ISO 19650 Multi-Discipline Views</strong>.
</p>

<p align="center">
  <a href="https://github.com/PRADUL-P/Tools-for-Revit/releases"><img src="https://img.shields.io/badge/Release-v2.2.0-007ACC?style=for-the-badge&amp;logo=github" alt="Release v2.2.0" /></a>
  <img src="https://img.shields.io/badge/Revit-2021--2025%2B-186BD6?style=for-the-badge" alt="Autodesk Revit 2021-2025+" />
  <img src="https://img.shields.io/badge/Platform-pyRevit%20(IronPython)-0F172A?style=for-the-badge" alt="pyRevit" />
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-10B981?style=for-the-badge" alt="MIT License" /></a>
  <a href="https://github.com/PRADUL-P/Tools-for-Revit/issues"><img src="https://img.shields.io/badge/Issues-Welcome-F59E0B?style=for-the-badge" alt="Issues Welcome" /></a>
</p>

<p align="center">
  <a href="#-ribbon-overview">Ribbon Overview</a> •
  <a href="#-tool-catalog-at-a-glance">Tool Catalog</a> •
  <a href="#-detailed-tool-guide">Detailed Tool Guide</a> •
  <a href="#-upcoming-tools-in-testing-phase">Upcoming Tools</a> •
  <a href="#-releases--version-history">Releases</a> •
  <a href="#-installation">Installation</a> •
  <a href="Toolkit_Documentation.md">Full Manual</a>
</p>

---

## 🖥️ Ribbon Overview

<p align="center">
  <img src="assets/ribbon_overview.png" alt="LUDARP Ribbon Tab inside Autodesk Revit" width="100%" />
</p>

The **LUDARP** tab organizes 12 production tools across four panels — **Calculator**, **FilterOverride**, **Levels &amp; Grids**, and **Views** — each with custom unified `96×96` ribbon icons, categorized view pickers, and transaction-safe Revit API execution.

---

## ✨ Key Highlights

- **📂 Smart Categorized Pickers**: Views and View Templates are grouped cleanly (`Floor Plans`, `Elevations`, `3D Views` instead of raw `ThreeD`), making large-project selection fast.
- **🔢 Natural Alphanumeric Sorting**: Handles sequences cleanly (`Level 1, Level 2 ... Level 10`) instead of broken lexicographical sorting.
- **🌐 ISO 19650 Compliance**: Built-in naming presets for `[Project]-[Role]-[Level]-[Type]-[Seq]` views, plus discipline filtering.
- **📏 Automated Levels &amp; Grids (v2.2)**: Full support for all **10 Revit Length unit types**, shorthand bay/height patterns (`3x3500, 4000`), **inline table cell editing**, and automatic **Dimensions Between Grids / Levels**.
- **📊 Precision Calculation Logging**: Measure from Levels, Dimensions, Spot Elevations, or Pick-Points, convert units live, log history (`%TEMP%\calculator_history.json`), and export structured CSVs.

---

## 🧰 Tool Catalog (At a Glance)

Every released tool on the **LUDARP** ribbon tab:

| Icon | Tool Name | Panel | Version | Summary |
| :---: | :--- | :--- | :---: | :--- |
| <img src="Ludarp.extension/LUDARP.tab/Calculator.panel/Calculator.pushbutton/icon.png" width="32" height="32" alt="Calculator icon" /> | [**Calculator**](#calculator) | Calculator | `v1.2` | Extract, compute (`+ − × ÷`), and convert units from Levels, Dimensions, Spots, or points. |
| <img src="Ludarp.extension/LUDARP.tab/Calculator.panel/History.pushbutton/icon.png" width="32" height="32" alt="Calc History icon" /> | [**Calc History**](#calc-history) | Calculator | `v1.2` | Review calculation timestamps, copy previous results, clear history, and export CSVs. |
| <img src="Ludarp.extension/LUDARP.tab/FilterOverride.panel/CopyBetween.pushbutton/icon.png" width="32" height="32" alt="Copy Between icon" /> | [**Copy Between Views**](#copy-between-views) | FilterOverride | `v1.2` | Synchronize filters, overrides, and visibility states across Views and View Templates. |
| <img src="Ludarp.extension/LUDARP.tab/FilterOverride.panel/Copybytype.pushbutton/icon.png" width="32" height="32" alt="Copy Specific Overrides icon" /> | [**Copy Specific Overrides**](#copy-specific-overrides) | FilterOverride | `v1.2` | Copy chosen graphic overrides (Lines, Fills, Transparency, Halftone) between filters. |
| <img src="Ludarp.extension/LUDARP.tab/FilterOverride.panel/Manage.stack/1_changethetype.pushbutton/icon.png" width="32" height="32" alt="Change Colors icon" /> | [**Change Colors**](#change-colors) | FilterOverride *(Manage)* | `v1.2` | Bulk update projection/cut fill colors and fill patterns across multiple filters. |
| <img src="Ludarp.extension/LUDARP.tab/FilterOverride.panel/Manage.stack/2_duplicate.pushbutton/icon.png" width="32" height="32" alt="Duplicate Filter icon" /> | [**Duplicate Filter**](#duplicate-filter) | FilterOverride *(Manage)* | `v1.2` | Clone parameter filters with categories, rules, and preserved graphic overrides. |
| <img src="Ludarp.extension/LUDARP.tab/FilterOverride.panel/Manage.stack/3_reset.pushbutton/icon.png" width="32" height="32" alt="Reset Filters icon" /> | [**Reset Filters**](#reset-filters) | FilterOverride *(Manage)* | `v1.2` | Clear all graphic overrides from selected filters while keeping them applied to the view. |
| <img src="Ludarp.extension/LUDARP.tab/Levels%20%26%20Grids.panel/LevelCreator.pushbutton/icon.png" width="32" height="32" alt="Level Creator icon" /> | [**Level Creator**](#level-creator-updated-in-v22) | Levels &amp; Grids | `v2.0` | Batch create levels across all 10 units with quick patterns, inline editing, and auto dimensions. |
| <img src="Ludarp.extension/LUDARP.tab/Levels%20%26%20Grids.panel/GridGenerator.pushbutton/icon.png" width="32" height="32" alt="Grid Generator icon" /> | [**Grid Generator**](#grid-generator-updated-in-v22) | Levels &amp; Grids | `v1.2` | Batch create X/Y structural grids across all 10 units with inline editing and bay dimensions. |
| <img src="Ludarp.extension/LUDARP.tab/Levels%20%26%20Grids.panel/GridRename.pushbutton/icon.png" width="32" height="32" alt="Grid Rename icon" /> | [**Grid Rename**](#grid-rename) | Levels &amp; Grids | `v1.0` | Directional auto-sorted (`TCOUNT`-style) grid renumbering with collision-free 2-pass swaps. |
| <img src="Ludarp.extension/LUDARP.tab/Views.panel/ViewsGenerator.pushbutton/icon.png" width="32" height="32" alt="Views Generator icon" /> | [**Views Generator**](#views-generator) | Views | `v1.2` | Generate Floor Plans &amp; RCPs across 6 disciplines with ISO 19650 naming presets. |
| <img src="Ludarp.extension/LUDARP.tab/Views.panel/ViewsRenamer.pushbutton/icon.png" width="32" height="32" alt="Views Renamer icon" /> | [**Views Renamer**](#views-renamer) | Views | `v1.2` | Batch rename views with natural sorting, discipline filters, and ISO 19650 rules. |

---

## 🛠️ Detailed Tool Guide

### 🧮 Calculator Panel

#### <img src="Ludarp.extension/LUDARP.tab/Calculator.panel/Calculator.pushbutton/icon.png" width="28" height="28" alt="Calculator icon" /> Calculator
*Extract and convert numeric data directly inside Revit.*
- **Sources:** Supports Levels, Dimensions, Spot Elevations, and interactive Pick-Points.
- **Operations &amp; Output:** Perform arithmetic (`A - B`, `A + B`, `A * B`, `A / B`), convert between units (`m`, `cm`, `mm`, `ft`, `ft-in`), copy results to clipboard, and automatically record every run to history.

#### <img src="Ludarp.extension/LUDARP.tab/Calculator.panel/History.pushbutton/icon.png" width="28" height="28" alt="Calc History icon" /> Calc History
*Review calculation logs and export structured CSV reports.*
- **Features:** Reads `%TEMP%\calculator_history.json` to display past timestamps, operands, operators, and converted outputs. Supports one-click clipboard copy, history clearing, and CSV export with separate element and numeric columns.

---

### 📂 FilterOverride Panel

#### <img src="Ludarp.extension/LUDARP.tab/FilterOverride.panel/CopyBetween.pushbutton/icon.png" width="28" height="28" alt="Copy Between Views icon" /> Copy Between Views
*Synchronize View Filters and Graphic Overrides across Views and View Templates.*
1. Pick the **SOURCE** View or View Template.
2. Select one or more **TARGET** Views/Templates via the categorized picker.
3. Choose the filters to synchronize.
- **Capabilities:** Adds missing filters, copies colors/lines/patterns, and preserves filter visibility states.

#### <img src="Ludarp.extension/LUDARP.tab/FilterOverride.panel/Copybytype.pushbutton/icon.png" width="28" height="28" alt="Copy Specific Overrides icon" /> Copy Specific Overrides
*Granular property transfer between parameter filters in a view.*
1. Pick the **TARGET** View or Template.
2. Pick the **SOURCE** Filter whose graphic style you want to copy.
3. Select one or more **TARGET** Filters and choose specific properties (Projection/Cut Lines, Fills, Transparency, Halftone).

---

### ⚙️ Management Stack *(FilterOverride)*

#### <img src="Ludarp.extension/LUDARP.tab/FilterOverride.panel/Manage.stack/1_changethetype.pushbutton/icon.png" width="28" height="28" alt="Change Colors icon" /> Change Colors
*Bulk update filter colors and fill patterns in seconds.*
- Select a target View/Template, pick filters, choose **Fills** or **Lines**, pick a new color via Windows Color Picker, and optionally assign a Fill Pattern.

#### <img src="Ludarp.extension/LUDARP.tab/FilterOverride.panel/Manage.stack/2_duplicate.pushbutton/icon.png" width="28" height="28" alt="Duplicate Filter icon" /> Duplicate Filter
*Clone parameter filters cleanly without re-creating rules.*
- Pick a source View/Template and filter, enter the new filter name, and duplicate it along with its categories, rules, and existing overrides.

#### <img src="Ludarp.extension/LUDARP.tab/FilterOverride.panel/Manage.stack/3_reset.pushbutton/icon.png" width="28" height="28" alt="Reset Filters icon" /> Reset Filters
*Restore selected filters to project defaults.*
- Clears projection/cut graphic overrides from checked filters in the selected View/Template without removing the filters themselves.

---

### 📏 Levels & Grids Panel

#### <img src="Ludarp.extension/LUDARP.tab/Levels%20%26%20Grids.panel/LevelCreator.pushbutton/icon.png" width="28" height="28" alt="Level Creator icon" /> Level Creator *(Updated in v2.2)*
*Batch create building levels across all 10 Revit Length units with inline preview editing and automatic dimensioning.*
- **Base Datum &amp; Units:** Reference an existing model level or manual elevation; auto-detects project units (`mm`, `cm`, `dm`, `m`, `m-cm`, `ft`, `ft-in`, `in`, `frac in`, `US Survey ft`) with live unit switching and mixed input parsing (`12'-6"`, `3.5m`).
- **Uniform &amp; Shorthand Patterns:** Generate equal stories (`Above +` / `Below -`) or custom sequences via shorthand patterns (`3x3500, 4000, 2x3200`).
- **Flexible Naming:** Numeric or Alphabetic sequences, configurable Start &amp; Step (including negative basements), Zero Padding (`01, 02`), Prefix/Suffix, `Skip I, O`, optional `+ Elev` tag, and automatic duplicate name resolution.
- **Inline Preview Editing &amp; Check Controls:** Click **Level Name**, **Absolute Elev**, or **Floor-to-Floor** cells directly inside the preview table, toggle rows via **Use / Check All / Uncheck All**, or restore generated defaults with **↺ Reset Edits**.
- **Auto Dimensions Between Levels:** Optionally place floor-to-floor and overall vertical dimensions directly inside a selected Elevation/Section view (or `All Elevations`), placed on the Left, Right, or Both Sides.

#### <img src="Ludarp.extension/LUDARP.tab/Levels%20%26%20Grids.panel/GridGenerator.pushbutton/icon.png" width="28" height="28" alt="Grid Generator icon" /> Grid Generator *(Updated in v2.2)*
*Batch create orthogonal Vertical (`X`) and Horizontal (`Y`) structural grid systems.*
- **Base Origin Modes:** Start from `(0, 0)` / manual coordinates, click **📍 Pick Point in View**, or align directly to an **Existing Grid**.
- **All 10 Revit Length Units:** Live unit switcher supporting mixed-unit parsing (`20'-6"`, `6.5m`) plus configurable bubble tail overhang and single-axis fallback length.
- **Equal &amp; Pattern Bays:** Generate uniform bays or custom structural intervals (`3x6000, 4500, 2x5000`).
- **Inline Preview Editing &amp; Dimensions Between Grids:** Edit **Grid Name**, **Position**, or **Bay / Delta** cells inline (`Use / Check All / Uncheck All / ↺ Reset Edits`) and optionally place continuous bay-by-bay + overall dimension chains in any Plan view (`Top`/`Bottom`, `Left`/`Right`, or `Both Sides`).
- **Interactive Guide:** Includes hover tooltips on every input and a built-in **❓ Field Guide &amp; How to Use** window.

#### <img src="Ludarp.extension/LUDARP.tab/Levels%20%26%20Grids.panel/GridRename.pushbutton/icon.png" width="28" height="28" alt="Grid Rename icon" /> Grid Rename
*Renumber structural and architectural grids cleanly using spatial coordinates.*
- **Features:** Directional sorting (`Left -> Right`, `Right -> Left`, `Bottom -> Top`, `Top -> Bottom`), numeric or alphabetic sequencing with custom prefix/suffix, and collision-free 2-pass renaming.

---

### 👁️ Views Panel

#### <img src="Ludarp.extension/LUDARP.tab/Views.panel/ViewsGenerator.pushbutton/icon.png" width="28" height="28" alt="Views Generator icon" /> Views Generator
*Create Floor Plans and Reflected Ceiling Plans across multiple disciplines simultaneously.*
- **Features:** Multi-level and multi-view-type selection across Architecture, Structure, Mechanical, Electrical, Plumbing, and Coordination disciplines, backed by 6 naming presets including **ISO 19650** (`[Project]-[Role]-[Level]-[Type]-[Seq]`).

#### <img src="Ludarp.extension/LUDARP.tab/Views.panel/ViewsRenamer.pushbutton/icon.png" width="28" height="28" alt="Views Renamer icon" /> Views Renamer
*Interactive bulk view renaming workbench.*
- **Features:** Live discipline and view-type filters, natural alphanumeric sorting, ISO 19650 token builders, custom Find/Replace overrides, and live rename previews before committing.

---

## 🚧 Upcoming Tools (In Testing Phase)

The following **15 tools** are actively developed and verified inside the **testing extension (`BIMToolkit.tab`)** before graduating into upcoming **LUDARP** releases:

| Icon | Tool | Panel | Status | Key Capability |
| :---: | :--- | :--- | :---: | :--- |
| <img src="assets/upcoming_icons/AutoDimension.png" width="28" height="28" alt="Auto Dimension icon" /> | **Auto Dimension &amp; Complete Detailing** | Detailing | Testing | 4-tier global chains, wall opening chains, line/arc detailing, and `SubTransaction` safety. |
| <img src="assets/upcoming_icons/FilterCreator.png" width="28" height="28" alt="Filter Creator icon" /> | **Filter Creator** | FilterOverride | Testing | Auto-detect worksets, 7 discipline presets, custom multi-category rule builder &amp; view assignment. |
| <img src="assets/upcoming_icons/WorksetCreator.png" width="28" height="28" alt="Workset Creator icon" /> | **Workset Creator &amp; Editor** *(v1.1)* | Worksets | Testing | Inline editable create queue + **Edit Existing Worksets** tab (2-pass rename &amp; visibility defaults). |
| <img src="assets/upcoming_icons/AttachLink.png" width="28" height="28" alt="Attach Link icon" /> | **Attach Link** | Links | Testing | Store web URLs or local files (`PDF`, `DOCX`, `XLSX`, `DWG`) via Extensible Storage. |
| <img src="assets/upcoming_icons/OpenLink.png" width="28" height="28" alt="Open Link icon" /> | **Open Link** | Links | Testing | Launch attached URLs or local specification files directly from selected elements. |
| <img src="assets/upcoming_icons/PlaceLinkNote.png" width="28" height="28" alt="Place Link Note icon" /> | **Place Link Note** | Links | Testing | Place annotation notes bound to linked elements directly on views or sheets. |
| <img src="assets/upcoming_icons/LinkManager.png" width="28" height="28" alt="Link Manager icon" /> | **Link Manager** | Links | Testing | Audit all linked Families and Text Notes across Active View or Entire Project. |
| <img src="assets/upcoming_icons/ExportPDFWithLinks.png" width="28" height="28" alt="Export PDF With Links icon" /> | **Export PDF With Links** | Links | Testing | Export Sheets with clickable `/Subtype /Link` PDF boxes + auto `file-exported.py` hook. |
| <img src="assets/upcoming_icons/InspectParams.png" width="28" height="28" alt="Parameter Inspector icon" /> | **Parameter Inspector** | Inspect | Testing | Extract and sort Instance &amp; Type parameter names, values, storage types, and read-only status. |
| <img src="assets/upcoming_icons/ViewAudit.png" width="28" height="28" alt="View Audit icon" /> | **View Audit** | Inspect | Testing | Detect unplaced views &amp; views missing View Templates with clickable `linkify` jump links. |
| <img src="assets/upcoming_icons/CountElements.png" width="28" height="28" alt="Count Elements icon" /> | **Count Elements** | Model | Testing | Count all physical elements grouped by Category sorted descending across View or Project. |
| <img src="assets/upcoming_icons/SelectCategory.png" width="28" height="28" alt="Select By Category icon" /> | **Select By Category** | Model | Testing | Inspect project categories and select/highlight all matching elements in one click. |
| <img src="assets/upcoming_icons/RenameViews.png" width="28" height="28" alt="Rename Views icon" /> | **Batch Rename: Views** | Utilities | Testing | Bulk Prefix, Suffix, and Find/Replace renaming with natural view sorting. |
| <img src="assets/upcoming_icons/RenameSheets.png" width="28" height="28" alt="Rename Sheets icon" /> | **Batch Rename: Sheets** | Utilities | Testing | Bulk rename &amp; renumber Sheet Names and Sheet Numbers in natural sequence. |
| <img src="assets/upcoming_icons/ReloadTab.png" width="28" height="28" alt="Reload Tab icon" /> | **Reload (`ReloadTab`)** | Utilities | Testing | 1-click `sessionmgr.reload_pyRevit()` utility directly from the ribbon. |

### 📏 Detailing Panel *(Upcoming)*

#### <img src="assets/upcoming_icons/AutoDimension.png" width="28" height="28" alt="Auto Dimension icon" /> Auto Dimension &amp; Complete Detailing
*Automatic multi-tier dimensioning for lines, grids, structure, walls, and openings.*
- **Supported Elements:** Detail/Model Lines &amp; Arcs, Grids, Levels, Reference Planes, Structural Columns, Structural Framing (Beams), Foundations, Walls, Hosted Doors/Windows, and Floors/Slabs.
- **View Support:** Works in Floor Plans, Structural Plans, Ceiling Plans, Sections, Elevations, and Detail/Drafting Views (including rotated/cropped views via view-plane `(u, v)` projection).
- **Complete Multi-Tier Detailing:** Generates non-overlapping outer dimension chains across 4 tiers:
  - **Tier 1:** Member outer faces, wall thicknesses, clear spans, parallel lines, and circular columns.
  - **Tier 2:** Structural centerlines tied to nearest Grids/Levels (highlighting eccentricities).
  - **Tier 3:** Continuous Grid-to-Grid or Level-to-Level datum bays.
  - **Tier 4:** Overall total span.
- **Local / Inline Detailing:** Dedicated opening chains beside walls containing Doors/Windows, line segment lengths, and optional per-element `W × D` callouts on columns/footings.
- **Smart UI &amp; Safety:** 5 detailing presets, **Selection-Based Category Auto-Check** with live element counts, **Check All / Uncheck All** across every group, paper-space offset scaling (`Offset mm × View Scale`), redundant chain suppression, and `SubTransaction` reference pruning.

---

### 📂 FilterOverride Panel *(Upcoming Addition)*

#### <img src="assets/upcoming_icons/FilterCreator.png" width="28" height="28" alt="Filter Creator icon" /> Filter Creator
*Batch create Revit Parameter View Filters from scratch without manual rule configuration.*
- **Workset Auto-Detection:** Scans user worksets and builds `Workset contains ...` filters automatically.
- **1-Click Discipline Presets:** Pre-built filter bundles for Worksets, Architecture, Structure, Mechanical (HVAC), Electrical, Plumbing, and Fire Safety.
- **Custom Rule Builder &amp; Auto-Assign:** Multi-category rule builder with comma-separated batch generation and direct assignment to active views or View Templates.

---

### 🧱 Worksets Panel *(Upcoming)*

#### <img src="assets/upcoming_icons/WorksetCreator.png" width="28" height="28" alt="Workset Creator icon" /> Workset Creator &amp; Editor *(v1.1)*
*Batch create, inline-edit, rename, and set default visibility for Revit worksets in workshared models.*
- **Create Worksets Tab:** Import from 5 industry preset bundles (**ISO 19650 Standard**, **Architecture**, **Structure**, **MEP Building Services**, **Linked Models &amp; References**), multiline paste lists, or manual entry; apply `Find`/`Replace`/Prefix/Suffix/`UPPERCASE` rules; and fine-tune **Final Workset Name** &amp; **Visible** defaults inline with duplicate/invalid-character checking.
- **Edit Existing Worksets Tab:** Load existing model `UserWorkset`s, rename cells inline or batch-format checked rows, toggle **Visible by Default** (`WorksetDefaultVisibilitySettings`), and commit swaps safely via 2-pass `WorksetTable.RenameWorkset` transactions.

---

### 🔗 Links &amp; Hyperlink PDF Panel *(Upcoming)*

- **<img src="assets/upcoming_icons/AttachLink.png" width="22" height="22" alt="Attach Link icon" /> Attach Link** — Attach web URLs (`https://...`) or local specification files (`PDF`, `DOCX`, `XLSX`, `DWG`, `TXT`) to Family Instances, Family Types, or Text Notes via Extensible Storage.
- **<img src="assets/upcoming_icons/OpenLink.png" width="22" height="22" alt="Open Link icon" /> Open Link** — Launch attached web URLs or local files directly from any linked element.
- **<img src="assets/upcoming_icons/PlaceLinkNote.png" width="22" height="22" alt="Place Link Note icon" /> Place Link Note** — Place clickable annotation notes linked to elements directly on drawing views or sheets.
- **<img src="assets/upcoming_icons/LinkManager.png" width="22" height="22" alt="Link Manager icon" /> Link Manager** — Scan the Active View or Entire Project to review all Families and Text Notes with attached links.
- **<img src="assets/upcoming_icons/ExportPDFWithLinks.png" width="22" height="22" alt="Export PDF With Links icon" /> Export PDF With Links (+ Hook)** — Injects clickable `/Subtype /Link` hyperlink rectangles over linked elements &amp; notes on exported PDFs, paired with an automatic `file-exported.py` hook for Revit's native `File &gt; Export &gt; PDF`.

---

### 🔍 Inspect, 🧩 Model &amp; 🛠️ Utilities Panels *(Upcoming)*

- **<img src="assets/upcoming_icons/InspectParams.png" width="22" height="22" alt="Parameter Inspector icon" /> Parameter Inspector** — Extracts sorted Instance &amp; Type parameters (name, formatted value, storage type, read-only flag) for any selected or picked element.
- **<img src="assets/upcoming_icons/ViewAudit.png" width="22" height="22" alt="View Audit icon" /> View Audit** — Audits graphical views not placed on sheets or missing View Templates with clickable pyRevit `linkify` view links.
- **<img src="assets/upcoming_icons/CountElements.png" width="22" height="22" alt="Count Elements icon" /> Count Elements** — Aggregates physical elements by Category sorted descending across Active View or Entire Project.
- **<img src="assets/upcoming_icons/SelectCategory.png" width="22" height="22" alt="Select Category icon" /> Select By Category** — Lists active categories and selects/highlights all matching elements in one click.
- **<img src="assets/upcoming_icons/RenameViews.png" width="22" height="22" alt="Rename Views icon" /> Batch Rename Views &amp; <img src="assets/upcoming_icons/RenameSheets.png" width="22" height="22" alt="Rename Sheets icon" /> Rename Sheets** — Natural-sorted bulk renaming/renumbering (`Prefix`, `Suffix`, `Find &amp; Replace`) for Views, Sheet Names, and Sheet Numbers.
- **<img src="assets/upcoming_icons/ReloadTab.png" width="22" height="22" alt="Reload icon" /> Reload (`ReloadTab`)** — 1-click pyRevit session reload directly from the ribbon.

---

## 📦 Releases & Version History

Browse packaged downloads and full release notes on [GitHub Releases](https://github.com/PRADUL-P/Tools-for-Revit/releases) or view [CHANGELOG.md](CHANGELOG.md).

| Release Tag | Date | Highlights |
| :---: | :---: | :--- |
| [**`v2.2.0`**](https://github.com/PRADUL-P/Tools-for-Revit/releases/tag/v2.2.0) | `2026-12-14` | **Latest:** Upgraded **Level Creator** (all 10 units, `level_engine.py`, inline preview editing, auto dimensions between levels), upgraded **Grid Generator** (inline editing, bay dimensions between grids), full README tool icons gallery, `extension.json`, license, and changelog. |
| [**`v2.1.0`**](https://github.com/PRADUL-P/Tools-for-Revit/releases/tag/v2.1.0) | `2026-12-09` | Added **Grid Generator** (all 10 Revit Length units, bay shorthand patterns, Field Guide) and unified `96×96` icons across all 12 tools. |
| [**`v2.0.0`**](https://github.com/PRADUL-P/Tools-for-Revit/releases/tag/v2.0.0) | `2026-11-02` | Major UI expansion: Added **Levels &amp; Grids** (`Level Creator`, `Grid Rename`) and **Views** (`Views Generator`, `Views Renamer`) panels with ISO 19650 support. |
| [**`v1.6.0`**](https://github.com/PRADUL-P/Tools-for-Revit/releases/tag/v1.6.0) | `2026-06-21` | Added **Calc History** with custom icon, JSON session log, clipboard copy, and CSV export. |
| [**`v1.5.0`**](https://github.com/PRADUL-P/Tools-for-Revit/releases/tag/v1.5.0) | `2026-05-10` | Renamed extension tab to **LUDARP** and expanded **Calculator** with Imperial conversion &amp; richer tooltips. |
| [**`v1.2.0`**](https://github.com/PRADUL-P/Tools-for-Revit/releases/tag/v1.2.0) | `2026-05-10` | Added **Manage** stack (`Change Colors`, `Duplicate Filter`, `Reset Filters`) and categorized picker workflows. |
| [**`v1.0.0`**](https://github.com/PRADUL-P/Tools-for-Revit/releases/tag/v1.0.0) | `2025-08-23` | Initial public release of LUDARP View Filter &amp; Coordinate automation tools. |

---

## 🔹 Installation

### Method 1 — GitHub Releases ZIP *(Recommended for End Users)*
1. Download the latest `LUDARP` archive from the [**Releases Page**](https://github.com/PRADUL-P/Tools-for-Revit/releases).
2. Extract **`Ludarp.extension`** into your pyRevit extensions directory:
   ```text
   %APPDATA%\pyRevit-Master\extensions\Ludarp.extension
   ```
   *(Or your custom extensions path configured under **pyRevit &gt; Settings &gt; Custom Extension Directories**.)*
3. Open Autodesk Revit and click **pyRevit &gt; Reload**.
4. The **LUDARP** tab will appear in your Revit ribbon.

### Method 2 — Git Clone *(Recommended for Easy Updates)*
Clone the repository and add its folder in **pyRevit &gt; Settings &gt; Custom Extension Directories**, or clone `Ludarp.extension` directly:
```bash
git clone https://github.com/PRADUL-P/Tools-for-Revit.git
```
Then add the cloned directory's path in **pyRevit &gt; Settings &gt; Custom Extension Directories** and run **pyRevit &gt; Reload**.

---

## 📁 Repository Structure

```text
Tools-for-Revit/
├── Ludarp.extension/
│   ├── extension.json                 # pyRevit extension manifest
│   └── LUDARP.tab/
│       ├── Calculator.panel/          # Calculator, Calc History
│       ├── FilterOverride.panel/      # Copy Between, Copy Overrides & Manage.stack
│       ├── Levels & Grids.panel/      # Level Creator (+ level_engine.py), Grid Generator, Grid Rename
│       └── Views.panel/               # Views Generator, Views Renamer
├── assets/
│   ├── ludarp_banner.jpg              # Hero banner
│   ├── ribbon_overview.png            # Live Revit ribbon screenshot
│   └── upcoming_icons/                # 96x96 icons for Testing / Upcoming BIMToolkit tools
├── .github/ISSUE_TEMPLATE/            # Bug report & feature request forms
├── README.md                          # Repository overview & icon catalog
├── Toolkit_Documentation.md           # Step-by-step operator manual
├── CHANGELOG.md                       # Complete release changelog
├── CONTRIBUTING.md                    # Developer guidelines (IronPython 2.7 / Revit API)
└── LICENSE                            # MIT License
```

---

## 📖 Documentation &amp; Support

- **Operator Manual (Markdown):** [Toolkit_Documentation.md](Toolkit_Documentation.md)
- **Extended Guides &amp; Video Walkthroughs:** [Google Docs Guide](https://docs.google.com/document/d/1nRQzLRm3OhiO2Sk9U9_LbsX1GeMMbyRr5TSLWfxd8Bk/edit?usp=sharing)
- **Bug Reports &amp; Feature Ideas:** [Open a GitHub Issue](https://github.com/PRADUL-P/Tools-for-Revit/issues/new/choose)
- **Contributing:** Read [CONTRIBUTING.md](CONTRIBUTING.md) before submitting a Pull Request.

---

## 👤 Author &amp; License

- **Author:** PRADUL P ([GitHub](https://github.com/PRADUL-P))
- **Current Release:** `v2.2.0` (`2026-12-14`)
- **Platform:** Autodesk Revit &amp; pyRevit (`IronPython 2.7`)
- **License:** [MIT License](LICENSE)

---
<p align="center"><em>Developed with ❤️ for BIM Efficiency.</em></p>
