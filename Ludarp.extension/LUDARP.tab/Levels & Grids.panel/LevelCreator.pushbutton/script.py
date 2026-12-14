# -*- coding: utf-8 -*-
"""
Level Creator - LUDARP / BIMToolkit
Batch create multiple levels from an existing reference level or manual elevation.
Supports all 10 Revit Length unit types (mm, cm, dm, m, m-cm, ft, ft-in, in, frac-in, US Survey ft),
uniform spacing, custom height lists, quick patterns (e.g. '3x3500, 4000, 2x3200'),
flexible numeric/alphabetic naming (start, step, zero-pad, prefix, suffix, skip I/O, elevation tags),
and live duplicate handling.
"""
from __future__ import division

__title__ = "Level Creator"
__author__ = "PRADUL P"

import clr
clr.AddReference("PresentationFramework")
clr.AddReference("PresentationCore")
clr.AddReference("WindowsBase")

import os
import sys
from System.Windows import Visibility, UIElement, RoutedEventHandler
from System.Windows.Controls import CheckBox, TextBox
from System.Windows.Input import Key, KeyEventHandler, Keyboard
from System.Windows.Markup import XamlReader
from pyrevit import revit, DB, forms, script

_HERE = os.path.dirname(__file__)
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import level_engine as eng

doc = revit.doc
output = script.get_output()


def detect_project_unit_index(revit_doc):
    """Auto-detect active Revit project length unit across Revit 2020-2026+."""
    if revit_doc is None:
        return 0
    try:
        units = revit_doc.GetUnits()
        if hasattr(DB, "SpecTypeId") and hasattr(DB, "UnitTypeId"):
            fo = units.GetFormatOptions(DB.SpecTypeId.Length)
            uid = fo.GetUnitTypeId()
            mapping = [
                ("Millimeters", "mm"),
                ("Centimeters", "cm"),
                ("Decimeters", "dm"),
                ("Meters", "m"),
                ("MetersCentimeters", "m_cm"),
                ("Feet", "ft"),
                ("FeetFractionalInches", "ft_in"),
                ("Inches", "in"),
                ("FractionalInches", "frac_in"),
                ("UsSurveyFeet", "us_ft"),
            ]
            for attr, key in mapping:
                uobj = getattr(DB.UnitTypeId, attr, None)
                if uobj is not None and uid == uobj:
                    for idx, d in enumerate(eng.UNIT_DEFS):
                        if d["key"] == key:
                            return idx
        elif hasattr(DB, "UnitType") and hasattr(DB, "DisplayUnitType"):
            fo = units.GetFormatOptions(DB.UnitType.UT_Length)
            du = fo.DisplayUnits
            legacy_map = {
                "DUT_MILLIMETERS": "mm",
                "DUT_CENTIMETERS": "cm",
                "DUT_DECIMETERS": "dm",
                "DUT_METERS": "m",
                "DUT_METERS_CENTIMETERS": "m_cm",
                "DUT_DECIMAL_FEET": "ft",
                "DUT_FEET_FRACTIONAL_INCHES": "ft_in",
                "DUT_DECIMAL_INCHES": "in",
                "DUT_FRACTIONAL_INCHES": "frac_in",
            }
            key = legacy_map.get(str(du))
            if key:
                for idx, d in enumerate(eng.UNIT_DEFS):
                    if d["key"] == key:
                        return idx
    except Exception:
        pass
    return 0


def get_elem_name(elem):
    try:
        n = elem.Name
        if n:
            return n
    except Exception:
        pass
    try:
        return DB.Element.Name.GetValue(elem)
    except Exception:
        pass
    return str(elem.Id)


def get_linear_dimension_types(revit_doc):
    types = []
    default_id = None
    try:
        default_id = revit_doc.GetDefaultElementTypeId(DB.ElementTypeGroup.LinearDimensionType)
    except Exception:
        pass
    coll = DB.FilteredElementCollector(revit_doc).OfClass(DB.DimensionType).ToElements()
    for dt in coll:
        try:
            if dt.StyleType == DB.DimensionStyleType.Linear and get_elem_name(dt):
                types.append(dt)
        except Exception:
            pass
    types.sort(key=lambda t: get_elem_name(t).lower())
    def_idx = 0
    if default_id is not None:
        for idx, dt in enumerate(types):
            if dt.Id == default_id:
                def_idx = idx
                break
    return types, def_idx


def collect_level_dim_views(revit_doc):
    """Return list of (display_label, [views]) for Elevation / Section dimension placement."""
    all_views = DB.FilteredElementCollector(revit_doc).OfClass(DB.View).ToElements()
    elevs = []
    sects = []
    for v in all_views:
        if v.IsTemplate:
            continue
        if v.ViewType == DB.ViewType.Elevation:
            elevs.append(v)
        elif v.ViewType == DB.ViewType.Section:
            sects.append(v)
    elevs.sort(key=lambda v: get_elem_name(v).lower())
    sects.sort(key=lambda v: get_elem_name(v).lower())

    options = []
    active = revit_doc.ActiveView
    if active and not active.IsTemplate and active.ViewType in (DB.ViewType.Elevation, DB.ViewType.Section):
        options.append(("Active: {0}".format(get_elem_name(active)), [active]))
    if len(elevs) > 1:
        options.append(("All Elevations ({0})".format(len(elevs)), list(elevs)))
    for v in elevs:
        options.append(("Elevation: {0}".format(get_elem_name(v)), [v]))
    for v in sects:
        options.append(("Section: {0}".format(get_elem_name(v)), [v]))
    return options


def _create_dim_subtx(revit_doc, view, dim_line, refs, dim_type):
    ref_arr = DB.ReferenceArray()
    for r in refs:
        ref_arr.Append(r)
    st = DB.SubTransaction(revit_doc)
    st.Start()
    try:
        if dim_type is not None:
            dim = revit_doc.Create.NewDimension(view, dim_line, ref_arr, dim_type)
        else:
            dim = revit_doc.Create.NewDimension(view, dim_line, ref_arr)
        if dim is None:
            st.RollBack()
            return None
        st.Commit()
        return dim
    except Exception:
        try:
            st.RollBack()
        except Exception:
            pass
        return None


def _level_ref(lvl):
    try:
        if hasattr(lvl, "GetPlaneReference"):
            r = lvl.GetPlaneReference()
            if r is not None:
                return r
    except Exception:
        pass
    return DB.Reference(lvl)


def create_level_dimensions(revit_doc, target_views, levels_list, side_mode, include_overall, dim_type):
    """Create vertical bay and optional overall dimensions between levels in Elevation/Section views."""
    if not target_views or len(levels_list) < 2:
        return 0, []

    # Sort and deduplicate levels by elevation (> 0.004 ft)
    sorted_lvls = sorted(levels_list, key=lambda l: l.Elevation)
    unique_lvls = [sorted_lvls[0]]
    for lvl in sorted_lvls[1:]:
        if abs(lvl.Elevation - unique_lvls[-1].Elevation) >= 0.004:
            unique_lvls.append(lvl)
    if len(unique_lvls) < 2:
        return 0, []

    created_dim_count = 0
    dim_notes = []

    for view in target_views:
        v_orig = view.Origin
        v_right = view.RightDirection
        v_up = view.UpDirection
        if abs(v_up.DotProduct(DB.XYZ.BasisZ)) < 0.9:
            continue

        # Find visible level curve extents in this view
        u_vals = []
        visible_lvls = []
        for lvl in unique_lvls:
            try:
                curves = lvl.GetCurvesInView(DB.DatumExtentType.ViewSpecific, view)
            except Exception:
                curves = None
            if curves and len(curves) > 0:
                visible_lvls.append(lvl)
                for c in curves:
                    for ep_idx in (0, 1):
                        pt = c.GetEndPoint(ep_idx)
                        u_vals.append((pt - v_orig).DotProduct(v_right))

        use_lvls = visible_lvls if len(visible_lvls) >= 2 else unique_lvls
        if len(use_lvls) < 2:
            continue

        if u_vals:
            u_min, u_max = min(u_vals), max(u_vals)
        else:
            u_min, u_max = -20.0, 20.0

        span_u = max(1.0, u_max - u_min)
        scale = max(1, int(getattr(view, "Scale", 100)))
        inset_ft = min(span_u * 0.15, (14.0 * scale) / 304.8)
        step_ft = min(span_u * 0.10, (9.0 * scale) / 304.8)

        sides = []
        if side_mode == "Right":
            sides = [1]
        elif side_mode == "Left":
            sides = [-1]
        else:
            sides = [1, -1]

        refs = [_level_ref(l) for l in use_lvls]
        elev_lo = use_lvls[0].Elevation
        elev_hi = use_lvls[-1].Elevation
        view_created = 0

        for s_dir in sides:
            if s_dir > 0:
                u_outer = u_max - inset_ft
                u_inner = u_outer - step_ft if include_overall else u_outer
            else:
                u_outer = u_min + inset_ft
                u_inner = u_outer + step_ft if include_overall else u_outer

            p0_in = v_orig + v_right * u_inner + v_up * (elev_lo - v_orig.DotProduct(v_up) - 1.0)
            p1_in = v_orig + v_right * u_inner + v_up * (elev_hi - v_orig.DotProduct(v_up) + 1.0)
            line_in = DB.Line.CreateBound(p0_in, p1_in)
            if _create_dim_subtx(revit_doc, view, line_in, refs, dim_type) is not None:
                created_dim_count += 1
                view_created += 1

            if include_overall and len(refs) > 2:
                p0_out = v_orig + v_right * u_outer + v_up * (elev_lo - v_orig.DotProduct(v_up) - 1.0)
                p1_out = v_orig + v_right * u_outer + v_up * (elev_hi - v_orig.DotProduct(v_up) + 1.0)
                line_out = DB.Line.CreateBound(p0_out, p1_out)
                if _create_dim_subtx(revit_doc, view, line_out, [refs[0], refs[-1]], dim_type) is not None:
                    created_dim_count += 1
                    view_created += 1

        if view_created > 0:
            dim_notes.append("{0} ({1})".format(get_elem_name(view), view_created))

    return created_dim_count, dim_notes


# -------------------------------------------------------------------
# DATA MODELS FOR WPF BINDING
# -------------------------------------------------------------------
class LevelOption(object):
    def __init__(self, level):
        self.level = level
        self.name = get_elem_name(level)
        self.elevation_ft = level.Elevation

    def format_display(self, unit_key):
        return "{0} ({1})".format(self.name, eng.format_feet(self.elevation_ft, unit_key, signed=False, for_input=False))


class CustomLevelRow(object):
    def __init__(self, index, custom_name, raw_offset_ft, unit_key):
        self.Index = str(index)
        self.CustomName = custom_name or ""
        self.raw_offset_ft = raw_offset_ft
        self.OffsetDisplay = eng.format_feet(raw_offset_ft, unit_key, signed=True, for_input=False)

    def refresh_display(self, index, unit_key):
        self.Index = str(index)
        self.OffsetDisplay = eng.format_feet(self.raw_offset_ft, unit_key, signed=True, for_input=False)


class PreviewRow(object):
    def __init__(self, plan_dict):
        self.slot_key = int(plan_dict["index"])
        self.Index = str(plan_dict["index"])
        self.Name = plan_dict["name"]
        self.raw_name = plan_dict["name"]
        self.raw_elev_ft = plan_dict["elev_ft"]
        self.raw_step_ft = plan_dict["step_ft"]
        self.ElevDisplay = plan_dict["elev_display"]
        self.RelOffsetDisplay = plan_dict["rel_display"]
        self.StepDisplay = plan_dict["step_display"]
        self.Status = plan_dict["status"]
        self.can_create = plan_dict["can_create"]
        self.IsSelected = plan_dict["is_selected"]


# -------------------------------------------------------------------
# MAIN WPF WINDOW
# -------------------------------------------------------------------
class LevelCreatorWindow(forms.WPFWindow):
    def __init__(self, xaml_path):
        forms.WPFWindow.__init__(self, xaml_path)
        self._ready = False
        self.custom_items = []
        self.preview_items = []
        self.level_types = []
        self.name_overrides = {}
        self.elev_overrides = {}
        self.selected_overrides = {}

        # 1. Collect existing levels
        levels_collector = (
            DB.FilteredElementCollector(doc)
            .OfClass(DB.Level)
            .WhereElementIsNotElementType()
            .ToElements()
        )
        self.existing_levels = sorted(levels_collector, key=lambda l: l.Elevation)
        self.existing_names = set(get_elem_name(l) for l in self.existing_levels)
        self.level_options = [LevelOption(lvl) for lvl in self.existing_levels]

        # 2. Populate Units Combo (auto-detected)
        for u in eng.UNIT_DEFS:
            self.UnitCombo.Items.Add(u["label"])
        detected_idx = detect_project_unit_index(doc)
        self.UnitCombo.SelectedIndex = detected_idx
        self._prev_unit_idx = detected_idx

        # 3. Populate Revit Level Types Combo
        self.populate_level_types()

        # 4. Populate Reference Levels Combo
        self.populate_ref_levels()
        if not self.level_options:
            self.FromLevelRadio.IsEnabled = False
            self.ManualElevRadio.IsChecked = True
            self.IncludeBaseCB.IsChecked = True
        else:
            self.RefLevelCombo.SelectedIndex = 0

        # 5. Apply smart unit defaults & next level number
        ukey = self.current_unit()["key"]
        udef = eng.UNIT_DEFAULTS.get(ukey, eng.UNIT_DEFAULTS["mm"])
        self.BaseElevInput.Text = udef["zero"]
        self.OffsetInput.Text = udef["spacing"]
        self.PatternInput.Text = udef["pattern"]
        self.CustomOffsetInput.Text = udef["spacing"]
        self.StartValInput.Text = str(len(self.existing_levels) + 1)

        self.update_unit_labels()
        self.update_datum_visibility()
        self.update_mode_visibility()
        self.populate_dimension_options()

        self._bind_events()
        self._ready = True
        self.update_preview()

    def populate_dimension_options(self):
        self.dim_view_options = collect_level_dim_views(doc)
        self.TargetDimViewCombo.Items.Clear()
        if self.dim_view_options:
            for lbl, _ in self.dim_view_options:
                self.TargetDimViewCombo.Items.Add(lbl)
            self.TargetDimViewCombo.SelectedIndex = 0
        else:
            self.TargetDimViewCombo.Items.Add("(No Elevation / Section views)")
            self.TargetDimViewCombo.SelectedIndex = 0
            self.AddDimsCB.IsChecked = False
            self.AddDimsCB.IsEnabled = False

        self.dim_types, def_idx = get_linear_dimension_types(doc)
        self.DimTypeCombo.Items.Clear()
        for dt in self.dim_types:
            self.DimTypeCombo.Items.Add(get_elem_name(dt))
        if self.dim_types:
            self.DimTypeCombo.SelectedIndex = def_idx
        self.update_dim_controls_enabled()

    def update_dim_controls_enabled(self):
        enabled = bool(self.AddDimsCB.IsChecked) and bool(self.dim_view_options)
        self.TargetDimViewCombo.IsEnabled = enabled
        self.DimSideCombo.IsEnabled = enabled
        self.OverallDimCB.IsEnabled = enabled
        self.DimTypeCombo.IsEnabled = enabled

    def on_add_dims_changed(self, sender, e):
        if self._ready:
            self.update_dim_controls_enabled()

    def _bind_events(self):
        self.HelpBtn.Click += self.on_show_help
        self.FromLevelRadio.Checked += self.on_datum_mode_changed
        self.ManualElevRadio.Checked += self.on_datum_mode_changed
        self.RefLevelCombo.SelectionChanged += self.on_any_input_changed
        self.BaseElevInput.TextChanged += self.on_any_input_changed

        self.UnitCombo.SelectionChanged += self.on_unit_changed
        self.UniformRadio.Checked += self.on_mode_changed
        self.CustomRadio.Checked += self.on_mode_changed
        self.IncludeBaseCB.Click += self.on_any_input_changed

        self.OffsetInput.TextChanged += self.on_any_input_changed
        self.CountInput.TextChanged += self.on_any_input_changed
        self.AboveRadio.Checked += self.on_any_input_changed
        self.BelowRadio.Checked += self.on_any_input_changed

        self.StepModeRadio.Checked += self.on_any_input_changed
        self.CumulativeModeRadio.Checked += self.on_any_input_changed
        self.LoadPatternBtn.Click += self.on_load_pattern
        self.AddCustomRowBtn.Click += self.on_add_custom_row
        self.RemoveCustomRowBtn.Click += self.on_remove_custom_row
        self.ClearCustomRowsBtn.Click += self.on_clear_custom_rows

        self.NumRadio.Checked += self.on_naming_style_changed
        self.AlphaRadio.Checked += self.on_naming_style_changed
        self.StartValInput.TextChanged += self.on_any_input_changed
        self.StepInput.TextChanged += self.on_any_input_changed
        self.PadInput.TextChanged += self.on_any_input_changed
        self.PrefixInput.TextChanged += self.on_any_input_changed
        self.SuffixInput.TextChanged += self.on_any_input_changed
        self.SkipIOCB.Click += self.on_any_input_changed
        self.IncludeElevCB.Click += self.on_any_input_changed
        self.AutoUniqueCB.Click += self.on_any_input_changed

        self.PreviewCheckAllBtn.Click += self.on_preview_check_all
        self.PreviewUncheckAllBtn.Click += self.on_preview_uncheck_all
        self.ResetEditsBtn.Click += self.on_reset_edits
        self.AddDimsCB.Click += self.on_add_dims_changed
        self.PreviewBtn.Click += self.on_any_input_changed
        self.CreateBtn.Click += self.on_create_levels
        self.CancelBtn.Click += self.on_cancel

        try:
            self.PreviewList.AddHandler(CheckBox.ClickEvent, RoutedEventHandler(self.on_preview_checkbox_click))
            self.PreviewList.AddHandler(UIElement.LostFocusEvent, RoutedEventHandler(self.on_preview_cell_lost_focus))
            self.PreviewList.AddHandler(UIElement.KeyDownEvent, KeyEventHandler(self.on_preview_cell_keydown))
        except Exception:
            pass

    def current_unit(self):
        idx = self.UnitCombo.SelectedIndex
        if 0 <= idx < len(eng.UNIT_DEFS):
            return eng.UNIT_DEFS[idx]
        return eng.UNIT_DEFS[0]

    def populate_level_types(self):
        types_coll = DB.FilteredElementCollector(doc).OfClass(DB.LevelType).ToElements()
        self.level_types = sorted(types_coll, key=lambda t: get_elem_name(t).lower())
        default_id = None
        try:
            default_id = doc.GetDefaultElementTypeId(DB.ElementTypeGroup.LevelType)
        except Exception:
            pass

        def_idx = 0
        for idx, lt in enumerate(self.level_types):
            self.LevelTypeCombo.Items.Add(get_elem_name(lt))
            if default_id is not None and lt.Id == default_id:
                def_idx = idx
        if self.level_types:
            self.LevelTypeCombo.SelectedIndex = def_idx

    def populate_ref_levels(self):
        ukey = self.current_unit()["key"]
        prev_idx = self.RefLevelCombo.SelectedIndex
        self.RefLevelCombo.Items.Clear()
        for opt in self.level_options:
            self.RefLevelCombo.Items.Add(opt.format_display(ukey))
        if self.level_options:
            self.RefLevelCombo.SelectedIndex = prev_idx if 0 <= prev_idx < len(self.level_options) else 0

    def update_unit_labels(self):
        short_lbl = self.current_unit()["short"]
        self.BaseElevLabel.Text = "Base Elevation ({0}):".format(short_lbl)
        self.OffsetLabel.Text = "Floor-to-Floor ({0}):".format(short_lbl)

    def update_datum_visibility(self):
        from_lvl = bool(self.FromLevelRadio.IsChecked)
        self.RefLevelPanel.Visibility = Visibility.Visible if from_lvl else Visibility.Collapsed
        self.ManualElevPanel.Visibility = Visibility.Collapsed if from_lvl else Visibility.Visible

    def update_mode_visibility(self):
        is_uniform = bool(self.UniformRadio.IsChecked)
        self.UniformPanel.Visibility = Visibility.Visible if is_uniform else Visibility.Collapsed
        self.CustomPanel.Visibility = Visibility.Collapsed if is_uniform else Visibility.Visible

    def on_any_input_changed(self, sender, e):
        if self._ready:
            self.update_preview()

    def on_datum_mode_changed(self, sender, e):
        if not self._ready:
            return
        self.update_datum_visibility()
        if bool(self.ManualElevRadio.IsChecked) and not self.level_options:
            self.IncludeBaseCB.IsChecked = True
        self.update_preview()

    def on_mode_changed(self, sender, e):
        if not self._ready:
            return
        self.update_mode_visibility()
        self.update_preview()

    def on_naming_style_changed(self, sender, e):
        if not self._ready:
            return
        cur = (self.StartValInput.Text or "").strip()
        if bool(self.NumRadio.IsChecked) and cur.isalpha():
            self.StartValInput.Text = str(len(self.existing_levels) + 1)
        elif bool(self.AlphaRadio.IsChecked) and (cur.isdigit() or cur.lstrip("-").isdigit()):
            self.StartValInput.Text = "A"
        self.update_preview()

    def on_unit_changed(self, sender, e):
        if not self._ready:
            return
        new_idx = self.UnitCombo.SelectedIndex
        if new_idx < 0 or new_idx >= len(eng.UNIT_DEFS) or new_idx == self._prev_unit_idx:
            return

        old_key = eng.UNIT_DEFS[self._prev_unit_idx]["key"]
        new_key = eng.UNIT_DEFS[new_idx]["key"]

        self._ready = False
        for tb in (self.BaseElevInput, self.OffsetInput, self.CustomOffsetInput):
            val_ft = eng.parse_length_to_feet(tb.Text, old_key)
            if val_ft is not None:
                tb.Text = eng.format_feet(val_ft, new_key, signed=False, for_input=True)

        self.PatternInput.Text = eng.convert_pattern_string(self.PatternInput.Text, old_key, new_key)
        self._prev_unit_idx = new_idx
        self.update_unit_labels()
        self.populate_ref_levels()

        for idx, row in enumerate(self.custom_items, 1):
            row.refresh_display(idx, new_key)
        self.CustomLevelsList.ItemsSource = None
        self.CustomLevelsList.ItemsSource = self.custom_items

        self._ready = True
        self.update_preview()

    def on_load_pattern(self, sender, e):
        ukey = self.current_unit()["key"]
        heights_ft, err = eng.parse_height_pattern(self.PatternInput.Text, ukey)
        if err:
            forms.alert(err, title="Invalid Height Pattern")
            return
        self.custom_items = [
            CustomLevelRow(idx, "", val_ft, ukey)
            for idx, val_ft in enumerate(heights_ft, 1)
        ]
        self.CustomLevelsList.ItemsSource = None
        self.CustomLevelsList.ItemsSource = self.custom_items
        self.update_preview()

    def on_add_custom_row(self, sender, e):
        ukey = self.current_unit()["key"]
        name = (self.CustomNameInput.Text or "").strip()
        val_ft = eng.parse_length_to_feet(self.CustomOffsetInput.Text, ukey)
        if val_ft is None:
            forms.alert(
                "Height / Offset must be a valid length in {0} (e.g. '3500', '3.5m', or \"11'-6\\\"\").".format(self.current_unit()["short"]),
                title="Invalid Length"
            )
            return

        row = CustomLevelRow(len(self.custom_items) + 1, name, val_ft, ukey)
        self.custom_items.append(row)
        self.CustomLevelsList.ItemsSource = None
        self.CustomLevelsList.ItemsSource = self.custom_items
        self.CustomNameInput.Text = ""
        self.update_preview()

    def on_remove_custom_row(self, sender, e):
        ukey = self.current_unit()["key"]
        selected = self.CustomLevelsList.SelectedItem
        if selected and selected in self.custom_items:
            self.custom_items.remove(selected)
            for idx, row in enumerate(self.custom_items, 1):
                row.refresh_display(idx, ukey)
            self.CustomLevelsList.ItemsSource = None
            self.CustomLevelsList.ItemsSource = self.custom_items
            self.update_preview()

    def on_clear_custom_rows(self, sender, e):
        self.custom_items = []
        self.CustomLevelsList.ItemsSource = None
        self.update_preview()

    def _safe_int(self, text, default_val):
        try:
            return int((text or "").strip())
        except ValueError:
            return default_val

    def _get_base_elevation_ft(self, ukey):
        if bool(self.FromLevelRadio.IsChecked):
            idx = self.RefLevelCombo.SelectedIndex
            if 0 <= idx < len(self.level_options):
                return self.level_options[idx].elevation_ft
            return 0.0
        val_ft = eng.parse_length_to_feet(self.BaseElevInput.Text, ukey)
        return val_ft

    def update_preview(self):
        ukey = self.current_unit()["key"]
        base_elev_ft = self._get_base_elevation_ft(ukey)
        if base_elev_ft is None:
            self.PreviewList.ItemsSource = None
            self.SummaryLabel.Text = "Enter a valid Base Elevation."
            return

        is_uniform = bool(self.UniformRadio.IsChecked)
        spacing_ft = eng.parse_length_to_feet(self.OffsetInput.Text, ukey)
        count_val = self._safe_int(self.CountInput.Text, 0)

        if is_uniform and spacing_ft is None:
            self.PreviewList.ItemsSource = None
            self.SummaryLabel.Text = "Enter a valid Floor-to-Floor spacing."
            return

        custom_entries = [(r.CustomName, r.raw_offset_ft) for r in self.custom_items]

        planned = eng.plan_levels(
            base_elev_ft=base_elev_ft,
            unit_key=ukey,
            is_uniform=is_uniform,
            spacing_ft=spacing_ft or 0.0,
            count=count_val,
            above=bool(self.AboveRadio.IsChecked),
            include_base=bool(self.IncludeBaseCB.IsChecked),
            custom_entries=custom_entries,
            custom_is_step=bool(self.StepModeRadio.IsChecked),
            is_numeric=bool(self.NumRadio.IsChecked),
            start_str=self.StartValInput.Text or "1",
            step=self._safe_int(self.StepInput.Text, 1),
            pad=self._safe_int(self.PadInput.Text, 1),
            prefix=self.PrefixInput.Text or "",
            suffix=self.SuffixInput.Text or "",
            skip_io=bool(self.SkipIOCB.IsChecked),
            include_elev_tag=bool(self.IncludeElevCB.IsChecked),
            existing_names=self.existing_names,
            auto_unique=bool(self.AutoUniqueCB.IsChecked),
            name_overrides=self.name_overrides,
            elev_overrides=self.elev_overrides,
            selected_overrides=self.selected_overrides,
        )

        self.preview_items = [PreviewRow(p) for p in planned]
        self.PreviewList.ItemsSource = None
        self.PreviewList.ItemsSource = self.preview_items
        self._update_preview_summary()

    def _update_preview_summary(self):
        ready_cnt = sum(1 for r in self.preview_items if r.can_create and r.IsSelected)
        skip_cnt = sum(1 for r in self.preview_items if not r.can_create)
        edit_cnt = len(self.name_overrides) + len(self.elev_overrides)
        self.PreviewHeaderLabel.Text = "Computed Levels Preview ({0} items):".format(len(self.preview_items))
        summary = "Ready: {0} Level(s)".format(ready_cnt)
        if edit_cnt > 0:
            summary += " | Edited: {0}".format(edit_cnt)
        if skip_cnt > 0:
            summary += " | Skipped duplicates: {0}".format(skip_cnt)
        self.SummaryLabel.Text = summary

    def _commit_preview_textbox(self, tb):
        if not isinstance(tb, TextBox):
            return False
        row = getattr(tb, "DataContext", None)
        if not isinstance(row, PreviewRow):
            return False
        tag = getattr(tb, "Tag", None)
        ukey = self.current_unit()["key"]

        if tag == "Name":
            txt = (tb.Text or "").strip()
            if txt:
                self.name_overrides[row.slot_key] = txt
                row.raw_name = txt
            else:
                self.name_overrides.pop(row.slot_key, None)
            return True
        elif tag == "Elev":
            val_ft = eng.parse_length_to_feet(tb.Text, ukey)
            if val_ft is not None:
                self.elev_overrides[row.slot_key] = val_ft
                row.raw_elev_ft = val_ft
                return True
        elif tag == "Step":
            step_ft = eng.parse_length_to_feet(tb.Text, ukey)
            if step_ft is not None:
                if row.slot_key == 1:
                    prev_elev = self._get_base_elevation_ft(ukey) or 0.0
                else:
                    prev_idx = row.slot_key - 2
                    prev_elev = self.preview_items[prev_idx].raw_elev_ft if 0 <= prev_idx < len(self.preview_items) else 0.0
                new_elev = prev_elev + step_ft
                self.elev_overrides[row.slot_key] = new_elev
                row.raw_elev_ft = new_elev
                return True
        return False

    def on_preview_cell_lost_focus(self, sender, e):
        if not self._ready:
            return
        src = e.OriginalSource
        if isinstance(src, TextBox):
            self._commit_preview_textbox(src)
            if not self.PreviewList.IsKeyboardFocusWithin:
                self.update_preview()
            else:
                self._update_preview_summary()

    def on_preview_cell_keydown(self, sender, e):
        if not self._ready:
            return
        if e.Key == Key.Return and isinstance(e.OriginalSource, TextBox):
            self._commit_preview_textbox(e.OriginalSource)
            self.update_preview()
            e.Handled = True

    def on_preview_checkbox_click(self, sender, e):
        if isinstance(e.OriginalSource, CheckBox):
            row = getattr(e.OriginalSource, "DataContext", None)
            if isinstance(row, PreviewRow):
                self.selected_overrides[row.slot_key] = bool(e.OriginalSource.IsChecked)
            self._update_preview_summary()

    def on_preview_check_all(self, sender, e):
        for r in self.preview_items:
            if r.can_create:
                self.selected_overrides[r.slot_key] = True
                r.IsSelected = True
        self.PreviewList.ItemsSource = None
        self.PreviewList.ItemsSource = self.preview_items
        self._update_preview_summary()

    def on_preview_uncheck_all(self, sender, e):
        for r in self.preview_items:
            self.selected_overrides[r.slot_key] = False
            r.IsSelected = False
        self.PreviewList.ItemsSource = None
        self.PreviewList.ItemsSource = self.preview_items
        self._update_preview_summary()

    def on_reset_edits(self, sender, e):
        self.name_overrides = {}
        self.elev_overrides = {}
        self.selected_overrides = {}
        self.update_preview()

    def on_cancel(self, sender, e):
        self.Close()

    def on_show_help(self, sender, e):
        help_xaml = """<Window xmlns="http://schemas.microsoft.com/winfx/2006/xaml/presentation"
        xmlns:x="http://schemas.microsoft.com/winfx/2006/xaml"
        Title="Level Creator — Field Guide &amp; How to Use"
        Height="580" Width="620"
        WindowStartupLocation="CenterOwner"
        Background="#F5F6F8" FontFamily="Segoe UI" ResizeMode="CanResize">
    <Grid Margin="16">
        <Grid.RowDefinitions>
            <RowDefinition Height="Auto"/>
            <RowDefinition Height="*"/>
            <RowDefinition Height="Auto"/>
        </Grid.RowDefinitions>
        <StackPanel Grid.Row="0" Margin="0,0,0,10">
            <TextBlock Text="Level Creator — Field Guide &amp; How to Use" FontSize="17" FontWeight="Bold" Foreground="#1A1A1A"/>
            <TextBlock Text="All 10 Revit Length units, quick story patterns, and flexible naming sequences." FontSize="12" Foreground="#666666"/>
        </StackPanel>
        <Border Grid.Row="1" Background="White" BorderBrush="#D1D5DB" BorderThickness="1" CornerRadius="6" Padding="12">
            <ScrollViewer VerticalScrollBarVisibility="Auto">
                <StackPanel Margin="0,0,8,0">
                    <TextBlock Text="1. BASE DATUM &amp; UNITS" FontWeight="Bold" Foreground="#007ACC" FontSize="13" Margin="0,0,0,6"/>
                    <TextBlock TextWrapping="Wrap" Margin="0,0,0,5"><Bold>Base Datum:</Bold> Pick an existing project level (From Existing Level) or switch to Manual Elevation to start from any elevation (e.g. 0, 100.00m, or -10'-0&quot;).</TextBlock>
                    <TextBlock TextWrapping="Wrap" Margin="0,0,0,5"><Bold>Input Unit:</Bold> Auto-detects the project unit on launch and supports all 10 Revit Length units (mm, cm, dm, m, m-cm, ft, ft-in, in, frac in, US Survey ft). Switching units converts existing values automatically, and mixed unit typing (e.g. 12'-6&quot;, 3.5m) is always accepted.</TextBlock>
                    <TextBlock TextWrapping="Wrap" Margin="0,0,0,10"><Bold>Include level at base (0 offset):</Bold> Creates a level right at the Base Datum. Keep unchecked when stacking above an existing level; check when starting fresh from a manual elevation.</TextBlock>

                    <TextBlock Text="2. SPACING MODES &amp; QUICK PATTERNS" FontWeight="Bold" Foreground="#007ACC" FontSize="13" Margin="0,4,0,6"/>
                    <TextBlock TextWrapping="Wrap" Margin="0,0,0,5"><Bold>Uniform Spacing:</Bold> Repeats one equal floor-to-floor height N times Above (+) or Below (-) the Base Datum.</TextBlock>
                    <TextBlock TextWrapping="Wrap" Margin="0,0,0,10"><Bold>Custom Heights / Pattern:</Bold> Use multiplier shorthand (e.g. 3x3500, 4000, 2x3200 or 3x11'-6&quot;, 14'-0&quot;) or add rows manually with optional custom level name overrides. Toggle between Floor-to-Floor steps and Absolute Offset from Base Datum.</TextBlock>

                    <TextBlock Text="3. NAMING &amp; INLINE PREVIEW EDITING" FontWeight="Bold" Foreground="#007ACC" FontSize="13" Margin="0,4,0,6"/>
                    <TextBlock TextWrapping="Wrap" Margin="0,0,0,5"><Bold>Naming Style / Start / Step / Pad:</Bold> Choose Numeric (1, 2, 3) or Alphabetic (A, B, C), set Start, Step (e.g. -1 for basements), and Zero Pad (e.g. Pad=2 gives 01, 02, 03).</TextBlock>
                    <TextBlock TextWrapping="Wrap" Margin="0,0,0,5"><Bold>Prefix / Suffix / Skip I, O / + Elev tag:</Bold> Add custom Prefix (e.g. 'Level ', 'L'), Suffix (e.g. ' - FFL'), skip I &amp; O in alphabetic mode, or automatically append each level's elevation.</TextBlock>
                    <TextBlock TextWrapping="Wrap" Margin="0,0,0,5"><Bold>Inline Preview Editing (✎):</Bold> Click directly on any Level Name, Absolute Elev, or Floor-to-Floor cell in the preview table to customize individual levels (press Enter or click outside to refresh). Use Check All / Uncheck All to toggle rows or Reset Edits to restore auto values.</TextBlock>
                    <TextBlock TextWrapping="Wrap"><Bold>Auto-adjust duplicate names:</Bold> Automatically appends (2), (3)... to colliding names instead of skipping them.</TextBlock>
                </StackPanel>
            </ScrollViewer>
        </Border>
        <Button Name="CloseHelpBtn" Grid.Row="2" Content="Close Guide" HorizontalAlignment="Right" Margin="0,10,0,0" Width="100" Height="30" Background="#007ACC" Foreground="White" FontWeight="SemiBold" BorderThickness="0"/>
    </Grid>
</Window>"""
        try:
            help_win = XamlReader.Parse(help_xaml)
            help_win.Owner = self
            close_btn = help_win.FindName("CloseHelpBtn")
            if close_btn is not None:
                close_btn.Click += lambda s, ev: help_win.Close()
            help_win.ShowDialog()
        except Exception as ex:
            forms.alert("Unable to open Field Guide:\n{0}".format(ex), title="Level Creator Guide")

    def on_create_levels(self, sender, e):
        try:
            focused = Keyboard.FocusedElement
            if isinstance(focused, TextBox):
                self._commit_preview_textbox(focused)
        except Exception:
            pass
        self.update_preview()
        ready_items = [r for r in self.preview_items if r.can_create and r.IsSelected]
        if not ready_items:
            forms.alert(
                "No levels are queued for creation.\n"
                "Verify your spacing/heights and ensure unique level names.",
                title="Level Creator"
            )
            return

        selected_type_id = None
        lt_idx = self.LevelTypeCombo.SelectedIndex
        if 0 <= lt_idx < len(self.level_types):
            selected_type_id = self.level_types[lt_idx].Id

        ukey = self.current_unit()["key"]
        created_levels = []
        created_level_objs = []
        errors = []

        add_dims = bool(self.AddDimsCB.IsChecked) and bool(self.dim_view_options)
        dim_views = []
        if add_dims:
            v_idx = self.TargetDimViewCombo.SelectedIndex
            if 0 <= v_idx < len(self.dim_view_options):
                dim_views = self.dim_view_options[v_idx][1]
        dim_type = None
        dt_idx = self.DimTypeCombo.SelectedIndex
        if 0 <= dt_idx < len(self.dim_types):
            dim_type = self.dim_types[dt_idx]
        side_idx = self.DimSideCombo.SelectedIndex
        side_mode = "Right" if side_idx == 0 else ("Left" if side_idx == 1 else "Both")
        include_overall = bool(self.OverallDimCB.IsChecked)

        ref_base_lvl = None
        if bool(self.FromLevelRadio.IsChecked):
            r_idx = self.RefLevelCombo.SelectedIndex
            if 0 <= r_idx < len(self.level_options):
                ref_base_lvl = self.level_options[r_idx].level

        dim_count = 0
        dim_notes = []

        with revit.Transaction("LUDARP: Create Levels"):
            for item in ready_items:
                try:
                    new_level = DB.Level.Create(doc, item.raw_elev_ft)
                    if selected_type_id and new_level.GetTypeId() != selected_type_id:
                        try:
                            if new_level.IsValidType(selected_type_id):
                                new_level.ChangeTypeId(selected_type_id)
                        except Exception:
                            pass
                    new_level.Name = item.raw_name
                    created_level_objs.append(new_level)
                    created_levels.append([
                        item.Index,
                        item.raw_name,
                        item.ElevDisplay,
                        item.RelOffsetDisplay,
                        "✅ Created",
                    ])
                except Exception as ex:
                    errors.append([
                        item.Index,
                        item.raw_name,
                        item.ElevDisplay,
                        item.RelOffsetDisplay,
                        "❌ {0}".format(ex),
                    ])

            if add_dims and dim_views and created_level_objs:
                try:
                    doc.Regenerate()
                except Exception:
                    pass
                dim_lvl_list = list(created_level_objs)
                if ref_base_lvl is not None:
                    dim_lvl_list.append(ref_base_lvl)
                dim_count, dim_notes = create_level_dimensions(
                    doc, dim_views, dim_lvl_list, side_mode, include_overall, dim_type
                )

        self.Close()

        output.print_md("# 📏 Level Creator Results")
        dim_summary = " | **Dimensions Created:** `{0}` ({1})".format(dim_count, ", ".join(dim_notes)) if add_dims else ""
        output.print_md(
            "**Unit:** `{0}` | **Total Created:** `{1}` | ❌ Failed: `{2}`{3}".format(
                self.current_unit()["label"], len(created_levels), len(errors), dim_summary
            )
        )
        output.print_md("---")
        output.print_table(
            table_data=created_levels + errors,
            title="Created Levels",
            columns=["#", "Level Name", "Elevation", "Rel to Base", "Status"],
            formats=["{}", "{}", "{}", "{}", "{}"],
        )


def main():
    xaml_path = os.path.join(os.path.dirname(__file__), "ui.xaml")
    win = LevelCreatorWindow(xaml_path)
    win.show_dialog()


if __name__ == "__main__":
    main()
