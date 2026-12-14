# 📘 LUDARP PyRevit Toolkit

**Author:** PRADUL P  
**Date:** 2026-12-14  
**Version:** 2.2  

---

## 1. Introduction
This toolkit provides a professional suite of pyRevit tools to manage, synchronize, duplicate, and reset Revit filter overrides efficiently. It features a versatile Calculator panel for extracting, calculating, logging, and converting numeric data, alongside powerful automation panels for Levels & Grids generation and Multi-Discipline Views management following international BIM standards (ISO 19650). It empowers users to maintain rigorous graphic standards, optimize view workflows, and ensure model quality across complex project environments.

---

## 2. Toolbar Overview
The tools are organized under the **LUDARP** tab in the pyRevit ribbon across four primary panels: **FilterOverride**, **Calculator**, **Levels & Grids**, and **Views**.

| Tool Name | Panel / Stack | Description |
| :--- | :--- | :--- |
| **Copy Between** | FilterOverride | Synchronize filters/overrides between source and multiple target views. |
| **Copy Overrides** | FilterOverride | Granularly copy specific properties (Lines, Fills, etc.) from one filter to another. |
| **Change Colors** | FilterOverride (Manage) | Bulk update colors and fill patterns for multiple filters. |
| **Duplicate** | FilterOverride (Manage) | Clone parameter filters along with their categories and rules. |
| **Reset** | FilterOverride (Manage) | Clear all overrides to return filters to project default settings. |
| **Calculator** | Calculator | Extract and convert numeric data from levels, dimensions, or points. |
| **Calc History** | Calculator | View recent calculation history, copy previous results, and export to CSV. |
| **Level Creator** | Levels & Grids | Batch create levels across all 10 Revit Length units with quick patterns and flexible naming. |
| **Grid Generator** | Levels & Grids | Batch create orthogonal X & Y grids with uniform/custom bays across all 10 Revit unit types. |
| **Grid Rename** | Levels & Grids | Renumber structural/architectural grids based on geometric coordinates (X/Y). |
| **Views Generator** | Views | Generate floor and ceiling plans for Architecture, Structure, MEP, and Coordination. |
| **Views Renamer** | Views | Interactive view rename center with natural sorting, pattern rules, and ISO 19650. |

---

## 3. Scripts and Procedures

### 3.1 Change Colors
**Purpose:** Bulk update colors and fill patterns of filters in a view or template.  
**Procedure:**
1. Select the target view or template.
2. Pick filters to modify.
3. Choose properties to override: **Fills** or **Lines**.
4. Select a new color via the Windows Color Picker.
5. Pick a new fill pattern (if modifying fills).  
**Example:** Change Wall foreground fill to "Solid Red" and Door cut lines to "Black" in the *First Floor Plan*.

### 3.2 Copy Between Views
**Purpose:** Transfer selected filters and their overrides from a source view to multiple targets.  
**Procedure:**
1. Select the **Source** view or template.
2. Select one or more **Target** views/templates.
3. Choose exactly which filters to copy.  
**Example:** Copy the "Doors_Fire_Rating" filter overrides from the *Ground Floor* template to the *Second Floor* and *Roof Plan* views.

### 3.3 Copy Specific Overrides
**Purpose:** Transfer specific graphic properties (Lines, Fills, Transparency) from a "Source" filter to one or more "Target" filters.  
**Procedure:**
1. Pick the **Target View**.
2. Select the **Source Filter** (the reference style).
3. Select **Target Filters** (the receivers).
4. Select properties to copy: *Projection Lines/Fills, Cut Lines/Fills, Transparency, Halftone, etc.*  
**Example:** Copy only the **Projection Fill** (color and pattern) from the "Structural Walls" filter to the "Architecture Walls" filter.

### 3.4 Duplicate Filter
**Purpose:** Create a perfect clone of an existing parameter filter, preserving all categories and rules.  
**Procedure:**
1. Pick the view containing the source filter.
2. Select the **Source Filter**.
3. Enter a **New Name** for the duplicate.  
**Example:** Duplicate the "Wall Hatch_Global" filter as "Wall Hatch_Zonal_A" in the *General Arrangement* template.

### 3.5 Reset Filters
**Purpose:** Clean up views by removing all graphic overrides from selected filters.  
**Procedure:**
1. Select the target view or template.
2. Pick the filters to be cleared.  
**Example:** Reset the "Door_Highlight" and "Furniture_Override" filters in the *Presentation View*.

### 3.6 Calculator
**Purpose:** Extract numeric data from Revit elements (Levels, Spot Dimensions, Dimensions, etc.) or pick-points, with built-in unit conversion and automatic history logging.  
**Procedure:**
1. Pick a **Level**, **Dimension**, **Spot Dimension**, or **Physical Point** in the model.
2. View the extracted value in the popup.
3. Select **Copy** to save the value to clipboard or **Convert** to change units.  
**Example:** Extract a dimension value or a top-of-footing elevation and copy it directly into a coordination spreadsheet.

### 3.7 Calc History
**Purpose:** View the history of recent calculations, copy previous results, clear the history log, or export the log to a CSV file.  
**Procedure:**
1. Click the **Calc History** button on the ribbon.
2. Review past calculation logs (stored in the system `%TEMP%` directory).
3. Select an entry and click **📋 Copy Result** to copy the result to your clipboard.
4. Click **📤 Export CSV** to export the calculation history to a CSV file with separate columns for element name and values.
5. Click **🧹 Clear All** to wipe the local log.  
**Example:** Export a list of all operations performed today to a CSV spreadsheet for logging or coordination documentation.

### 3.8 Level Creator
**Purpose:** Batch create multiple levels from an existing reference level or manual elevation across all 10 Revit Length unit types (`mm`, `cm`, `dm`, `m`, `m-cm`, `ft`, `ft-in`, `in`, `frac in`, `US Survey ft`), with quick height patterns and customizable naming sequences.  
**Procedure:**
1. Choose **Base Datum** (`From Existing Level` or `Manual Elevation`) and confirm **Input Unit** (auto-detected) and **Revit Level Type**.
2. Select **Uniform Spacing** (`Floor-to-Floor`, `Number of Levels`, `Above (+)` / `Below (-)`) or **Custom Heights / Pattern** (e.g., `3x3500, 4000, 2x3200` or manual rows interpreted as steps or absolute offsets).
3. Configure **Naming Style** (`1, 2, 3` or `A, B, C`), **Start**, **Step**, **Zero Pad**, **Prefix**, **Suffix**, **Skip I, O**, and optional **+ Elev tag**.
4. Review or **edit rows directly** inside the live preview table (`Level Name`, `Absolute Elev`, `Floor-to-Floor`, `Use` checkboxes, `Check All / Uncheck All`, `↺ Reset Edits`), optionally enable **Add Dimensions Between Levels** (choosing Target Elevation/Section View, Left/Right/Both, `+ Overall`, and Style), and click **Create Levels**.  
**Example:** Generate `Level 02` through `Level 15` with `3.50 m` floor-to-floor spacing (or `11'-6"` in imperial) and `Pad = 2` above `Level 01`.

### 3.9 Grid Generator
**Purpose:** Batch create complete orthogonal Vertical (X) and Horizontal (Y) structural grid systems from an origin, picked plan point, or existing grid, supporting all 10 Revit Length unit types (`mm`, `cm`, `dm`, `m`, `m-cm`, `ft`, `ft-in`, `in`, `frac in`, `US Survey ft`).

#### Field & Term Definitions:
- **Base Origin (`Coordinates / Pick` vs `From Existing Grid`):** Defines where Grid 1 / Grid A begins. Use **Coordinates / Pick** to type `Start X` / `Start Y` or click **📍 Pick Point in View**, or **From Existing Grid** to align directly to an existing project grid.
- **Input Unit:** Auto-detects the active Revit project unit on open and allows switching between all 10 Revit Length units (converting values automatically). Mixed inputs like `20'-6"` or `6.5m` are also supported.
- **Revit Grid Type:** Selects the grid bubble family style (e.g., `1/4" Bubble`, `6.5mm Bubble`).
- **Overhang:** Extra tail length extending *past* the outermost intersecting perpendicular grids so grid bubbles sit cleanly outside the building footprint (e.g., if Y grids span `0'` to `80'` and Overhang is `10'`, X grids draw from `-10'` to `90'`).
- **Single-Axis Len:** Fallback total grid line length used when generating *only* Vertical grids or *only* Horizontal grids (or when the perpendicular axis has only 1 grid).
- **Axes to Generate:**
  - **Vertical Grids (Along X):** Grid lines running North–South (bottom to top), spaced horizontally along X (typically numbered `1, 2, 3...`).
  - **Horizontal Grids (Along Y):** Grid lines running East–West (left to right), spaced vertically along Y (typically lettered `A, B, C...`).
- **Include grid at start (0 offset):** Places a grid directly at `Start X` / `Start Y`. Keep checked when creating a new layout; uncheck when extending bays from an existing grid to avoid overlapping it.
- **Spacing Mode (`Uniform` vs `Custom Bays / Pattern`):** Repeat one equal bay spacing `N` times, or define variable structural bay widths using Quick Patterns (e.g. `3x6000, 4500, 2x5000` or `3x20'-0", 15'-6"`) or manual rows with custom sub-grid names (`1A`).
- **Array Direction:** Controls whether bays advance `+X / -X` (Left↔Right) or `+Y / -Y` (Bottom↔Top).
- **Naming Style (`1, 2, 3` / `A, B, C`), Start, Step, Prefix, Suffix, Skip I/O:** Configures numbering/lettering sequences; `Skip I, O` avoids `I` and `O` per structural drafting standards.
- **Auto-adjust duplicate names:** Automatically renames colliding names like `1` → `1 (2)` instead of skipping them.

#### Procedure (How to Use):
1. Set **Base Origin** (keep `(0,0)`, click **📍 Pick Point in View**, or select an **Existing Grid**).
2. Confirm **Input Unit**, **Revit Grid Type**, **Overhang**, and **Single-Axis Len**.
3. Enable X and/or Y axes and configure **Uniform Spacing** or **Custom Bays / Pattern** + naming options on each tab.
4. Review or **edit rows directly** inside the **Computed Grids Preview** table (`Grid Name`, `Position`, `Bay / Delta`, `Use` checkboxes, `Check All / Uncheck All`, `↺ Reset Edits`), optionally enable **Add Dimensions Between Grids** (choosing Plan View, X/Y placement sides, `+ Overall`, and Style), and click **Create Grids**.
5. Generates all grids (across project level vertical extents) and optional grid dimensions in a single transaction.  
**Example:** Create a 5×4 orthogonal grid (`1–5` at `20'-0"` spacing along X, `A–D` at `20'-0"` spacing along Y) with `10'-0"` overhang around the perimeter.

### 3.10 Grid Rename
**Purpose:** Directionally sort and rename structural and architectural grid lines in one pass.  
**Procedure:**
1. Pick the sorting direction: **Left to Right (X-axis)**, **Top to Bottom (Y-axis)**, or **Auto-Detect**.
2. Specify the **Prefix**, **Starting Index** (e.g. 1 or A), and optional padding.
3. Review the renumbering table in the live preview.
4. Click **Rename Grids** to execute a safe 2-pass transaction (preventing Revit duplicate grid name errors).  
**Example:** Renumber all horizontal grids from top to bottom as Grids A, B, C, D...

### 3.11 Views Generator
**Purpose:** Rapidly generate floor and ceiling plans for selected building levels across any combination of disciplines.  
**Procedure:**
1. Select target levels and plan types (Floor Plan, Ceiling Plan).
2. Choose target disciplines: **Architecture**, **Structure**, **Mechanical**, **Electrical**, **Plumbing**, **Coordination**.
3. Choose a naming convention preset (including **ISO 19650**: `[Project]-[Role]-[Level]-[Type]-[Seq]`).
4. Optionally customize prefixes, suffixes, or casing (UPPERCASE).
5. Click **Generate Views** to create all plans instantly.  
**Example:** Create Electrical and Mechanical ceiling plans for Levels 01 to 05 named per ISO 19650 standards.

### 3.12 Views Renamer
**Purpose:** Interactive control center for filtering, searching, natural-sorting, and batch-renaming project views.  
**Procedure:**
1. Filter views by discipline (Arch, Struct, MEP) or view type.
2. Select views with natural human sorting (ensuring Level 1, Level 2 ... Level 10 appear in numerical sequence).
3. Choose renaming mode: **ISO 19650** format (with auto-detected or custom level, type, role, and sequence codes), **Prefix/Suffix**, or **Find and Replace**.
4. Review changes in the live rename preview table before committing.
5. Click **Apply Renaming** to batch update view names.  
**Example:** Standardize all existing MEP views to ISO 19650 naming conventions with auto-detected roles and levels.

---

## 4. Upcoming Tools (In Testing Phase)

The tools listed below are currently maintained and tested inside `testing.extension` (`BIMToolkit.tab`) ahead of graduation into the **LUDARP** release branch:

| Tool Name | Panel (Testing) | Summary |
| :--- | :--- | :--- |
| **Auto Dimension** | Detailing | Complete multi-tier & local detailing dimensions for lines, grids, structure, walls, and openings. |
| **Filter Creator** | FilterOverride | Batch create Revit Parameter View Filters from worksets, discipline presets, or custom rules. |
| **Workset Creator** | Worksets | Batch create worksets from ISO 19650 / discipline presets, pasted text, or manual input. |
| **Attach Link** | Links | Attach web URLs or local files (PDF/DOCX/DWG) to Families, Types, or Text Notes. |
| **Open Link** | Links | Launch attached URLs or documents directly from selected Revit elements or Text Notes. |
| **Place Link Note** | Links | Place clickable linked annotation notes on drawing views or sheets. |
| **Link Manager** | Links | Scan Active View or Entire Project to list all Families and Text Notes with attached links. |
| **Export PDF With Links** | Links | Export sheets to PDF with clickable `/Subtype /Link` hyperlink overlays (+ `file-exported.py` hook). |
| **Parameter Inspector** | Inspect | Display sorted Instance and Type parameter tables (values, storage types, read-only flags). |
| **View Audit** | Inspect | Identify unplaced graphical views and views without View Templates with clickable links. |
| **Count Elements** | Model | Count and rank all physical model elements by Category in Active View or Entire Project. |
| **Select By Category** | Model | Highlight/select all elements belonging to any category in Active View or Entire Project. |
| **Batch Rename (Views / Sheets)** | Utilities | Bulk rename views and rename/renumber sheets with Prefix, Suffix, or Find & Replace. |
| **Reload (`ReloadTab`)** | Utilities | 1-click pyRevit session reload button directly from the ribbon. |

### 4.1 Auto Dimension & Complete Detailing
**Purpose:** Automatically generate complete, non-overlapping architectural and structural dimension chains when selecting lines, grids, levels, reference planes, columns, beams, foundations, walls, doors/windows, and floors/slabs.  
**Key Features:**
- **Multi-View Support:** Operates in View `(u, v)` coordinates across Floor Plans, Structural Plans, Ceiling Plans, Sections, Elevations, and Detail/Drafting Views (including rotated and cropped views).
- **Orthogonal & Aligned Axes:** Auto-detects Horizontal (`↔`), Vertical (`↕`), and Angled/Aligned (`↗`) directions.
- **4-Tier Global Stack:** Creates Tier 1 (Member Faces, Wall Thicknesses, Clear Spans & Parallel Lines), Tier 2 (Structural Centers & Grid Ties), Tier 3 (Grid/Level Datum Bays), and Tier 4 (Overall Total Span) with automatic suppression of redundant identical chains.
- **Local / Inline Detailing:** Places wall opening chains alongside walls containing Doors/Windows, dimensions single/collinear Detail or Model Line segments, and optionally adds `W × D` callouts per Column/Footing.
- **Selection-Based Auto-Check & Check All / Uncheck All:** Automatically detects categories present in the current selection (including hosted openings inside selected walls), displays live element counts per category, and provides `Check All` / `Uncheck All` controls across every UI section.
- **Scale & API Safety:** Scales offsets in paper-space millimeters (`Offset × View Scale`), selects shortest witness lines, and isolates invalid references with `SubTransaction` fallback pruning.

### 4.2 Filter Creator
**Purpose:** Batch create Revit Parameter View Filters from scratch without manual rule configuration.  
**Key Features:**
- **Model Workset Auto-Detection:** Scans project user worksets and creates `Workset contains ...` filters in one click.
- **Discipline Preset Bundles:** Pre-configured filters for Worksets, Architecture, Structure, Mechanical (HVAC), Electrical, Plumbing, and Fire Safety.
- **Custom Rule Builder & View Assignment:** Multi-category rule builder with batch comma-separated value generation and automatic assignment to the active view or chosen View Templates.

### 4.3 Workset Creator & Editor *(v1.1)*
**Purpose:** Batch create, inline-edit, rename, and configure default visibility for Revit worksets in workshared models.  
**Key Features:**
- **Create Worksets Tab:** Built-in bundles (**ISO 19650 Standard**, **Architecture**, **Structure**, **MEP Building Services**, **Linked Models & References**), multiline paste import, manual entry, `Find`/`Replace`/Prefix/Suffix/`UPPERCASE` formatting, inline preview editing (`Final Workset Name`, `Visible`), and duplicate/invalid character protection.
- **Edit Existing Worksets Tab:** Lists all existing model `UserWorkset`s for inline renaming or batch formatting across checked rows, default view visibility toggling (`WorksetDefaultVisibilitySettings`), and safe 2-pass `WorksetTable.RenameWorkset` updates.

### 4.4 Hyperlink & Smart PDF Suite (`Links` Panel + `file-exported.py` Hook)
**Purpose:** Attach web URLs or local specification files to Revit elements and preserve clickable hyperlinks inside exported PDFs.  
**Key Features:**
- **Attach Link & Open Link:** Stores links on Family Instances, Family Types, or Text Notes (via Extensible Storage), with instant launching in the system browser/viewer.
- **Place Link Note & Link Manager:** Creates clickable annotation notes linked to elements and scans Active View or Entire Project for all linked items.
- **Export PDF With Links & `file-exported.py` Hook:** Injects clickable `/Subtype /Link` PDF annotations onto exported sheets and automatically hooks Revit's default `File > Export > PDF` command.

### 4.5 Model QA & Inspection (`Inspect` & `Model` Panels)
**Purpose:** Rapidly inspect parameters, audit view/sheet organization, and quantify or isolate model elements.  
**Key Features:**
- **Parameter Inspector:** Extracts and sorts all Instance and Type parameters (name, formatted value, storage type, read-only status) into structured pyRevit tables.
- **View Audit:** Finds all graphical views not placed on sheets and views lacking View Templates, with clickable `linkify` navigation.
- **Count Elements & Select By Category:** Aggregates element counts by category across Active View or Entire Project and selects all elements of a chosen category in one click.

### 4.6 Utilities (`Batch Rename` & `Reload`)
**Purpose:** Speed up view/sheet naming adjustments and extension reloading during active BIM workflows.  
**Key Features:**
- **Batch Rename (Views & Sheets):** Applies **Add Prefix**, **Add Suffix**, or **Find and Replace** to naturally sorted views, Sheet Names, or Sheet Numbers with detailed rename logs.
- **Reload (`ReloadTab`):** Triggers `sessionmgr.reload_pyRevit()` in a single ribbon click.

---

## 5. Installation Steps
1. Download and extract the repository into your pyRevit extensions folder:  
   `C:\Users\username\AppData\Roaming\pyRevit-Master\extensions`
2. Open Revit and go to **pyRevit > Reload**.
3. You should now see the **LUDARP** tab in your ribbon.

---

## 6. Usage Tips
- **Template Focus:** Always perform bulk updates on **View Templates** to ensure changes propagate throughout the project.
- **Selective Overrides:** Use *Copy Specific Overrides* to update styles without overwriting existing transparency or halftone settings.
- **Natural Sorting:** Use *Views Renamer* to organize views logically in numerical sequence rather than default alphabetical order.
- **Reloading:** After updating the extension, click **pyRevit > Reload** to refresh the ribbon icons and titles.

---

## 7. Revision History
- **1.0 (2025-08-17):** Initial documentation.
- **1.1 (2025-09-07):** Added detailed step-by-step procedures and examples.
- **1.2 (2026-05-10):** Renamed tab to **FilterOverride** and restructured tools into the **Manage** stack.
- **1.5 (2026-05-10):** Major Update: Renamed Tab to **LUDARP**, added the **Calculator** tool, and added detailed internal code documentation.
- **1.6 (2026-06-21):** Added the **Calc History** tool to log recent calculations and export them to CSV.
- **2.0 (2026-11-02):** Major Release: Added **Levels & Grids** panel (`Level Creator`, `Grid Rename`) and **Views** panel (`Views Generator`, `Views Renamer` with natural sorting and ISO 19650 naming standards).
- **2.1 (2026-12-09):** Added **Grid Generator** to the **Levels & Grids** panel with full orthogonal X/Y generation, all 10 Revit Length unit types, quick bay patterns, pick-point/reference-grid support, built-in Field Guide, and complete UI field documentation.
- **2.1.1 (2026-12-09):** Added comprehensive **Upcoming Tools (In Testing Phase)** catalog documenting `Auto Dimension`, `Filter Creator`, `Workset Creator`, `Links & PDF Hyperlink Suite`, `Inspect`, `Model`, and `Utilities` tools.
- **2.2 (2026-12-14):** Upgraded **Level Creator** with `level_engine.py`, all 10 Revit Length units, quick height patterns, full naming controls, and **inline preview editing**; added **inline preview editing** + automatic **Add Dimensions Between Grids / Levels** across both **Grid Generator** and **Level Creator**; updated **Workset Creator & Editor (v1.1)** in Testing Phase docs.

---
*Developed with ❤️ for BIM Efficiency.*
