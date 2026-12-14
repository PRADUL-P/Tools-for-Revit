# -*- coding: utf-8 -*-
"""
Grid Generator - BIMToolkit
Batch create orthogonal X and Y grids from an origin, picked point, or existing grid.
Supports all 10 Revit Length unit types (mm, cm, dm, m, m-cm, ft, ft-in, in, frac-in, US Survey ft),
uniform spacing, custom bay lists, quick patterns, separate X/Y naming, and live preview.
"""
__title__ = "Grid Generator"
__author__ = "PRADUL P"

import clr
clr.AddReference("PresentationFramework")
clr.AddReference("PresentationCore")
clr.AddReference("WindowsBase")

import os
import re
from System.Windows import Visibility, UIElement, RoutedEventHandler
from System.Windows.Controls import CheckBox, TextBox
from System.Windows.Input import Key, KeyEventHandler, Keyboard
from System.Windows.Markup import XamlReader
from Autodesk.Revit.Exceptions import OperationCanceledException
from pyrevit import revit, DB, forms, script

doc = revit.doc
uidoc = revit.uidoc
output = script.get_output()


# -------------------------------------------------------------------
# REVIT LENGTH UNIT DEFINITIONS (ALL 10 VALID SPEC LENGTH UNITS)
# -------------------------------------------------------------------
US_SURVEY_PER_FT = 3937.0 * 0.3048 / 1200.0  # 0.999998

UNIT_DEFS = [
    {"key": "mm",      "label": "Millimeters (mm)",                 "short": "mm",      "per_foot": 304.8},
    {"key": "cm",      "label": "Centimeters (cm)",                 "short": "cm",      "per_foot": 30.48},
    {"key": "dm",      "label": "Decimeters (dm)",                  "short": "dm",      "per_foot": 3.048},
    {"key": "m",       "label": "Meters (m)",                       "short": "m",       "per_foot": 0.3048},
    {"key": "m_cm",    "label": "Meters & Centimeters (m-cm)",      "short": "m-cm",    "per_foot": 0.3048},
    {"key": "ft",      "label": "Decimal Feet (ft)",                "short": "ft",      "per_foot": 1.0},
    {"key": "ft_in",   "label": "Feet & Fractional Inches (ft-in)", "short": "ft-in",   "per_foot": 1.0},
    {"key": "in",      "label": "Decimal Inches (in)",              "short": "in",      "per_foot": 12.0},
    {"key": "frac_in", "label": "Fractional Inches (frac in)",      "short": "frac in", "per_foot": 12.0},
    {"key": "us_ft",   "label": "US Survey Feet (US ft)",           "short": "US ft",   "per_foot": US_SURVEY_PER_FT},
]

UNIT_MAP = dict((u["key"], u) for u in UNIT_DEFS)

UNIT_DEFAULTS = {
    "mm":      {"zero": "0",      "overhang": "3000",   "single": "20000", "spacing": "6000",  "x_pat": "3x6000, 4500, 2x5000",          "y_pat": "2x6000, 4500, 6000"},
    "cm":      {"zero": "0",      "overhang": "300",    "single": "2000",  "spacing": "600",   "x_pat": "3x600, 450, 2x500",             "y_pat": "2x600, 450, 600"},
    "dm":      {"zero": "0",      "overhang": "30",     "single": "200",   "spacing": "60",    "x_pat": "3x60, 45, 2x50",                "y_pat": "2x60, 45, 60"},
    "m":       {"zero": "0",      "overhang": "3",      "single": "20",    "spacing": "6",     "x_pat": "3x6, 4.5, 2x5",                 "y_pat": "2x6, 4.5, 6"},
    "m_cm":    {"zero": "0.00",   "overhang": "3.00",   "single": "20.00", "spacing": "6.00",  "x_pat": "3x6.00, 4.50, 2x5.00",          "y_pat": "2x6.00, 4.50, 6.00"},
    "ft":      {"zero": "0",      "overhang": "10",     "single": "65",    "spacing": "20",    "x_pat": "3x20, 15, 2x18",                "y_pat": "2x20, 15, 20"},
    "ft_in":   {"zero": "0'-0\"", "overhang": "10'-0\"", "single": "65'-0\"","spacing": "20'-0\"","x_pat": "3x20'-0\", 15'-6\", 2x18'-0\"", "y_pat": "2x20'-0\", 15'-6\", 20'-0\""},
    "in":      {"zero": "0",      "overhang": "120",    "single": "780",   "spacing": "240",   "x_pat": "3x240, 180, 2x216",             "y_pat": "2x240, 180, 240"},
    "frac_in": {"zero": "0\"",    "overhang": "120\"",  "single": "780\"", "spacing": "240\"", "x_pat": "3x240\", 180\", 2x216\"",       "y_pat": "2x240\", 180\", 240\""},
    "us_ft":   {"zero": "0",      "overhang": "10",     "single": "65",    "spacing": "20",    "x_pat": "3x20, 15, 2x18",                "y_pat": "2x20, 15, 20"},
}

SUPERSCRIPTS = u"⁰¹²³⁴⁵⁶⁷⁸⁹"
ALPHA_FULL = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
ALPHA_NO_IO = "ABCDEFGHJKLMNPQRSTUVWXYZ"


# -------------------------------------------------------------------
# UNIT DETECTION, PARSING & FORMATTING ENGINE
# -------------------------------------------------------------------
def _gcd(a, b):
    a = abs(int(a))
    b = abs(int(b))
    while b:
        a, b = b, a % b
    return a or 1


def format_clean_num(val, decimals=4):
    """Format a float cleanly for editable textboxes without trailing decimal zeros."""
    rounded = round(val, decimals)
    if abs(rounded) < 1e-9:
        rounded = 0.0
    if abs(rounded - round(rounded)) < 1e-6:
        return str(int(round(rounded)))
    fmt_str = "{0:." + str(decimals) + "f}"
    return fmt_str.format(rounded).rstrip("0").rstrip(".")


def detect_project_unit_index(revit_doc):
    """Auto-detect active Revit project length unit across Revit 2020-2026+."""
    if revit_doc is None:
        return 0
    try:
        units = revit_doc.GetUnits()
        # Revit 2022+ (ForgeTypeId: SpecTypeId.Length & UnitTypeId)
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
                    for idx, d in enumerate(UNIT_DEFS):
                        if d["key"] == key:
                            return idx
        # Legacy Revit <= 2021 fallback (DisplayUnitType)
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
                for idx, d in enumerate(UNIT_DEFS):
                    if d["key"] == key:
                        return idx
    except Exception:
        pass
    return 0


def format_fractional_inches_str(total_inches, signed=False, denom=32):
    """Format inches as whole + reduced fraction (e.g. '24 1/2\"', '-3/4\"')."""
    steps = int(round(abs(total_inches) * denom))
    if steps == 0:
        return "0\""
    whole_in, rem = divmod(steps, denom)
    if rem == 0:
        core = "{0}".format(whole_in)
    else:
        g = _gcd(rem, denom)
        num, den = rem // g, denom // g
        if whole_in > 0:
            core = "{0} {1}/{2}".format(whole_in, num, den)
        else:
            core = "{0}/{1}".format(num, den)

    sign_str = "-" if total_inches < 0 else ("+" if signed else "")
    return "{0}{1}\"".format(sign_str, core)


def format_feet_fractional_inches_str(val_ft, signed=False, denom=32):
    """Format feet into architectural feet-inches (e.g. \"20'-6 1/2\\\"\")."""
    steps = int(round(abs(val_ft) * 12.0 * denom))
    if steps == 0:
        return "0'-0\""
    whole_in, rem = divmod(steps, denom)
    ft_part, in_part = divmod(whole_in, 12)
    if rem == 0:
        frac_str = ""
    else:
        g = _gcd(rem, denom)
        frac_str = " {0}/{1}".format(rem // g, denom // g)

    sign_str = "-" if val_ft < 0 else ("+" if signed else "")
    return "{0}{1}'-{2}{3}\"".format(sign_str, ft_part, in_part, frac_str)


def format_meters_centimeters_str(val_ft, signed=False, for_input=False):
    """Format feet into Revit-style Meters and Centimeters."""
    if for_input:
        meters = val_ft * 0.3048
        if abs(meters) < 1e-9:
            return "0.00"
        if round(abs(meters) * 1000.0) % 10 == 0:
            return "{0:.2f}".format(meters)
        return format_clean_num(meters, 3)

    total_mm = int(round(abs(val_ft) * 304.8))
    if total_mm == 0:
        return "0.00 m"
    whole_cm, mm_digit = divmod(total_mm, 10)
    m_part, cm_part = divmod(whole_cm, 100)
    sign_str = "-" if val_ft < 0 else ("+" if signed else "")
    if mm_digit == 0:
        return "{0}{1}.{2:02d} m".format(sign_str, m_part, cm_part)
    return u"{0}{1}.{2:02d}{3} m".format(sign_str, m_part, cm_part, SUPERSCRIPTS[mm_digit])


def format_feet(val_ft, unit_key, signed=False, for_input=False):
    """Convert internal feet into human-readable string or clean editable textbox value."""
    udef = UNIT_MAP.get(unit_key, UNIT_DEFS[0])

    if unit_key == "ft_in":
        return format_feet_fractional_inches_str(val_ft, signed=signed)
    if unit_key == "frac_in":
        return format_fractional_inches_str(val_ft * 12.0, signed=signed)
    if unit_key == "m_cm":
        return format_meters_centimeters_str(val_ft, signed=signed, for_input=for_input)

    val_unit = val_ft * udef["per_foot"]
    if abs(val_unit) < 1e-9:
        val_unit = 0.0

    if for_input:
        dec_map = {"mm": 2, "cm": 3, "dm": 4, "m": 4, "ft": 4, "in": 3, "us_ft": 4}
        return format_clean_num(val_unit, dec_map.get(unit_key, 4))

    fmt_specs = {
        "mm":    ("{0:+,.0f} mm",    "{0:,.0f} mm"),
        "cm":    ("{0:+,.1f} cm",    "{0:,.1f} cm"),
        "dm":    ("{0:+,.2f} dm",    "{0:,.2f} dm"),
        "m":     ("{0:+,.3f} m",     "{0:,.3f} m"),
        "ft":    ("{0:+,.2f} ft",    "{0:,.2f} ft"),
        "in":    ("{0:+,.2f} in",    "{0:,.2f} in"),
        "us_ft": ("{0:+,.3f} US ft", "{0:,.3f} US ft"),
    }
    pos_fmt, zero_fmt = fmt_specs.get(unit_key, ("{0:+,.2f}", "{0:,.2f}"))
    if abs(val_unit) < 1e-6:
        return zero_fmt.format(0.0)
    return (pos_fmt if signed else zero_fmt).format(val_unit)


def parse_mixed_number(text):
    """Parse plain decimals, simple fractions ('3/4'), or mixed numbers ('24 1/2', '24-1/2')."""
    s = (text or "").strip()
    if not s:
        return None
    # Direct float
    try:
        return float(s)
    except ValueError:
        pass
    # Mixed number: whole + sep(space or hyphen) + num/den
    m = re.match(r'^(\d+)\s*[-\s]\s*(\d+)\s*/\s*(\d+)$', s)
    if m:
        whole = float(m.group(1))
        num = float(m.group(2))
        den = float(m.group(3))
        if abs(den) < 1e-12:
            return None
        return whole + (num / den)
    # Simple fraction: num/den
    m2 = re.match(r'^(\d+)\s*/\s*(\d+)$', s)
    if m2:
        num = float(m2.group(1))
        den = float(m2.group(2))
        if abs(den) < 1e-12:
            return None
        return num / den
    return None


def parse_length_to_feet(text, default_unit_key):
    """Parse user-entered length string into internal Revit feet.

    Supports bare numbers in default_unit_key, explicit unit suffixes (mm, cm, dm, m, ft, in, usft),
    meters-centimeters ('6m 25cm'), architectural feet-inches (\"20'-6 1/2\\\"\"),
    and fractional inches (\"24 1/2\\\"\"). Returns None if invalid or incomplete.
    """
    raw = (text or "").strip()
    if not raw or raw in ["+", "-"]:
        return None

    # Strip thousand commas between digits (preserve spacing/fractions)
    s = re.sub(r'(?<=\d),(?=\d{3}\b)', '', raw)

    # Extract leading sign
    sign = 1.0
    if s.startswith("-"):
        sign = -1.0
        s = s[1:].strip()
    elif s.startswith("+"):
        s = s[1:].strip()

    if not s:
        return None

    # 1. Compound Meters & Centimeters (e.g. "6m 25cm" or "6m25cm")
    m_mcm = re.match(r'^(\d+(?:\.\d+)?)\s*m\s+(\d+(?:\.\d+)?)\s*(?:cm)?$', s, re.IGNORECASE)
    if not m_mcm:
        m_mcm = re.match(r'^(\d+(?:\.\d+)?)m(\d+(?:\.\d+)?)cm$', s, re.IGNORECASE)
    if m_mcm:
        meters = float(m_mcm.group(1))
        cm = float(m_mcm.group(2))
        return sign * ((meters + (cm / 100.0)) / 0.3048)

    # 2. Architectural Feet (and optional Inches) containing apostrophe '
    if "'" in s:
        parts = s.split("'", 1)
        ft_str = parts[0].strip()
        rest = parts[1].strip()
        ft_val = parse_mixed_number(ft_str) if ft_str else 0.0
        if ft_val is None:
            return None

        # Strip optional '-' separator after feet mark (e.g. 20'-6 1/2")
        if rest.startswith("-"):
            rest = rest[1:].strip()
        rest = re.sub(r'(?:\"|in)\s*$', '', rest, flags=re.IGNORECASE).strip()

        if not rest:
            in_val = 0.0
        else:
            in_val = parse_mixed_number(rest)
            if in_val is None:
                return None

        return sign * (ft_val + (in_val / 12.0))

    # 3. Standalone Inches using double-quote "
    if '"' in s:
        in_str = s.replace('"', '').strip()
        in_val = parse_mixed_number(in_str)
        if in_val is None:
            return None
        return sign * (in_val / 12.0)

    # 4. Explicit unit suffix (longest suffixes first)
    m_suf = re.match(r'^(.+?)\s*(us\s*ft|usft|mm|cm|dm|ft|in|m)\s*$', s, re.IGNORECASE)
    if m_suf:
        body = m_suf.group(1).strip()
        suf = m_suf.group(2).lower().replace(" ", "")
        val = parse_mixed_number(body)
        if val is None:
            return None
        suf_map = {
            "mm": 304.8,
            "cm": 30.48,
            "dm": 3.048,
            "m": 0.3048,
            "ft": 1.0,
            "in": 12.0,
            "usft": US_SURVEY_PER_FT,
        }
        return sign * (val / suf_map[suf])

    # 5. Plain numeric / fraction interpreted in currently selected unit
    val = parse_mixed_number(s)
    if val is None:
        return None
    pf = UNIT_MAP.get(default_unit_key, UNIT_DEFS[0])["per_foot"]
    return sign * (val / pf)


# -------------------------------------------------------------------
# OTHER HELPER FUNCTIONS
# -------------------------------------------------------------------
def get_elem_name(elem):
    """Safely extract element name across Revit versions."""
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


def int_to_alpha(n, skip_io=False):
    """Convert 1->A, 2->B, ..., 26->Z, 27->AA... (with optional I/O skip)."""
    chars = ALPHA_NO_IO if skip_io else ALPHA_FULL
    base = len(chars)
    if n < 1:
        n = 1
    res = ""
    while n > 0:
        n -= 1
        res = chars[n % base] + res
        n //= base
    return res


def alpha_to_int(text, skip_io=False):
    """Convert A->1, B->2, ..., AA->27..."""
    chars = ALPHA_NO_IO if skip_io else ALPHA_FULL
    base = len(chars)
    clean = (text or "A").strip().upper()
    val = 0
    for ch in clean:
        if ch in chars:
            val = val * base + (chars.index(ch) + 1)
        elif ch in ALPHA_FULL:
            val = val * base + (ALPHA_FULL.index(ch) + 1)
        else:
            break
    return max(1, val)


def parse_bay_pattern(pattern_text, unit_key):
    """Parse pattern strings like '3x6000, 4500' or \"3x20'-0\\\", 15'-6\\\"\" into feet list.

    Returns:
        tuple: (list_of_feet, error_message_or_None)
    """
    raw = (pattern_text or "").strip()
    if not raw:
        return ([], "Please enter a bay pattern (e.g. '3x6000, 4500').")

    if any(sep in raw for sep in [",", ";", "\n", "\r"]):
        tokens = [t.strip() for t in re.split(r'[,;\r\n]+', raw) if t.strip()]
    elif any(ch in raw for ch in ["'", '"', "/"]):
        # Single architectural dimension or Nx<dim> (keep internal fraction spaces intact)
        tokens = [raw]
    else:
        normalized = re.sub(r'(\d+)\s*[xX\*]\s*([^\s,;]+)', r'\1x\2', raw)
        tokens = [t.strip() for t in normalized.split() if t.strip()]

    bays_ft = []
    for tok in tokens:
        m = re.match(r'^(\d+)\s*[xX\*]\s*(.+)$', tok)
        if m:
            rep = int(m.group(1))
            val_str = m.group(2).strip()
            if rep <= 0 or rep > 500:
                return ([], "Repeat count in '{0}' must be between 1 and 500.".format(tok))
            val_ft = parse_length_to_feet(val_str, unit_key)
            if val_ft is None:
                return ([], "Invalid bay length '{0}' inside '{1}'.".format(val_str, tok))
            for _ in range(rep):
                bays_ft.append(val_ft)
        else:
            val_ft = parse_length_to_feet(tok, unit_key)
            if val_ft is None:
                return ([], "Invalid bay token: '{0}'.".format(tok))
            bays_ft.append(val_ft)

    return (bays_ft, None)


def convert_pattern_string(pattern_text, old_key, new_key):
    """Convert pattern text from old unit to new unit while preserving repeat prefixes (e.g. 3x)."""
    raw = (pattern_text or "").strip()
    if not raw:
        return raw

    if any(sep in raw for sep in [",", ";", "\n", "\r"]):
        tokens = [t.strip() for t in re.split(r'[,;\r\n]+', raw) if t.strip()]
    elif any(ch in raw for ch in ["'", '"', "/"]):
        tokens = [raw]
    else:
        normalized = re.sub(r'(\d+)\s*[xX\*]\s*([^\s,;]+)', r'\1x\2', raw)
        tokens = [t.strip() for t in normalized.split() if t.strip()]

    converted = []
    for tok in tokens:
        m = re.match(r'^(\d+)\s*[xX\*]\s*(.+)$', tok)
        if m:
            rep = m.group(1)
            val_ft = parse_length_to_feet(m.group(2).strip(), old_key)
            if val_ft is None:
                return pattern_text
            converted.append("{0}x{1}".format(rep, format_feet(val_ft, new_key, signed=False, for_input=True)))
        else:
            val_ft = parse_length_to_feet(tok, old_key)
            if val_ft is None:
                return pattern_text
            converted.append(format_feet(val_ft, new_key, signed=False, for_input=True))

    return ", ".join(converted)


def get_project_level_z_extents():
    """Return safe vertical (z_bottom, z_top) in feet spanning all project levels."""
    try:
        levels = (
            DB.FilteredElementCollector(doc)
            .OfClass(DB.Level)
            .WhereElementIsNotElementType()
            .ToElements()
        )
        if levels:
            elevs = [lvl.Elevation for lvl in levels]
            return (min(elevs) - 10.0, max(elevs) + 15.0)
    except Exception:
        pass
    return (None, None)


def safe_pick_point(prompt_msg):
    """Pick a 3D point in the active Revit view safely."""
    try:
        return uidoc.Selection.PickPoint(prompt_msg)
    except OperationCanceledException:
        return None
    except Exception as ex:
        forms.alert(
            "Unable to pick point in the current view.\n"
            "Make sure you are in a Plan view or have an active Work Plane set.\n\n"
            "Details: {0}".format(ex),
            title="Pick Point"
        )
        return None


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


PLAN_DIM_VIEW_TYPES = set([
    DB.ViewType.FloorPlan,
    DB.ViewType.EngineeringPlan,
    DB.ViewType.CeilingPlan,
    DB.ViewType.AreaPlan,
])


def collect_grid_dim_views(revit_doc):
    """Return list of (display_label, view) for 2D plan views supporting grid dimensions."""
    all_views = DB.FilteredElementCollector(revit_doc).OfClass(DB.View).ToElements()
    plans = [v for v in all_views if not v.IsTemplate and v.ViewType in PLAN_DIM_VIEW_TYPES]
    plans.sort(key=lambda v: (str(v.ViewType), get_elem_name(v).lower()))

    options = []
    active = revit_doc.ActiveView
    if active and not active.IsTemplate and active.ViewType in PLAN_DIM_VIEW_TYPES:
        options.append(("Active: {0}".format(get_elem_name(active)), active))
    for v in plans:
        if active and v.Id == active.Id:
            continue
        options.append(("{0}: {1}".format(v.ViewType, get_elem_name(v)), v))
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


def create_grid_dimensions(
    revit_doc, target_view,
    x_grid_pairs, y_grid_pairs,
    v_span_start, v_span_end, h_span_start, h_span_end, overhang_ft,
    x_side_mode, y_side_mode, include_overall, dim_type
):
    """Create bay and optional overall dimensions between generated (and reference) grids."""
    if target_view is None:
        return 0
    z_plane = target_view.Origin.Z
    scale = max(1, int(getattr(target_view, "Scale", 100)))
    step_ft = (9.0 * scale) / 304.8
    no_oh_offset = (10.0 * scale) / 304.8
    created_cnt = 0

    def dedup_sorted(pairs):
        if not pairs:
            return []
        sp = sorted(pairs, key=lambda p: p[0])
        out = [sp[0]]
        for p in sp[1:]:
            if abs(p[0] - out[-1][0]) >= 0.004:
                out.append(p)
        return out

    x_sorted = dedup_sorted(x_grid_pairs)
    y_sorted = dedup_sorted(y_grid_pairs)

    # 1. Horizontal dimensions across Vertical (X) grids
    if len(x_sorted) >= 2:
        refs = [DB.Reference(g) for _, g in x_sorted]
        x_lo, x_hi = x_sorted[0][0], x_sorted[-1][0]
        y_inner_lo = v_span_start + overhang_ft
        y_inner_hi = v_span_end - overhang_ft
        if y_inner_hi < y_inner_lo:
            y_inner_lo, y_inner_hi = v_span_start, v_span_end

        sides = ["Top"] if x_side_mode == "Top" else (["Bottom"] if x_side_mode == "Bottom" else ["Top", "Bottom"])
        for sname in sides:
            if sname == "Top":
                tail = max(0.0, v_span_end - y_inner_hi)
                if tail >= 2.0:
                    y_in = y_inner_hi + tail * 0.35
                    y_out = y_inner_hi + min(tail * 0.72, tail * 0.35 + step_ft)
                else:
                    y_in = v_span_end + no_oh_offset
                    y_out = y_in + step_ft
            else:
                tail = max(0.0, y_inner_lo - v_span_start)
                if tail >= 2.0:
                    y_in = y_inner_lo - tail * 0.35
                    y_out = y_inner_lo - min(tail * 0.72, tail * 0.35 + step_ft)
                else:
                    y_in = v_span_start - no_oh_offset
                    y_out = y_in - step_ft

            line_in = DB.Line.CreateBound(DB.XYZ(x_lo - 1.0, y_in, z_plane), DB.XYZ(x_hi + 1.0, y_in, z_plane))
            if _create_dim_subtx(revit_doc, target_view, line_in, refs, dim_type) is not None:
                created_cnt += 1
            if include_overall and len(refs) > 2:
                line_out = DB.Line.CreateBound(DB.XYZ(x_lo - 1.0, y_out, z_plane), DB.XYZ(x_hi + 1.0, y_out, z_plane))
                if _create_dim_subtx(revit_doc, target_view, line_out, [refs[0], refs[-1]], dim_type) is not None:
                    created_cnt += 1

    # 2. Vertical dimensions across Horizontal (Y) grids
    if len(y_sorted) >= 2:
        refs = [DB.Reference(g) for _, g in y_sorted]
        y_lo, y_hi = y_sorted[0][0], y_sorted[-1][0]
        x_inner_lo = h_span_start + overhang_ft
        x_inner_hi = h_span_end - overhang_ft
        if x_inner_hi < x_inner_lo:
            x_inner_lo, x_inner_hi = h_span_start, h_span_end

        sides = ["Left"] if y_side_mode == "Left" else (["Right"] if y_side_mode == "Right" else ["Left", "Right"])
        for sname in sides:
            if sname == "Left":
                tail = max(0.0, x_inner_lo - h_span_start)
                if tail >= 2.0:
                    x_in = x_inner_lo - tail * 0.35
                    x_out = x_inner_lo - min(tail * 0.72, tail * 0.35 + step_ft)
                else:
                    x_in = h_span_start - no_oh_offset
                    x_out = x_in - step_ft
            else:
                tail = max(0.0, h_span_end - x_inner_hi)
                if tail >= 2.0:
                    x_in = x_inner_hi + tail * 0.35
                    x_out = x_inner_hi + min(tail * 0.72, tail * 0.35 + step_ft)
                else:
                    x_in = h_span_end + no_oh_offset
                    x_out = x_in + step_ft

            line_in = DB.Line.CreateBound(DB.XYZ(x_in, y_lo - 1.0, z_plane), DB.XYZ(x_in, y_hi + 1.0, z_plane))
            if _create_dim_subtx(revit_doc, target_view, line_in, refs, dim_type) is not None:
                created_cnt += 1
            if include_overall and len(refs) > 2:
                line_out = DB.Line.CreateBound(DB.XYZ(x_out, y_lo - 1.0, z_plane), DB.XYZ(x_out, y_hi + 1.0, z_plane))
                if _create_dim_subtx(revit_doc, target_view, line_out, [refs[0], refs[-1]], dim_type) is not None:
                    created_cnt += 1

    return created_cnt


# -------------------------------------------------------------------
# DATA MODELS FOR UI BINDING
# -------------------------------------------------------------------
class ExistingGridOption(object):
    def __init__(self, grid, axis_tag, coord_ft):
        self.grid = grid
        self.name = get_elem_name(grid)
        self.axis_tag = axis_tag
        self.coord_ft = coord_ft

    def format_display(self, unit_def):
        disp = format_feet(self.coord_ft, unit_def["key"], signed=False, for_input=False)
        return "{0} ({1} = {2})".format(self.name, self.axis_tag, disp)


class CustomBayRow(object):
    def __init__(self, index, custom_name, raw_bay_ft, unit_def):
        self.Index = str(index)
        self.CustomName = custom_name or ""
        self.raw_bay_ft = raw_bay_ft
        self.BayDisplay = format_feet(raw_bay_ft, unit_def["key"], signed=False, for_input=False)

    def refresh_display(self, index, unit_def):
        self.Index = str(index)
        self.BayDisplay = format_feet(self.raw_bay_ft, unit_def["key"], signed=False, for_input=False)


class GridPreviewRow(object):
    def __init__(self, index, axis_tag, axis_slot_idx, name, coord_ft, bay_ft, span_start_ft, span_end_ft, unit_def):
        self.Index = str(index)
        self.axis_tag = axis_tag  # "X" or "Y"
        self.axis_slot_idx = int(axis_slot_idx)
        self.slot_key = (axis_tag, int(axis_slot_idx))
        self.Axis = "↕ X (Vertical)" if axis_tag == "X" else "↔ Y (Horizontal)"
        self.Name = name
        self.raw_name = name
        self.coord_ft = coord_ft
        self.bay_ft = bay_ft
        self.span_start_ft = span_start_ft
        self.span_end_ft = span_end_ft
        self.Status = "✅ Ready"
        self.can_create = True
        self.IsSelected = True

        ukey = unit_def["key"]
        self.CoordDisplay = format_feet(coord_ft, ukey, signed=False, for_input=False)
        self.BayDisplay = format_feet(0.0, ukey, signed=False, for_input=False) if abs(bay_ft) < 1e-6 else format_feet(bay_ft, ukey, signed=True, for_input=False)
        self.SpanDisplay = "{0} → {1}".format(
            format_feet(span_start_ft, ukey, signed=False, for_input=False),
            format_feet(span_end_ft, ukey, signed=False, for_input=False)
        )


# -------------------------------------------------------------------
# MAIN WPF WINDOW
# -------------------------------------------------------------------
class GridGeneratorWindow(forms.WPFWindow):
    def __init__(self, xaml_path, saved_state=None):
        self._ready = False
        forms.WPFWindow.__init__(self, xaml_path)

        self.pick_requested = False
        self.saved_state = None
        self.x_custom_bays = []
        self.y_custom_bays = []
        self.preview_items = []
        self.name_overrides = {}
        self.coord_overrides = {}
        self.selected_overrides = {}

        # 1. Populate All 10 Revit Length Units & Auto-Detect Project Default
        for u in UNIT_DEFS:
            self.UnitCombo.Items.Add(u["label"])

        if saved_state:
            init_uidx = saved_state.get("unit_idx", 0)
        else:
            init_uidx = detect_project_unit_index(doc)

        if not (0 <= init_uidx < len(UNIT_DEFS)):
            init_uidx = 0

        self.UnitCombo.SelectedIndex = init_uidx
        self._prev_unit_idx = init_uidx

        # 2. Collect Revit Grid Types
        self.grid_types = sorted(
            DB.FilteredElementCollector(doc).OfClass(DB.GridType).ToElements(),
            key=lambda gt: get_elem_name(gt).lower()
        )
        for gt in self.grid_types:
            self.GridTypeCombo.Items.Add(get_elem_name(gt))
        if self.grid_types:
            self.GridTypeCombo.SelectedIndex = 0

        # 3. Collect Existing Grids (classified into Vertical X and Horizontal Y)
        self.existing_grids = list(
            DB.FilteredElementCollector(doc)
            .OfCategory(DB.BuiltInCategory.OST_Grids)
            .WhereElementIsNotElementType()
            .ToElements()
        )
        self.ref_x_options = []
        self.ref_y_options = []
        self.existing_names = set()

        for g in self.existing_grids:
            if not isinstance(g, DB.Grid):
                continue
            self.existing_names.add(get_elem_name(g))
            if g.IsCurved:
                continue
            curve = g.Curve
            if isinstance(curve, DB.Line):
                p0 = curve.GetEndPoint(0)
                p1 = curve.GetEndPoint(1)
                dx = abs(p1.X - p0.X)
                dy = abs(p1.Y - p0.Y)
                if dy >= dx:
                    self.ref_x_options.append(ExistingGridOption(g, "X", (p0.X + p1.X) * 0.5))
                else:
                    self.ref_y_options.append(ExistingGridOption(g, "Y", (p0.Y + p1.Y) * 0.5))

        self.ref_x_options.sort(key=lambda o: o.coord_ft)
        self.ref_y_options.sort(key=lambda o: o.coord_ft)

        # 4. Populate Dimension Options & Restore State
        self.populate_dimension_options()

        if saved_state:
            self.restore_state(saved_state)
        else:
            self.apply_defaults_for_unit(UNIT_DEFS[init_uidx]["key"])

        self.populate_ref_grid_combos()
        if saved_state:
            rx = saved_state.get("ref_x_idx", 0)
            if 0 <= rx < self.RefXGridCombo.Items.Count:
                self.RefXGridCombo.SelectedIndex = rx
            ry = saved_state.get("ref_y_idx", 0)
            if 0 <= ry < self.RefYGridCombo.Items.Count:
                self.RefYGridCombo.SelectedIndex = ry

        # 5. Bind all UI events
        self.bind_events()

        # 6. Complete initialization and compute preview
        self._ready = True
        self.update_unit_labels()
        self.update_origin_panel_visibility()
        self.update_axis_mode_visibility("X")
        self.update_axis_mode_visibility("Y")
        self.update_dim_controls_enabled()
        self.update_preview()

    def populate_dimension_options(self):
        self.dim_view_options = collect_grid_dim_views(doc)
        self.TargetDimViewCombo.Items.Clear()
        if self.dim_view_options:
            for lbl, _ in self.dim_view_options:
                self.TargetDimViewCombo.Items.Add(lbl)
            self.TargetDimViewCombo.SelectedIndex = 0
        else:
            self.TargetDimViewCombo.Items.Add("(No 2D Plan views found)")
            self.TargetDimViewCombo.SelectedIndex = 0
            self.AddDimsCB.IsChecked = False
            self.AddDimsCB.IsEnabled = False

        self.dim_types, def_idx = get_linear_dimension_types(doc)
        self.DimTypeCombo.Items.Clear()
        for dt in self.dim_types:
            self.DimTypeCombo.Items.Add(get_elem_name(dt))
        if self.dim_types:
            self.DimTypeCombo.SelectedIndex = def_idx

    def update_dim_controls_enabled(self):
        enabled = bool(self.AddDimsCB.IsChecked) and bool(self.dim_view_options)
        self.TargetDimViewCombo.IsEnabled = enabled
        self.DimXSideCombo.IsEnabled = enabled
        self.DimYSideCombo.IsEnabled = enabled
        self.OverallDimCB.IsEnabled = enabled
        self.DimTypeCombo.IsEnabled = enabled

    def on_add_dims_changed(self, sender, e):
        if self._ready:
            self.update_dim_controls_enabled()

    def apply_defaults_for_unit(self, unit_key):
        d = UNIT_DEFAULTS.get(unit_key, UNIT_DEFAULTS["mm"])
        self.StartXInput.Text = d["zero"]
        self.StartYInput.Text = d["zero"]
        self.OverhangInput.Text = d["overhang"]
        self.SingleLengthInput.Text = d["single"]
        self.XSpacingInput.Text = d["spacing"]
        self.YSpacingInput.Text = d["spacing"]
        self.XCustomBayInput.Text = d["spacing"]
        self.YCustomBayInput.Text = d["spacing"]
        self.XPatternInput.Text = d["x_pat"]
        self.YPatternInput.Text = d["y_pat"]

    def current_unit(self):
        idx = self.UnitCombo.SelectedIndex
        if 0 <= idx < len(UNIT_DEFS):
            return UNIT_DEFS[idx]
        return UNIT_DEFS[0]

    def populate_ref_grid_combos(self):
        udef = self.current_unit()
        prev_x = self.RefXGridCombo.SelectedIndex
        prev_y = self.RefYGridCombo.SelectedIndex

        self.RefXGridCombo.Items.Clear()
        self.RefXGridCombo.Items.Add("-- None (Use Start X) --")
        for opt in self.ref_x_options:
            self.RefXGridCombo.Items.Add(opt.format_display(udef))
        self.RefXGridCombo.SelectedIndex = prev_x if 0 <= prev_x < self.RefXGridCombo.Items.Count else 0

        self.RefYGridCombo.Items.Clear()
        self.RefYGridCombo.Items.Add("-- None (Use Start Y) --")
        for opt in self.ref_y_options:
            self.RefYGridCombo.Items.Add(opt.format_display(udef))
        self.RefYGridCombo.SelectedIndex = prev_y if 0 <= prev_y < self.RefYGridCombo.Items.Count else 0

    def bind_events(self):
        self.OriginCoordsRadio.Checked += self.on_origin_mode_changed
        self.FromGridRadio.Checked += self.on_origin_mode_changed
        self.PickPointBtn.Click += self.on_pick_point
        self.RefXGridCombo.SelectionChanged += self.on_ref_grid_changed
        self.RefYGridCombo.SelectionChanged += self.on_ref_grid_changed
        self.UnitCombo.SelectionChanged += self.on_unit_changed

        for tb in [self.StartXInput, self.StartYInput, self.OverhangInput, self.SingleLengthInput]:
            tb.TextChanged += self.on_any_input_changed

        self.EnableXCB.Click += self.on_any_input_changed
        self.EnableYCB.Click += self.on_any_input_changed

        self.XUniformRadio.Checked += self.on_x_mode_changed
        self.XCustomRadio.Checked += self.on_x_mode_changed
        self.XIncludeStartCB.Click += self.on_any_input_changed
        self.XDirPosRadio.Checked += self.on_any_input_changed
        self.XDirNegRadio.Checked += self.on_any_input_changed
        self.XNumRadio.Checked += self.on_x_naming_style_changed
        self.XAlphaRadio.Checked += self.on_x_naming_style_changed
        self.XSkipIOCB.Click += self.on_any_input_changed
        self.XLoadPatternBtn.Click += self.on_x_load_pattern
        self.XAddCustomBtn.Click += self.on_x_add_custom
        self.XRemoveCustomBtn.Click += self.on_x_remove_custom
        self.XClearCustomBtn.Click += self.on_x_clear_custom

        for tb in [self.XSpacingInput, self.XCountInput, self.XStartValInput, self.XStepInput, self.XPrefixInput, self.XSuffixInput]:
            tb.TextChanged += self.on_any_input_changed

        self.YUniformRadio.Checked += self.on_y_mode_changed
        self.YCustomRadio.Checked += self.on_y_mode_changed
        self.YIncludeStartCB.Click += self.on_any_input_changed
        self.YDirPosRadio.Checked += self.on_any_input_changed
        self.YDirNegRadio.Checked += self.on_any_input_changed
        self.YNumRadio.Checked += self.on_y_naming_style_changed
        self.YAlphaRadio.Checked += self.on_y_naming_style_changed
        self.YSkipIOCB.Click += self.on_any_input_changed
        self.YLoadPatternBtn.Click += self.on_y_load_pattern
        self.YAddCustomBtn.Click += self.on_y_add_custom
        self.YRemoveCustomBtn.Click += self.on_y_remove_custom
        self.YClearCustomBtn.Click += self.on_y_clear_custom

        for tb in [self.YSpacingInput, self.YCountInput, self.YStartValInput, self.YStepInput, self.YPrefixInput, self.YSuffixInput]:
            tb.TextChanged += self.on_any_input_changed

        self.AutoUniqueCB.Click += self.on_any_input_changed
        self.PreviewCheckAllBtn.Click += self.on_preview_check_all
        self.PreviewUncheckAllBtn.Click += self.on_preview_uncheck_all
        self.ResetEditsBtn.Click += self.on_reset_edits
        self.AddDimsCB.Click += self.on_add_dims_changed
        self.RefreshPreviewBtn.Click += self.on_any_input_changed
        self.HelpBtn.Click += self.on_show_help
        self.CreateBtn.Click += self.on_create_grids
        self.CancelBtn.Click += self.on_cancel

        try:
            self.PreviewList.AddHandler(CheckBox.ClickEvent, RoutedEventHandler(self.on_preview_checkbox_click))
            self.PreviewList.AddHandler(UIElement.LostFocusEvent, RoutedEventHandler(self.on_preview_cell_lost_focus))
            self.PreviewList.AddHandler(UIElement.KeyDownEvent, KeyEventHandler(self.on_preview_cell_keydown))
        except Exception:
            pass

    # ---------------------------------------------------------------
    # STATE EXPORT / RESTORE (FOR CLEAN RE-OPEN AFTER PICK POINT)
    # ---------------------------------------------------------------
    def export_state(self):
        return {
            "unit_idx": self.UnitCombo.SelectedIndex,
            "grid_type_idx": self.GridTypeCombo.SelectedIndex,
            "use_origin_coords": bool(self.OriginCoordsRadio.IsChecked),
            "start_x_val": self.StartXInput.Text,
            "start_y_val": self.StartYInput.Text,
            "ref_x_idx": self.RefXGridCombo.SelectedIndex,
            "ref_y_idx": self.RefYGridCombo.SelectedIndex,
            "overhang_val": self.OverhangInput.Text,
            "single_len_val": self.SingleLengthInput.Text,
            "enable_x": bool(self.EnableXCB.IsChecked),
            "enable_y": bool(self.EnableYCB.IsChecked),
            "active_tab": self.AxisTabs.SelectedIndex,
            "auto_unique": bool(self.AutoUniqueCB.IsChecked),
            "name_overrides": dict(self.name_overrides),
            "coord_overrides": dict(self.coord_overrides),
            "selected_overrides": dict(self.selected_overrides),
            "add_dims": bool(self.AddDimsCB.IsChecked),
            "dim_view_idx": self.TargetDimViewCombo.SelectedIndex,
            "dim_x_side_idx": self.DimXSideCombo.SelectedIndex,
            "dim_y_side_idx": self.DimYSideCombo.SelectedIndex,
            "overall_dim": bool(self.OverallDimCB.IsChecked),
            "dim_type_idx": self.DimTypeCombo.SelectedIndex,
            # X settings
            "x_uniform": bool(self.XUniformRadio.IsChecked),
            "x_include_start": bool(self.XIncludeStartCB.IsChecked),
            "x_spacing": self.XSpacingInput.Text,
            "x_count": self.XCountInput.Text,
            "x_dir_pos": bool(self.XDirPosRadio.IsChecked),
            "x_pattern": self.XPatternInput.Text,
            "x_custom_bay_input": self.XCustomBayInput.Text,
            "x_custom_bays": [(r.CustomName, r.raw_bay_ft) for r in self.x_custom_bays],
            "x_num": bool(self.XNumRadio.IsChecked),
            "x_start": self.XStartValInput.Text,
            "x_step": self.XStepInput.Text,
            "x_prefix": self.XPrefixInput.Text,
            "x_suffix": self.XSuffixInput.Text,
            "x_skip_io": bool(self.XSkipIOCB.IsChecked),
            # Y settings
            "y_uniform": bool(self.YUniformRadio.IsChecked),
            "y_include_start": bool(self.YIncludeStartCB.IsChecked),
            "y_spacing": self.YSpacingInput.Text,
            "y_count": self.YCountInput.Text,
            "y_dir_pos": bool(self.YDirPosRadio.IsChecked),
            "y_pattern": self.YPatternInput.Text,
            "y_custom_bay_input": self.YCustomBayInput.Text,
            "y_custom_bays": [(r.CustomName, r.raw_bay_ft) for r in self.y_custom_bays],
            "y_num": bool(self.YNumRadio.IsChecked),
            "y_start": self.YStartValInput.Text,
            "y_step": self.YStepInput.Text,
            "y_prefix": self.YPrefixInput.Text,
            "y_suffix": self.YSuffixInput.Text,
            "y_skip_io": bool(self.YSkipIOCB.IsChecked),
        }

    def restore_state(self, st):
        uidx = st.get("unit_idx", 0)
        if 0 <= uidx < len(UNIT_DEFS):
            self.UnitCombo.SelectedIndex = uidx
            self._prev_unit_idx = uidx
        udef = self.current_unit()

        gidx = st.get("grid_type_idx", 0)
        if 0 <= gidx < self.GridTypeCombo.Items.Count:
            self.GridTypeCombo.SelectedIndex = gidx

        self.OriginCoordsRadio.IsChecked = st.get("use_origin_coords", True)
        self.FromGridRadio.IsChecked = not st.get("use_origin_coords", True)
        self.StartXInput.Text = st.get("start_x_val", "0")
        self.StartYInput.Text = st.get("start_y_val", "0")
        self.OverhangInput.Text = st.get("overhang_val", "3000")
        self.SingleLengthInput.Text = st.get("single_len_val", "20000")
        self.EnableXCB.IsChecked = st.get("enable_x", True)
        self.EnableYCB.IsChecked = st.get("enable_y", True)
        self.AxisTabs.SelectedIndex = st.get("active_tab", 0)
        self.AutoUniqueCB.IsChecked = st.get("auto_unique", True)
        self.name_overrides = dict(st.get("name_overrides", {}))
        self.coord_overrides = dict(st.get("coord_overrides", {}))
        self.selected_overrides = dict(st.get("selected_overrides", {}))
        self.AddDimsCB.IsChecked = st.get("add_dims", False)
        if 0 <= st.get("dim_view_idx", -1) < self.TargetDimViewCombo.Items.Count:
            self.TargetDimViewCombo.SelectedIndex = st["dim_view_idx"]
        if 0 <= st.get("dim_x_side_idx", -1) < self.DimXSideCombo.Items.Count:
            self.DimXSideCombo.SelectedIndex = st["dim_x_side_idx"]
        if 0 <= st.get("dim_y_side_idx", -1) < self.DimYSideCombo.Items.Count:
            self.DimYSideCombo.SelectedIndex = st["dim_y_side_idx"]
        self.OverallDimCB.IsChecked = st.get("overall_dim", True)
        if 0 <= st.get("dim_type_idx", -1) < self.DimTypeCombo.Items.Count:
            self.DimTypeCombo.SelectedIndex = st["dim_type_idx"]

        # X axis
        self.XUniformRadio.IsChecked = st.get("x_uniform", True)
        self.XCustomRadio.IsChecked = not st.get("x_uniform", True)
        self.XIncludeStartCB.IsChecked = st.get("x_include_start", True)
        self.XSpacingInput.Text = st.get("x_spacing", "6000")
        self.XCountInput.Text = st.get("x_count", "5")
        self.XDirPosRadio.IsChecked = st.get("x_dir_pos", True)
        self.XDirNegRadio.IsChecked = not st.get("x_dir_pos", True)
        self.XPatternInput.Text = st.get("x_pattern", "3x6000, 4500, 2x5000")
        self.XCustomBayInput.Text = st.get("x_custom_bay_input", "6000")
        self.x_custom_bays = [
            CustomBayRow(i, cname, bay_ft, udef)
            for i, (cname, bay_ft) in enumerate(st.get("x_custom_bays", []), 1)
        ]
        self.XCustomListView.ItemsSource = self.x_custom_bays
        self.XNumRadio.IsChecked = st.get("x_num", True)
        self.XAlphaRadio.IsChecked = not st.get("x_num", True)
        self.XStartValInput.Text = st.get("x_start", "1")
        self.XStepInput.Text = st.get("x_step", "1")
        self.XPrefixInput.Text = st.get("x_prefix", "")
        self.XSuffixInput.Text = st.get("x_suffix", "")
        self.XSkipIOCB.IsChecked = st.get("x_skip_io", False)

        # Y axis
        self.YUniformRadio.IsChecked = st.get("y_uniform", True)
        self.YCustomRadio.IsChecked = not st.get("y_uniform", True)
        self.YIncludeStartCB.IsChecked = st.get("y_include_start", True)
        self.YSpacingInput.Text = st.get("y_spacing", "6000")
        self.YCountInput.Text = st.get("y_count", "4")
        self.YDirPosRadio.IsChecked = st.get("y_dir_pos", True)
        self.YDirNegRadio.IsChecked = not st.get("y_dir_pos", True)
        self.YPatternInput.Text = st.get("y_pattern", "2x6000, 4500, 6000")
        self.YCustomBayInput.Text = st.get("y_custom_bay_input", "6000")
        self.y_custom_bays = [
            CustomBayRow(i, cname, bay_ft, udef)
            for i, (cname, bay_ft) in enumerate(st.get("y_custom_bays", []), 1)
        ]
        self.YCustomListView.ItemsSource = self.y_custom_bays
        self.YNumRadio.IsChecked = st.get("y_num", False)
        self.YAlphaRadio.IsChecked = not st.get("y_num", False)
        self.YStartValInput.Text = st.get("y_start", "A")
        self.YStepInput.Text = st.get("y_step", "1")
        self.YPrefixInput.Text = st.get("y_prefix", "")
        self.YSuffixInput.Text = st.get("y_suffix", "")
        self.YSkipIOCB.IsChecked = st.get("y_skip_io", False)

    # ---------------------------------------------------------------
    # UI EVENT HANDLERS
    # ---------------------------------------------------------------
    def on_any_input_changed(self, sender, e):
        if self._ready:
            self.update_preview()

    def on_origin_mode_changed(self, sender, e):
        if not self._ready:
            return
        self.update_origin_panel_visibility()
        self.sync_coords_from_ref_grids()
        self.update_preview()

    def update_origin_panel_visibility(self):
        use_coords = bool(self.OriginCoordsRadio.IsChecked)
        self.CoordsPanel.Visibility = Visibility.Visible if use_coords else Visibility.Collapsed
        self.RefGridsPanel.Visibility = Visibility.Collapsed if use_coords else Visibility.Visible

    def on_ref_grid_changed(self, sender, e):
        if not self._ready:
            return
        self.sync_coords_from_ref_grids()
        if not bool(self.OriginCoordsRadio.IsChecked):
            if sender == self.RefXGridCombo:
                self.XIncludeStartCB.IsChecked = (self.RefXGridCombo.SelectedIndex <= 0)
            elif sender == self.RefYGridCombo:
                self.YIncludeStartCB.IsChecked = (self.RefYGridCombo.SelectedIndex <= 0)
        self.update_preview()

    def sync_coords_from_ref_grids(self):
        if bool(self.OriginCoordsRadio.IsChecked):
            return
        ukey = self.current_unit()["key"]
        rx = self.RefXGridCombo.SelectedIndex - 1
        if 0 <= rx < len(self.ref_x_options):
            self.StartXInput.Text = format_feet(self.ref_x_options[rx].coord_ft, ukey, signed=False, for_input=True)
        ry = self.RefYGridCombo.SelectedIndex - 1
        if 0 <= ry < len(self.ref_y_options):
            self.StartYInput.Text = format_feet(self.ref_y_options[ry].coord_ft, ukey, signed=False, for_input=True)

    def on_pick_point(self, sender, e):
        self.saved_state = self.export_state()
        self.pick_requested = True
        self.Close()

    def on_unit_changed(self, sender, e):
        if not self._ready:
            return
        new_idx = self.UnitCombo.SelectedIndex
        if new_idx < 0 or new_idx >= len(UNIT_DEFS) or new_idx == self._prev_unit_idx:
            return

        old_key = UNIT_DEFS[self._prev_unit_idx]["key"]
        new_key = UNIT_DEFS[new_idx]["key"]

        self._ready = False
        for tb in [
            self.StartXInput, self.StartYInput, self.OverhangInput,
            self.SingleLengthInput, self.XSpacingInput, self.YSpacingInput,
            self.XCustomBayInput, self.YCustomBayInput
        ]:
            val_ft = parse_length_to_feet(tb.Text, old_key)
            if val_ft is not None:
                tb.Text = format_feet(val_ft, new_key, signed=False, for_input=True)

        self.XPatternInput.Text = convert_pattern_string(self.XPatternInput.Text, old_key, new_key)
        self.YPatternInput.Text = convert_pattern_string(self.YPatternInput.Text, old_key, new_key)

        self._prev_unit_idx = new_idx
        self.update_unit_labels()
        self.populate_ref_grid_combos()

        new_udef = UNIT_DEFS[new_idx]
        for idx, row in enumerate(self.x_custom_bays, 1):
            row.refresh_display(idx, new_udef)
        self.XCustomListView.ItemsSource = None
        self.XCustomListView.ItemsSource = self.x_custom_bays

        for idx, row in enumerate(self.y_custom_bays, 1):
            row.refresh_display(idx, new_udef)
        self.YCustomListView.ItemsSource = None
        self.YCustomListView.ItemsSource = self.y_custom_bays

        self._ready = True
        self.update_preview()

    def update_unit_labels(self):
        short_lbl = self.current_unit()["short"]
        self.StartXUnitLabel.Text = "Start X ({0}):".format(short_lbl)
        self.StartYUnitLabel.Text = "Start Y ({0}):".format(short_lbl)
        self.OverhangUnitLabel.Text = "Overhang ({0}):".format(short_lbl)
        self.SingleLenUnitLabel.Text = "Single-Axis Len ({0}):".format(short_lbl)
        self.XSpacingLabel.Text = "Spacing ({0}):".format(short_lbl)
        self.YSpacingLabel.Text = "Spacing ({0}):".format(short_lbl)

    def update_axis_mode_visibility(self, axis):
        if axis == "X":
            is_uni = bool(self.XUniformRadio.IsChecked)
            self.XUniformPanel.Visibility = Visibility.Visible if is_uni else Visibility.Collapsed
            self.XCustomPanel.Visibility = Visibility.Collapsed if is_uni else Visibility.Visible
        else:
            is_uni = bool(self.YUniformRadio.IsChecked)
            self.YUniformPanel.Visibility = Visibility.Visible if is_uni else Visibility.Collapsed
            self.YCustomPanel.Visibility = Visibility.Collapsed if is_uni else Visibility.Visible

    def on_x_mode_changed(self, sender, e):
        if self._ready:
            self.update_axis_mode_visibility("X")
            self.update_preview()

    def on_y_mode_changed(self, sender, e):
        if self._ready:
            self.update_axis_mode_visibility("Y")
            self.update_preview()

    def on_naming_style_changed(self, axis):
        if not self._ready:
            return
        num_radio = self.XNumRadio if axis == "X" else self.YNumRadio
        alpha_radio = self.XAlphaRadio if axis == "X" else self.YAlphaRadio
        start_box = self.XStartValInput if axis == "X" else self.YStartValInput

        cur = (start_box.Text or "").strip()
        if bool(num_radio.IsChecked) and cur.isalpha():
            start_box.Text = "1"
        elif bool(alpha_radio.IsChecked) and cur.isdigit():
            start_box.Text = "A"
        self.update_preview()

    def on_x_naming_style_changed(self, sender, e):
        self.on_naming_style_changed("X")

    def on_y_naming_style_changed(self, sender, e):
        self.on_naming_style_changed("Y")

    def apply_pattern_for_axis(self, axis):
        udef = self.current_unit()
        pat_box = self.XPatternInput if axis == "X" else self.YPatternInput
        bays_ft, err = parse_bay_pattern(pat_box.Text, udef["key"])
        if err:
            forms.alert(err, title="Invalid Pattern")
            return

        rows = []
        for idx, val_ft in enumerate(bays_ft, 1):
            rows.append(CustomBayRow(idx, "", val_ft, udef))

        if axis == "X":
            self.x_custom_bays = rows
            self.XCustomListView.ItemsSource = None
            self.XCustomListView.ItemsSource = self.x_custom_bays
        else:
            self.y_custom_bays = rows
            self.YCustomListView.ItemsSource = None
            self.YCustomListView.ItemsSource = self.y_custom_bays

        self.update_preview()

    def add_custom_bay_for_axis(self, axis):
        udef = self.current_unit()
        name_box = self.XCustomNameInput if axis == "X" else self.YCustomNameInput
        bay_box = self.XCustomBayInput if axis == "X" else self.YCustomBayInput
        target_list = self.x_custom_bays if axis == "X" else self.y_custom_bays
        list_view = self.XCustomListView if axis == "X" else self.YCustomListView

        bay_ft = parse_length_to_feet(bay_box.Text, udef["key"])
        if bay_ft is None:
            forms.alert(
                "Bay spacing must be a valid length in {0} (e.g. '6000', '6.5m', or \"20'-6\\\"\").".format(udef["short"]),
                title="Invalid Bay Spacing"
            )
            return

        custom_name = (name_box.Text or "").strip()
        row = CustomBayRow(len(target_list) + 1, custom_name, bay_ft, udef)
        target_list.append(row)
        list_view.ItemsSource = None
        list_view.ItemsSource = target_list
        name_box.Text = ""
        self.update_preview()

    def remove_custom_bay_for_axis(self, axis):
        udef = self.current_unit()
        target_list = self.x_custom_bays if axis == "X" else self.y_custom_bays
        list_view = self.XCustomListView if axis == "X" else self.YCustomListView
        sel = list_view.SelectedItem
        if sel and sel in target_list:
            target_list.remove(sel)
            for idx, row in enumerate(target_list, 1):
                row.refresh_display(idx, udef)
            list_view.ItemsSource = None
            list_view.ItemsSource = target_list
            self.update_preview()

    def clear_custom_bays_for_axis(self, axis):
        if axis == "X":
            self.x_custom_bays = []
            self.XCustomListView.ItemsSource = None
        else:
            self.y_custom_bays = []
            self.YCustomListView.ItemsSource = None
        self.update_preview()

    def on_x_load_pattern(self, sender, e):
        self.apply_pattern_for_axis("X")

    def on_y_load_pattern(self, sender, e):
        self.apply_pattern_for_axis("Y")

    def on_x_add_custom(self, sender, e):
        self.add_custom_bay_for_axis("X")

    def on_y_add_custom(self, sender, e):
        self.add_custom_bay_for_axis("Y")

    def on_x_remove_custom(self, sender, e):
        self.remove_custom_bay_for_axis("X")

    def on_y_remove_custom(self, sender, e):
        self.remove_custom_bay_for_axis("Y")

    def on_x_clear_custom(self, sender, e):
        self.clear_custom_bays_for_axis("X")

    def on_y_clear_custom(self, sender, e):
        self.clear_custom_bays_for_axis("Y")

    # ---------------------------------------------------------------
    # GEOMETRY & PREVIEW ENGINE
    # ---------------------------------------------------------------
    def safe_int(self, text):
        try:
            return int((text or "").strip())
        except ValueError:
            return None

    def build_axis_plan(self, axis, start_coord_ft):
        """Return list of (coord_ft, delta_ft, candidate_name) for an axis."""
        ukey = self.current_unit()["key"]

        if axis == "X":
            is_uni = bool(self.XUniformRadio.IsChecked)
            include_start = bool(self.XIncludeStartCB.IsChecked)
            spacing_ft = parse_length_to_feet(self.XSpacingInput.Text, ukey)
            count_val = self.safe_int(self.XCountInput.Text)
            direction = 1.0 if bool(self.XDirPosRadio.IsChecked) else -1.0
            custom_bays = self.x_custom_bays
            is_num = bool(self.XNumRadio.IsChecked)
            start_str = (self.XStartValInput.Text or "1").strip()
            step_val = self.safe_int(self.XStepInput.Text)
            prefix = self.XPrefixInput.Text or ""
            suffix = self.XSuffixInput.Text or ""
            skip_io = bool(self.XSkipIOCB.IsChecked)
        else:
            is_uni = bool(self.YUniformRadio.IsChecked)
            include_start = bool(self.YIncludeStartCB.IsChecked)
            spacing_ft = parse_length_to_feet(self.YSpacingInput.Text, ukey)
            count_val = self.safe_int(self.YCountInput.Text)
            direction = 1.0 if bool(self.YDirPosRadio.IsChecked) else -1.0
            custom_bays = self.y_custom_bays
            is_num = bool(self.YNumRadio.IsChecked)
            start_str = (self.YStartValInput.Text or "A").strip()
            step_val = self.safe_int(self.YStepInput.Text)
            prefix = self.YPrefixInput.Text or ""
            suffix = self.YSuffixInput.Text or ""
            skip_io = bool(self.YSkipIOCB.IsChecked)

        if not step_val:
            step_val = 1

        positions = []
        if is_uni:
            if spacing_ft is None or count_val is None or count_val <= 0:
                return []
            if include_start:
                for i in range(count_val):
                    delta = 0.0 if i == 0 else direction * spacing_ft
                    coord = start_coord_ft + (direction * spacing_ft * i)
                    positions.append((coord, delta, ""))
            else:
                for i in range(1, count_val + 1):
                    delta = direction * spacing_ft
                    coord = start_coord_ft + (direction * spacing_ft * i)
                    positions.append((coord, delta, ""))
        else:
            if include_start:
                positions.append((start_coord_ft, 0.0, ""))
            curr = start_coord_ft
            for row in custom_bays:
                delta = direction * row.raw_bay_ft
                curr += delta
                positions.append((curr, delta, row.CustomName.strip()))

        if is_num:
            try:
                num_start = int(start_str)
            except ValueError:
                num_start = 1
        else:
            alpha_start = alpha_to_int(start_str, skip_io=skip_io)

        planned = []
        auto_seq_idx = 0
        prev_effective_coord = start_coord_ft
        for axis_slot_idx, (coord_ft, delta_ft, override_name) in enumerate(positions, 1):
            slot_key = (axis, axis_slot_idx)
            if slot_key in self.coord_overrides:
                coord_ft = float(self.coord_overrides[slot_key])
                delta_ft = 0.0 if (axis_slot_idx == 1 and include_start) else (coord_ft - prev_effective_coord)
            elif axis_slot_idx == 1 and include_start:
                delta_ft = 0.0
            else:
                delta_ft = coord_ft - prev_effective_coord
            prev_effective_coord = coord_ft

            if override_name:
                auto_name = override_name
            elif is_num:
                val = num_start + (auto_seq_idx * step_val)
                auto_name = "{0}{1}{2}".format(prefix, val, suffix)
                auto_seq_idx += 1
            else:
                val = max(1, alpha_start + (auto_seq_idx * step_val))
                auto_name = "{0}{1}{2}".format(prefix, int_to_alpha(val, skip_io=skip_io), suffix)
                auto_seq_idx += 1

            cname = self.name_overrides[slot_key] if (slot_key in self.name_overrides and self.name_overrides[slot_key].strip()) else auto_name
            planned.append((axis_slot_idx, coord_ft, delta_ft, cname))

        return planned

    def compute_span_bounds(self, perp_coords, ref_perp_coord, origin_perp_ft, overhang_ft, single_len_ft):
        """Compute perpendicular line start & end coordinates ensuring Revit tolerance safety."""
        pts = list(perp_coords)
        if ref_perp_coord is not None and pts:
            pts.append(ref_perp_coord)

        if not pts:
            start_pt = origin_perp_ft - overhang_ft
            end_pt = origin_perp_ft + single_len_ft + overhang_ft
        else:
            lo = min(pts)
            hi = max(pts)
            if abs(hi - lo) < 0.01:
                start_pt = lo - overhang_ft
                end_pt = lo + max(single_len_ft, overhang_ft) + overhang_ft
            else:
                start_pt = lo - overhang_ft
                end_pt = hi + overhang_ft

        if (end_pt - start_pt) < 1.0:
            end_pt = start_pt + 10.0
        return (start_pt, end_pt)

    def update_preview(self):
        udef = self.current_unit()
        ukey = udef["key"]

        start_x_ft = parse_length_to_feet(self.StartXInput.Text, ukey)
        start_y_ft = parse_length_to_feet(self.StartYInput.Text, ukey)
        oh_ft = parse_length_to_feet(self.OverhangInput.Text, ukey)
        sl_ft = parse_length_to_feet(self.SingleLengthInput.Text, ukey)

        if start_x_ft is None or start_y_ft is None or oh_ft is None or sl_ft is None:
            return

        overhang_ft = max(0.0, oh_ft)
        single_len_ft = max(0.5, abs(sl_ft))

        use_ref_grids = not bool(self.OriginCoordsRadio.IsChecked)
        ref_x_coord = None
        ref_y_coord = None
        if use_ref_grids:
            rx = self.RefXGridCombo.SelectedIndex - 1
            if 0 <= rx < len(self.ref_x_options):
                ref_x_coord = self.ref_x_options[rx].coord_ft
            ry = self.RefYGridCombo.SelectedIndex - 1
            if 0 <= ry < len(self.ref_y_options):
                ref_y_coord = self.ref_y_options[ry].coord_ft

        x_plan = self.build_axis_plan("X", start_x_ft) if bool(self.EnableXCB.IsChecked) else []
        y_plan = self.build_axis_plan("Y", start_y_ft) if bool(self.EnableYCB.IsChecked) else []

        y_coords = [p[1] for p in y_plan]
        x_coords = [p[1] for p in x_plan]
        v_span_start, v_span_end = self.compute_span_bounds(y_coords, ref_y_coord, start_y_ft, overhang_ft, single_len_ft)
        h_span_start, h_span_end = self.compute_span_bounds(x_coords, ref_x_coord, start_x_ft, overhang_ft, single_len_ft)
        self._last_span_meta = (v_span_start, v_span_end, h_span_start, h_span_end, overhang_ft)

        auto_unique = bool(self.AutoUniqueCB.IsChecked)
        used_names = set(self.existing_names)

        self.preview_items = []
        row_idx = 1

        for slot_idx, coord_ft, delta_ft, cand_name in x_plan:
            row = GridPreviewRow(row_idx, "X", slot_idx, cand_name, coord_ft, delta_ft, v_span_start, v_span_end, udef)
            self._apply_uniqueness_status(row, cand_name, used_names, auto_unique)
            row.IsSelected = bool(self.selected_overrides.get(row.slot_key, True)) if row.can_create else False
            self.preview_items.append(row)
            row_idx += 1

        for slot_idx, coord_ft, delta_ft, cand_name in y_plan:
            row = GridPreviewRow(row_idx, "Y", slot_idx, cand_name, coord_ft, delta_ft, h_span_start, h_span_end, udef)
            self._apply_uniqueness_status(row, cand_name, used_names, auto_unique)
            row.IsSelected = bool(self.selected_overrides.get(row.slot_key, True)) if row.can_create else False
            self.preview_items.append(row)
            row_idx += 1

        self.PreviewList.ItemsSource = None
        self.PreviewList.ItemsSource = self.preview_items
        self._update_preview_summary()

    def _update_preview_summary(self):
        ready_x = sum(1 for r in self.preview_items if r.axis_tag == "X" and r.can_create and r.IsSelected)
        ready_y = sum(1 for r in self.preview_items if r.axis_tag == "Y" and r.can_create and r.IsSelected)
        skipped = sum(1 for r in self.preview_items if not r.can_create)
        edit_cnt = len(self.name_overrides) + len(self.coord_overrides)

        self.PreviewHeaderLabel.Text = "Computed Grids Preview ({0} items):".format(len(self.preview_items))
        summary = "Ready: {0} Vertical + {1} Horizontal = {2} Grid(s)".format(ready_x, ready_y, ready_x + ready_y)
        if edit_cnt > 0:
            summary += " | Edited: {0}".format(edit_cnt)
        if skipped > 0:
            summary += " | Skipped duplicates: {0}".format(skipped)
        self.SummaryLabel.Text = summary

    def _commit_preview_textbox(self, tb):
        if not isinstance(tb, TextBox):
            return False
        row = getattr(tb, "DataContext", None)
        if not isinstance(row, GridPreviewRow):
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
        elif tag == "Coord":
            val_ft = parse_length_to_feet(tb.Text, ukey)
            if val_ft is not None:
                self.coord_overrides[row.slot_key] = val_ft
                row.coord_ft = val_ft
                return True
        elif tag == "Bay":
            bay_ft = parse_length_to_feet(tb.Text, ukey)
            if bay_ft is not None:
                prev_coord = None
                if row.axis_slot_idx == 1:
                    start_tb = self.StartXInput if row.axis_tag == "X" else self.StartYInput
                    prev_coord = parse_length_to_feet(start_tb.Text, ukey)
                else:
                    prev_key = (row.axis_tag, row.axis_slot_idx - 1)
                    for r in self.preview_items:
                        if r.slot_key == prev_key:
                            prev_coord = r.coord_ft
                            break
                if prev_coord is not None:
                    new_coord = prev_coord + bay_ft
                    self.coord_overrides[row.slot_key] = new_coord
                    row.coord_ft = new_coord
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
            if isinstance(row, GridPreviewRow):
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
        self.coord_overrides = {}
        self.selected_overrides = {}
        self.update_preview()

    def _apply_uniqueness_status(self, row, cand_name, used_names, auto_unique):
        if cand_name not in used_names:
            row.Name = cand_name
            row.raw_name = cand_name
            row.Status = "✅ Ready"
            row.can_create = True
            used_names.add(cand_name)
        elif auto_unique:
            counter = 2
            alt = "{0} ({1})".format(cand_name, counter)
            while alt in used_names:
                counter += 1
                alt = "{0} ({1})".format(cand_name, counter)
            row.Name = alt
            row.raw_name = alt
            row.Status = "⚠️ Auto -> {0}".format(alt)
            row.can_create = True
            used_names.add(alt)
        else:
            row.Name = cand_name
            row.raw_name = cand_name
            row.Status = "⛔ Exists (Skip)"
            row.can_create = False

    def on_cancel(self, sender, e):
        self.Close()

    def on_show_help(self, sender, e):
        """Display a built-in guide explaining every field and step-by-step usage."""
        help_xaml = """<Window xmlns="http://schemas.microsoft.com/winfx/2006/xaml/presentation"
        xmlns:x="http://schemas.microsoft.com/winfx/2006/xaml"
        Title="Grid Generator — Field Guide &amp; How to Use"
        Height="620" Width="640"
        WindowStartupLocation="CenterOwner"
        Background="#F5F6F8"
        FontFamily="Segoe UI"
        ResizeMode="CanResize">
    <Grid Margin="16">
        <Grid.RowDefinitions>
            <RowDefinition Height="Auto"/>
            <RowDefinition Height="*"/>
            <RowDefinition Height="Auto"/>
        </Grid.RowDefinitions>
        <StackPanel Grid.Row="0" Margin="0,0,0,10">
            <TextBlock Text="Grid Generator — Field Guide &amp; How to Use" FontSize="17" FontWeight="Bold" Foreground="#1A1A1A"/>
            <TextBlock Text="Clear definitions of every option in the tool and recommended workflows." FontSize="12" Foreground="#666666"/>
        </StackPanel>
        <Border Grid.Row="1" Background="White" BorderBrush="#D1D5DB" BorderThickness="1" CornerRadius="6" Padding="12">
            <ScrollViewer VerticalScrollBarVisibility="Auto">
                <StackPanel Margin="0,0,8,0">
                    <TextBlock Text="1. BASE ORIGIN &amp; GLOBAL SETTINGS" FontWeight="Bold" Foreground="#007ACC" FontSize="13" Margin="0,0,0,6"/>
                    <TextBlock TextWrapping="Wrap" Margin="0,0,0,5"><Bold>Base Origin (Coordinates / Pick vs Existing Grid):</Bold> Sets where your first grid (Grid 1 / A) starts. Choose Coordinates / Pick to type Start X and Start Y manually or click Pick Point in Plan View. Choose Existing Grid to align directly with an existing grid line in the model.</TextBlock>
                    <TextBlock TextWrapping="Wrap" Margin="0,0,0,5"><Bold>Input Unit:</Bold> Auto-detects your project unit on launch and supports all 10 Revit Length units (mm, cm, dm, m, m-cm, ft, ft-in, in, frac-in, US Survey ft). Switching units automatically converts current inputs. You can also type mixed units directly (e.g. 20'-6&quot;, 6.5m).</TextBlock>
                    <TextBlock TextWrapping="Wrap" Margin="0,0,0,5"><Bold>Revit Grid Type:</Bold> Chooses the bubble head family type (e.g. 1/4&quot; Bubble or 6.5mm Bubble) applied to generated grids.</TextBlock>
                    <TextBlock TextWrapping="Wrap" Margin="0,0,0,5"><Bold>Overhang:</Bold> Extra tail length extending PAST the outermost intersecting perpendicular grids. For example, if Horizontal grids span 0' to 80' and Overhang is 10', Vertical grid lines draw from -10' to 90' so grid bubbles sit cleanly outside the building footprint.</TextBlock>
                    <TextBlock TextWrapping="Wrap" Margin="0,0,0,10"><Bold>Single-Axis Len:</Bold> Fallback total grid line length used ONLY when generating Vertical grids without Horizontal grids (or vice versa), or when the perpendicular axis has only 1 grid.</TextBlock>

                    <TextBlock Text="2. AXES &amp; SPACING MODES" FontWeight="Bold" Foreground="#007ACC" FontSize="13" Margin="0,4,0,6"/>
                    <TextBlock TextWrapping="Wrap" Margin="0,0,0,5"><Bold>Vertical Grids (Along X):</Bold> Grid lines running North-South (bottom to top) positioned along the X-axis (commonly numbered 1, 2, 3...).</TextBlock>
                    <TextBlock TextWrapping="Wrap" Margin="0,0,0,5"><Bold>Horizontal Grids (Along Y):</Bold> Grid lines running East-West (left to right) positioned along the Y-axis (commonly lettered A, B, C...).</TextBlock>
                    <TextBlock TextWrapping="Wrap" Margin="0,0,0,5"><Bold>Include grid at start (0 offset):</Bold> Places a grid right at Start X / Start Y. Keep checked for a new grid system; uncheck when extending bays from an existing grid so you do not create a duplicate on top of it.</TextBlock>
                    <TextBlock TextWrapping="Wrap" Margin="0,0,0,5"><Bold>Uniform Spacing vs Custom Bays / Pattern:</Bold> Uniform repeats one equal spacing N times. Custom Bays lets you enter varying structural bays using Quick Pattern multipliers (e.g. 3x6000, 4500, 2x5000 or 3x20'-0&quot;, 15'-6&quot;) or add bays row-by-row with optional custom names (like sub-grid 1A).</TextBlock>
                    <TextBlock TextWrapping="Wrap" Margin="0,0,0,10"><Bold>Array Direction:</Bold> Sets whether grids step Right (+X) / Left (-X) for Vertical grids, or Up (+Y) / Down (-Y) for Horizontal grids.</TextBlock>

                    <TextBlock Text="3. NAMING, INLINE EDITING &amp; DIMENSIONS" FontWeight="Bold" Foreground="#007ACC" FontSize="13" Margin="0,4,0,6"/>
                    <TextBlock TextWrapping="Wrap" Margin="0,0,0,5"><Bold>Naming Style / Start / Step / Prefix / Suffix:</Bold> Choose Numeric (1, 2, 3) or Alphabetic (A, B, C), starting value, step increment (use 2 for odd/even grids or -1 for descending), and optional Prefix/Suffix.</TextBlock>
                    <TextBlock TextWrapping="Wrap" Margin="0,0,0,5"><Bold>Skip I, O:</Bold> Follows structural drafting standards by skipping letters I and O so they are never confused with 1 and 0.</TextBlock>
                    <TextBlock TextWrapping="Wrap" Margin="0,0,0,5"><Bold>Inline Preview Editing (✎):</Bold> Click directly on any Grid Name, Position, or Bay / Delta cell in the preview table to customize individual grids (press Enter or click outside to refresh). Use Check All / Uncheck All to toggle rows or Reset Edits to restore auto values.</TextBlock>
                    <TextBlock TextWrapping="Wrap" Margin="0,0,0,5"><Bold>Add Dimensions Between Grids:</Bold> Automatically places bay-by-bay and optional overall dimensions in your chosen Plan / Structural Plan view (including the starting reference grid when extending bays).</TextBlock>
                    <TextBlock TextWrapping="Wrap" Margin="0,0,0,10"><Bold>Auto-adjust duplicate names:</Bold> Revit requires unique grid names. If '1' already exists in the project, this renames the new grid to '1 (2)' automatically; if unchecked, conflicting rows are marked Exists (Skip).</TextBlock>

                    <TextBlock Text="4. HOW TO USE (QUICK STEPS)" FontWeight="Bold" Foreground="#2EA44F" FontSize="13" Margin="0,4,0,6"/>
                    <TextBlock TextWrapping="Wrap" Margin="0,0,0,4">1. Set Base Origin: Keep (0,0), click Pick Point in View, or pick Existing Grid.</TextBlock>
                    <TextBlock TextWrapping="Wrap" Margin="0,0,0,4">2. Verify Input Unit, Grid Type, and Overhang (bubble tail extension).</TextBlock>
                    <TextBlock TextWrapping="Wrap" Margin="0,0,0,4">3. Configure Vertical Grids (X-Axis tab) and Horizontal Grids (Y-Axis tab) using Uniform or Custom Pattern bays.</TextBlock>
                    <TextBlock TextWrapping="Wrap" Margin="0,0,0,4">4. Check the Computed Grids Preview table for exact coordinates, spans, and duplicate status.</TextBlock>
                    <TextBlock TextWrapping="Wrap">5. Click Create Grids to generate the entire structural grid layout in one transaction.</TextBlock>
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
            forms.alert("Unable to open Field Guide:\n{0}".format(ex), title="Grid Generator Guide")

    def on_create_grids(self, sender, e):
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
                "No grids are queued for creation.\n"
                "Ensure at least one axis is enabled with valid spacing and unique grid names.",
                title="Grid Generator"
            )
            return

        selected_type_id = None
        gt_idx = self.GridTypeCombo.SelectedIndex
        if 0 <= gt_idx < len(self.grid_types):
            selected_type_id = self.grid_types[gt_idx].Id

        z_bot, z_top = get_project_level_z_extents()

        add_dims = bool(self.AddDimsCB.IsChecked) and bool(self.dim_view_options)
        target_dim_view = None
        if add_dims:
            dv_idx = self.TargetDimViewCombo.SelectedIndex
            if 0 <= dv_idx < len(self.dim_view_options):
                target_dim_view = self.dim_view_options[dv_idx][1]
        dim_type = None
        dt_idx = self.DimTypeCombo.SelectedIndex
        if 0 <= dt_idx < len(self.dim_types):
            dim_type = self.dim_types[dt_idx]
        x_side_mode = ["Top", "Bottom", "Both"][max(0, min(2, self.DimXSideCombo.SelectedIndex))]
        y_side_mode = ["Left", "Right", "Both"][max(0, min(2, self.DimYSideCombo.SelectedIndex))]
        include_overall = bool(self.OverallDimCB.IsChecked)

        x_grid_pairs = []
        y_grid_pairs = []
        if not bool(self.OriginCoordsRadio.IsChecked):
            rx = self.RefXGridCombo.SelectedIndex - 1
            if 0 <= rx < len(self.ref_x_options):
                x_grid_pairs.append((self.ref_x_options[rx].coord_ft, self.ref_x_options[rx].grid))
            ry = self.RefYGridCombo.SelectedIndex - 1
            if 0 <= ry < len(self.ref_y_options):
                y_grid_pairs.append((self.ref_y_options[ry].coord_ft, self.ref_y_options[ry].grid))

        created_rows = []
        error_rows = []
        created_count = 0
        dim_count = 0

        with revit.Transaction("LUDARP: Generate Grids"):
            for item in ready_items:
                try:
                    if item.axis_tag == "X":
                        pt1 = DB.XYZ(item.coord_ft, item.span_start_ft, 0.0)
                        pt2 = DB.XYZ(item.coord_ft, item.span_end_ft, 0.0)
                    else:
                        pt1 = DB.XYZ(item.span_start_ft, item.coord_ft, 0.0)
                        pt2 = DB.XYZ(item.span_end_ft, item.coord_ft, 0.0)

                    line = DB.Line.CreateBound(pt1, pt2)
                    new_grid = DB.Grid.Create(doc, line)

                    if selected_type_id and new_grid.GetTypeId() != selected_type_id:
                        try:
                            if new_grid.IsValidType(selected_type_id):
                                new_grid.ChangeTypeId(selected_type_id)
                        except Exception:
                            pass

                    if z_bot is not None and z_top is not None:
                        try:
                            new_grid.SetVerticalExtents(z_bot, z_top)
                        except Exception:
                            pass

                    new_grid.Name = item.raw_name
                    if item.axis_tag == "X":
                        x_grid_pairs.append((item.coord_ft, new_grid))
                    else:
                        y_grid_pairs.append((item.coord_ft, new_grid))
                    created_count += 1
                    created_rows.append([
                        item.Index,
                        item.Axis,
                        item.raw_name,
                        item.CoordDisplay,
                        item.SpanDisplay,
                        "✅ Created"
                    ])
                except Exception as ex:
                    error_rows.append([
                        item.Index,
                        item.Axis,
                        item.raw_name,
                        item.CoordDisplay,
                        item.SpanDisplay,
                        "❌ {0}".format(ex)
                    ])

            if add_dims and target_dim_view is not None and (x_grid_pairs or y_grid_pairs):
                try:
                    doc.Regenerate()
                except Exception:
                    pass
                v_s0, v_s1, h_s0, h_s1, oh_ft = getattr(self, "_last_span_meta", (0.0, 20.0, 0.0, 20.0, 0.0))
                dim_count = create_grid_dimensions(
                    doc, target_dim_view,
                    x_grid_pairs, y_grid_pairs,
                    v_s0, v_s1, h_s0, h_s1, oh_ft,
                    x_side_mode, y_side_mode, include_overall, dim_type
                )

        self.Close()

        output.print_md("# 📐 Grid Generator Results")
        dim_summary = " | **Dimensions Created:** `{0}` in `{1}`".format(dim_count, get_elem_name(target_dim_view)) if (add_dims and target_dim_view is not None) else ""
        output.print_md(
            "**Total Created:** `{0}` | ❌ Failed: `{1}`{2}".format(created_count, len(error_rows), dim_summary)
        )
        output.print_md("---")
        output.print_table(
            table_data=created_rows + error_rows,
            title="Generated Grids",
            columns=["#", "Axis", "Grid Name", "Position", "Line Span", "Status"],
            formats=["{}", "{}", "{}", "{}", "{}", "{}"]
        )


def main():
    xaml_path = os.path.join(os.path.dirname(__file__), "ui.xaml")
    state = None

    while True:
        win = GridGeneratorWindow(xaml_path, saved_state=state)
        win.show_dialog()

        if win.pick_requested:
            state = win.saved_state
            pt = safe_pick_point("Click start origin point for Grid System (ESC to cancel)")
            if pt is not None:
                uidx = state.get("unit_idx", 0)
                ukey = UNIT_DEFS[uidx]["key"] if 0 <= uidx < len(UNIT_DEFS) else "mm"
                state["start_x_val"] = format_feet(pt.X, ukey, signed=False, for_input=True)
                state["start_y_val"] = format_feet(pt.Y, ukey, signed=False, for_input=True)
                state["use_origin_coords"] = True
            continue
        break


if __name__ == "__main__":
    main()
