# Setup Guide

## Requirements

- ArcGIS Pro 3.x
- ArcPy available from the ArcGIS Pro Python environment
- A project containing at least one 2D map
- Road, water, and land layers styled in a clean monochrome theme

## Recommended ArcGIS Pro project structure

- **Map name:** `WallArtMap`
- **Primary road layer:** local roads / streets
- **Secondary road layer:** minor roads
- **Water layer:** rivers / harbor / lakes / coast
- **Land background:** polygon fill or neutral basemap

## Recommended symbology approach

Use simple grayscale styling in ArcGIS Pro:

- background: very light gray or white
- water: slightly darker gray fill
- major roads: dark gray
- minor roads: medium gray
- labels: off by default for minimalist art

The automation kit adds:

- page layout
- circular map frame
- title text
- subtitle/location text
- date text
- optional heart marker
- export settings

## How to use

### Option 1: Toolbox inside ArcGIS Pro

1. Open ArcGIS Pro.
2. In Catalog, right-click **Toolboxes** > **Add Toolbox**.
3. Select `MapWallArtTools.pyt` from the `scripts` folder.
4. Run **Create Single Map Print**.

### Option 2: Standalone script

Edit paths in `scripts/build_map_art.py` and run with the ArcGIS Pro Python interpreter.

## Input data

The sample CSV includes:

- `order_id`
- `title`
- `location_label`
- `date_label`
- `latitude`
- `longitude`
- `zoom_scale`
- `paper_size`
- `orientation`
- `style_name`
- `marker_type`

## Best workflow for a small print business

1. Keep one ArcGIS Pro map with your preferred base styling.
2. Feed each customer order from CSV.
3. Use the same style preset for consistency.
4. Export PDF for print and PNG for product previews.
5. Add a queue later with Python for batch generation.
