# Contributing to LUDARP PyRevit Toolkit

Thank you for helping improve **LUDARP PyRevit Toolkit for Autodesk Revit**!

## Development & Runtime Rules

1. **IronPython 2.7 Compatibility**
   - Every tool script (`script.py`) and helper engine runs inside Revit's IronPython 2.7 runtime (and optionally CPython 3 for pure unit tests).
   - Put `from __future__ import division` at the top of Python modules that perform floating-point division.
   - Avoid Python 3–only syntax (`f"..."` f-strings, type annotations, `pathlib`, `match/case`).
   - Always use `.format(...)` for string formatting.

2. **Revit API & Transaction Safety**
   - Wrap all model modifications inside `with revit.Transaction("BIMToolkit / LUDARP: <Action>"):`.
   - Use `SubTransaction` fallback isolation when batch-processing elements so a single invalid reference never rolls back an entire batch.
   - Check unit conversion helpers across both Revit `< 2021` (`DisplayUnitType`) and `>= 2022` (`ForgeTypeId` / `UnitTypeId`).

3. **Pure Logic Separation & Testing**
   - Extract non-Revit geometry, unit parsing, and naming logic into pure-Python helper modules (e.g., `level_engine.py`) so logic can be verified automatically with `unittest` outside Revit.

4. **Icons & Bundle Metadata**
   - Provide a `96x96` PNG icon (`icon.png`) matching the LUDARP dark-navy (`#0F172A`) style and complete `bundle.yaml` (`title`, `tooltip`, `author`, `version`, `tags`).

## Submitting Changes

1. Fork the repository and create a feature branch (`git checkout -b feature/my-improvement`).
2. Test your tool in Autodesk Revit via **pyRevit > Reload**.
3. Update [`README.md`](README.md), [`Toolkit_Documentation.md`](Toolkit_Documentation.md), and [`CHANGELOG.md`](CHANGELOG.md) when adding or changing user-facing features.
4. Open a Pull Request describing your changes and which Revit / pyRevit version you tested on.
