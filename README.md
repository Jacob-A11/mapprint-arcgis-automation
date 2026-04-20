# ArcGIS Pro Map Wall Art Template Kit

A reusable ArcGIS Pro + ArcPy project scaffold for generating clean, modern personalized map prints for A4 and A3 output.

## What is included

- **Reusable Python toolbox** for ArcGIS Pro
- **Single-print and batch-export scripts**
- **Minimalist style presets** inspired by modern map wall art
- **A4 and A3 print specs** in portrait and landscape
- **Config-driven text and symbol styling**
- **CSV input format** for future order automation
- **Documentation** for setup, editing, and automation

## Designed for

- personalized map wall art businesses
- easy location/text updates
- future Python/ArcPy automation
- export-ready PDF and PNG output
- clean, modern, minimalist design

## Folder structure

- `scripts/` - automation scripts and ArcGIS Pro Python toolbox
- `config/` - paper sizes, style presets, typography, layout rules
- `data/` - sample CSV files for single and batch jobs
- `assets/` - vector heart marker and reference art direction assets
- `docs/` - setup, customization, and automation notes
- `output/` - destination for generated exports

## Quick start

1. Open ArcGIS Pro.
2. Create a project and add a basemap or your preferred road/water layers.
3. Copy this folder somewhere permanent.
4. In ArcGIS Pro, add the toolbox `scripts/MapWallArtTools.pyt`.
5. Run **Create Single Map Print** or **Batch Export Map Prints**.
6. Point the tool to a CSV row or JSON-style preset and export to PDF/PNG.

## Core idea

The toolkit creates layouts programmatically using ArcPy so the template is **repeatable** and not locked to one city or one manually edited layout.

## Notes

- This package does **not** include proprietary fonts. The default configuration uses safe system fonts and lets you swap in your preferred script and sans-serif fonts.
- The scripts assume ArcGIS Pro with `arcpy` available.
- The layout is built from code so it can be automated later from Python/ArcPy or scheduled batch jobs.

See `docs/SETUP.md` first.
