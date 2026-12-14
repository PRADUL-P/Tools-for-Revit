# -*- coding: utf-8 -*-
"""
level_engine.py - Pure Python Revit Length Unit & Level Naming/Planning Engine
Supports all 10 valid Revit Length unit types, mixed unit input parsing, quick pattern
expansion (e.g. '3x3500, 4000, 2x3200'), numeric/alphabetic/padded/elevation-tagged
level naming, and duplicate collision resolution.
Compatible with IronPython 2.7 and CPython 3.x.
"""
from __future__ import division
import re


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
    "mm":      {"zero": "0",      "spacing": "3500",   "pattern": "3x3500, 4000, 2x3200"},
    "cm":      {"zero": "0",      "spacing": "350",    "pattern": "3x350, 400, 2x320"},
    "dm":      {"zero": "0",      "spacing": "35",     "pattern": "3x35, 40, 2x32"},
    "m":       {"zero": "0",      "spacing": "3.5",    "pattern": "3x3.5, 4, 2x3.2"},
    "m_cm":    {"zero": "0.00",   "spacing": "3.50",   "pattern": "3x3.50, 4.00, 2x3.20"},
    "ft":      {"zero": "0",      "spacing": "12",     "pattern": "3x12, 14, 2x10"},
    "ft_in":   {"zero": "0'-0\"", "spacing": "12'-0\"", "pattern": "3x12'-0\", 14'-0\", 2x10'-6\""},
    "in":      {"zero": "0",      "spacing": "144",    "pattern": "3x144, 168, 2x126"},
    "frac_in": {"zero": "0\"",    "spacing": "144\"",  "pattern": "3x144\", 168\", 2x126\""},
    "us_ft":   {"zero": "0",      "spacing": "12",     "pattern": "3x12, 14, 2x10"},
}

SUPERSCRIPTS = u"⁰¹²³⁴⁵⁶⁷⁸⁹"
ALPHA_FULL = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
ALPHA_NO_IO = "ABCDEFGHJKLMNPQRSTUVWXYZ"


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


def format_fractional_inches_str(total_inches, signed=False, denom=32):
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
    """Convert internal feet into display string or editable textbox value."""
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
    s = (text or "").strip()
    if not s:
        return None
    try:
        return float(s)
    except ValueError:
        pass
    m = re.match(r'^(\d+)\s*[-\s]\s*(\d+)\s*/\s*(\d+)$', s)
    if m:
        whole = float(m.group(1))
        num = float(m.group(2))
        den = float(m.group(3))
        if abs(den) < 1e-12:
            return None
        return whole + (num / den)
    m2 = re.match(r'^(\d+)\s*/\s*(\d+)$', s)
    if m2:
        num = float(m2.group(1))
        den = float(m2.group(2))
        if abs(den) < 1e-12:
            return None
        return num / den
    return None


def parse_length_to_feet(text, default_unit_key):
    """Parse user-entered length string (with optional unit suffixes/mixed fractions) into feet."""
    raw = (text or "").strip()
    if not raw or raw in ("+", "-"):
        return None

    s = re.sub(r'(?<=\d),(?=\d{3}\b)', '', raw)
    sign = 1.0
    if s.startswith("-"):
        sign = -1.0
        s = s[1:].strip()
    elif s.startswith("+"):
        s = s[1:].strip()

    if not s:
        return None

    # 1. Compound Meters & Centimeters (e.g. "6m 25cm")
    m_mcm = re.match(r'^(\d+(?:\.\d+)?)\s*m\s+(\d+(?:\.\d+)?)\s*(?:cm)?$', s, re.IGNORECASE)
    if not m_mcm:
        m_mcm = re.match(r'^(\d+(?:\.\d+)?)m(\d+(?:\.\d+)?)cm$', s, re.IGNORECASE)
    if m_mcm:
        meters = float(m_mcm.group(1))
        cm = float(m_mcm.group(2))
        return sign * ((meters + (cm / 100.0)) / 0.3048)

    # 2. Architectural Feet-Inches (containing ')
    if "'" in s:
        parts = s.split("'", 1)
        ft_str = parts[0].strip()
        rest = parts[1].strip()
        ft_val = parse_mixed_number(ft_str) if ft_str else 0.0
        if ft_val is None:
            return None
        if rest.startswith("-"):
            rest = rest[1:].strip()
        rest = re.sub(r'(?:\"|in)\s*$', '', rest, flags=re.IGNORECASE).strip()
        in_val = 0.0 if not rest else parse_mixed_number(rest)
        if in_val is None:
            return None
        return sign * (ft_val + (in_val / 12.0))

    # 3. Standalone Inches (containing ")
    if '"' in s:
        in_str = s.replace('"', '').strip()
        in_val = parse_mixed_number(in_str)
        if in_val is None:
            return None
        return sign * (in_val / 12.0)

    # 4. Explicit unit suffix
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

    # 5. Plain numeric / fraction in currently selected unit
    val = parse_mixed_number(s)
    if val is None:
        return None
    pf = UNIT_MAP.get(default_unit_key, UNIT_DEFS[0])["per_foot"]
    return sign * (val / pf)


def int_to_alpha(n, skip_io=False):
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


def format_seq_num(val, pad=1):
    pad = max(1, int(pad))
    if val < 0:
        return "-{0}".format(str(abs(val)).zfill(pad))
    return str(val).zfill(pad)


def parse_height_pattern(pattern_text, unit_key):
    """Parse multiplier pattern like '3x3500, 4000, 2x3200' into list of feet."""
    raw = (pattern_text or "").strip()
    if not raw:
        return ([], "Please enter a level height pattern (e.g. '3x3500, 4000').")

    if any(sep in raw for sep in (",", ";", "\n", "\r")):
        tokens = [t.strip() for t in re.split(r'[,;\r\n]+', raw) if t.strip()]
    elif any(ch in raw for ch in ("'", '"', "/")):
        tokens = [raw]
    else:
        normalized = re.sub(r'(\d+)\s*[xX\*]\s*([^\s,;]+)', r'\1x\2', raw)
        tokens = [t.strip() for t in normalized.split() if t.strip()]

    heights_ft = []
    for tok in tokens:
        m = re.match(r'^(\d+)\s*[xX\*]\s*(.+)$', tok)
        if m:
            rep = int(m.group(1))
            val_str = m.group(2).strip()
            if rep <= 0 or rep > 500:
                return ([], "Repeat count in '{0}' must be between 1 and 500.".format(tok))
            val_ft = parse_length_to_feet(val_str, unit_key)
            if val_ft is None:
                return ([], "Invalid height '{0}' inside '{1}'.".format(val_str, tok))
            for _ in range(rep):
                heights_ft.append(val_ft)
        else:
            val_ft = parse_length_to_feet(tok, unit_key)
            if val_ft is None:
                return ([], "Invalid height token: '{0}'.".format(tok))
            heights_ft.append(val_ft)

    return (heights_ft, None)


def convert_pattern_string(pattern_text, old_key, new_key):
    """Convert pattern text from old unit to new unit while preserving repeat prefixes (e.g. 3x)."""
    raw = (pattern_text or "").strip()
    if not raw:
        return raw

    if any(sep in raw for sep in (",", ";", "\n", "\r")):
        tokens = [t.strip() for t in re.split(r'[,;\r\n]+', raw) if t.strip()]
    elif any(ch in raw for ch in ("'", '"', "/")):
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


def plan_levels(
    base_elev_ft,
    unit_key,
    is_uniform=True,
    spacing_ft=0.0,
    count=0,
    above=True,
    include_base=False,
    custom_entries=None,
    custom_is_step=True,
    is_numeric=True,
    start_str="1",
    step=1,
    pad=1,
    prefix="Level ",
    suffix="",
    skip_io=False,
    include_elev_tag=False,
    existing_names=None,
    auto_unique=True,
    name_overrides=None,
    elev_overrides=None,
    selected_overrides=None,
):
    """
    Compute planned levels: list of dicts with
    index, name, elev_ft, rel_offset_ft, step_ft, status, can_create, is_selected,
    and formatted display strings in unit_key.
    Supports inline preview overrides keyed by 1-based row index.
    """
    direction = 1.0 if above else -1.0
    step_val = int(step) if step else 1
    pad_val = max(1, int(pad)) if pad else 1
    existing_names = set(existing_names or [])
    used_names = set(existing_names)
    name_overrides = name_overrides or {}
    elev_overrides = elev_overrides or {}
    selected_overrides = selected_overrides or {}

    positions = []  # (elev_ft, rel_offset_ft, step_ft, override_name)
    if is_uniform:
        if count <= 0 and not include_base:
            return []
        if include_base:
            positions.append((base_elev_ft, 0.0, 0.0, ""))
        for i in range(1, max(0, int(count)) + 1):
            rel = direction * spacing_ft * i
            step_delta = direction * spacing_ft
            positions.append((base_elev_ft + rel, rel, step_delta, ""))
    else:
        custom_entries = custom_entries or []
        if not custom_entries and not include_base:
            return []
        if include_base:
            positions.append((base_elev_ft, 0.0, 0.0, ""))

        prev_elev = base_elev_ft
        curr_elev = base_elev_ft
        for cname, val_ft in custom_entries:
            if custom_is_step:
                step_delta = val_ft
                curr_elev = curr_elev + val_ft
                rel = curr_elev - base_elev_ft
            else:
                curr_elev = base_elev_ft + val_ft
                rel = val_ft
                step_delta = curr_elev - prev_elev
            prev_elev = curr_elev
            positions.append((curr_elev, rel, step_delta, (cname or "").strip()))

    if is_numeric:
        try:
            num_start = int((start_str or "1").strip())
        except ValueError:
            num_start = 1
    else:
        alpha_start = alpha_to_int(start_str, skip_io=skip_io)

    planned = []
    auto_seq_idx = 0
    prev_effective_elev = base_elev_ft

    for idx, (elev_ft, rel_ft, step_ft, override_name) in enumerate(positions, 1):
        if idx in elev_overrides:
            elev_ft = float(elev_overrides[idx])
            rel_ft = elev_ft - base_elev_ft
            step_ft = elev_ft - prev_effective_elev
        elif idx == 1 and include_base:
            step_ft = 0.0
        else:
            step_ft = elev_ft - prev_effective_elev
        prev_effective_elev = elev_ft

        if override_name:
            auto_name = override_name
        elif is_numeric:
            val = num_start + (auto_seq_idx * step_val)
            seq_txt = format_seq_num(val, pad=pad_val)
            auto_name = "{0}{1}{2}".format(prefix, seq_txt, suffix)
            auto_seq_idx += 1
        else:
            val = max(1, alpha_start + (auto_seq_idx * step_val))
            seq_txt = int_to_alpha(val, skip_io=skip_io)
            auto_name = "{0}{1}{2}".format(prefix, seq_txt, suffix)
            auto_seq_idx += 1

        if include_elev_tag and not (idx in name_overrides and name_overrides[idx].strip()):
            elev_tag = format_feet(elev_ft, unit_key, signed=True, for_input=False)
            auto_name = "{0} ({1})".format(auto_name, elev_tag)

        if idx in name_overrides and name_overrides[idx].strip():
            cand_name = name_overrides[idx].strip()
        else:
            cand_name = auto_name

        if cand_name not in used_names:
            final_name = cand_name
            status = "✅ Ready"
            can_create = True
            used_names.add(final_name)
        elif auto_unique:
            counter = 2
            alt = "{0} ({1})".format(cand_name, counter)
            while alt in used_names:
                counter += 1
                alt = "{0} ({1})".format(cand_name, counter)
            final_name = alt
            status = "⚠️ Auto -> {0}".format(alt)
            can_create = True
            used_names.add(alt)
        else:
            final_name = cand_name
            status = "⛔ Exists (Skip)"
            can_create = False

        is_sel = bool(selected_overrides.get(idx, True)) if can_create else False

        planned.append({
            "index": idx,
            "name": final_name,
            "elev_ft": elev_ft,
            "rel_offset_ft": rel_ft,
            "step_ft": step_ft,
            "status": status,
            "can_create": can_create,
            "is_selected": is_sel,
            "elev_display": format_feet(elev_ft, unit_key, signed=False, for_input=False),
            "rel_display": format_feet(0.0, unit_key, signed=False, for_input=False) if abs(rel_ft) < 1e-6 else format_feet(rel_ft, unit_key, signed=True, for_input=False),
            "step_display": format_feet(0.0, unit_key, signed=False, for_input=False) if abs(step_ft) < 1e-6 else format_feet(step_ft, unit_key, signed=True, for_input=False),
        })

    return planned
