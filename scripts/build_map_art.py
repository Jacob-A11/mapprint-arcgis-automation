"""Create a single minimalist map wall art print in ArcGIS Pro.

Run with ArcGIS Pro's Python environment.
"""
from __future__ import annotations

import os
import sys
from typing import Any, Dict

try:
    import arcpy  # type: ignore
except ImportError as exc:  # pragma: no cover
    raise SystemExit("This script must be run from ArcGIS Pro's Python environment.") from exc

from helpers import (
    ensure_dir,
    get_page_spec,
    get_style,
    hex_to_rgb_list,
    mm_to_inches,
    project_root,
    safe_filename,
)


def _msg(text: str) -> None:
    try:
        arcpy.AddMessage(text)
    except Exception:
        print(text)


def _warning(text: str) -> None:
    try:
        arcpy.AddWarning(text)
    except Exception:
        print(f"WARNING: {text}")


def create_single_print(
    aprx_path: str,
    map_name: str,
    output_dir: str,
    order: Dict[str, Any],
    keep_layout: bool = False,
) -> Dict[str, str]:
    root = project_root()
    config_dir = os.path.join(root, "config")
    assets_dir = os.path.join(root, "assets")

    page_spec = get_page_spec(config_dir, order["paper_size"], order["orientation"])
    style = get_style(config_dir, order["style_name"])
    page_w_mm = float(page_spec["width_mm"])
    page_h_mm = float(page_spec["height_mm"])

    page_w_in = mm_to_inches(page_w_mm)
    page_h_in = mm_to_inches(page_h_mm)
    circle_d_mm = min(page_w_mm, page_h_mm) * float(style["map_circle_ratio"])
    circle_d_in = mm_to_inches(circle_d_mm)

    circle_x_in = (page_w_in - circle_d_in) / 2.0
    circle_y_in = page_h_in - mm_to_inches(page_h_mm * float(style["top_margin_ratio"])) - circle_d_in

    aprx = arcpy.mp.ArcGISProject(aprx_path)
    maps = aprx.listMaps(map_name)
    if not maps:
        raise ValueError(f"Map not found: {map_name}")
    m = maps[0]

    layout_name = f"WALL_ART_{order['order_id']}"
    layout = aprx.createLayout(page_w_in, page_h_in, "INCH", layout_name)
    _msg(f"Created layout: {layout_name}")

    # Background rectangle
    bg_geom = arcpy.Polygon(
        arcpy.Array(
            [
                arcpy.Point(0, 0),
                arcpy.Point(page_w_in, 0),
                arcpy.Point(page_w_in, page_h_in),
                arcpy.Point(0, page_h_in),
                arcpy.Point(0, 0),
            ]
        )
    )
    bg = aprx.createGraphicElement(layout, bg_geom, "RECTANGLE", name="PageBackground")
    bg_cim = bg.getDefinition("V3")
    bg_cim.symbol.symbol.symbolLayers[0].color.values = hex_to_rgb_list(style["page_background"]) + [100]
    bg.setDefinition(bg_cim)

    # Circular map frame
    circle_geom = arcpy.Point(circle_x_in + circle_d_in / 2.0, circle_y_in + circle_d_in / 2.0)
    mf = layout.createMapFrame(circle_geom, m, "Main Map Frame")
    mf.elementWidth = circle_d_in
    mf.elementHeight = circle_d_in
    mf.elementPositionX = circle_x_in
    mf.elementPositionY = circle_y_in

    # Clip into a circle via CIM geometry
    mf_cim = mf.getDefinition("V3")
    try:
        # Build a neatline/border appearance where supported.
        if hasattr(mf_cim, "graphicFrame") and hasattr(mf_cim.graphicFrame, "borderSymbol"):
            border_symbol = mf_cim.graphicFrame.borderSymbol
            border_symbol.symbol.symbolLayers[0].color.values = hex_to_rgb_list(style["border"]) + [100]
            border_symbol.symbol.symbolLayers[0].width = float(style["map_border_width_pt"])
        # Rounded clipping is handled here by setting to ellipse when supported by CIM.
        if hasattr(mf_cim, "boundaryGeometry"):
            center_x = circle_x_in + circle_d_in / 2.0
            center_y = circle_y_in + circle_d_in / 2.0
            rx = circle_d_in / 2.0
            ry = circle_d_in / 2.0
            points = []
            steps = 72
            import math
            for i in range(steps + 1):
                angle = 2 * math.pi * i / steps
                points.append(arcpy.Point(center_x + rx * math.cos(angle), center_y + ry * math.sin(angle)))
            mf_cim.boundaryGeometry = arcpy.Polygon(arcpy.Array(points))
    except Exception as exc:
        _warning(f"Could not fully apply circular CIM clipping: {exc}")
    mf.setDefinition(mf_cim)

    # Extent/camera
    sr = arcpy.SpatialReference(4326)
    center = arcpy.PointGeometry(arcpy.Point(float(order["longitude"]), float(order["latitude"])), sr)
    desc = arcpy.Describe(m)
    target_sr = desc.spatialReference if hasattr(desc, "spatialReference") else sr
    if target_sr and target_sr.factoryCode not in (0, 4326):
        center = center.projectAs(target_sr)
    extent = center.extent
    mf.camera.setExtent(extent)
    mf.camera.scale = float(order["zoom_scale"]) * float(style["map_buffer_factor"])

    # Marker layer can be handled externally if the map already contains a customer point layer.
    # Here we optionally add a simple picture marker at the center of the page, aligned above the map.
    if str(order.get("marker_type", "")).lower() == "heart":
        heart_path = os.path.join(assets_dir, "heart.svg")
        if os.path.exists(heart_path):
            picture = aprx.createPictureElement(
                layout,
                circle_geom,
                heart_path,
                name="MarkerHeart"
            )
            marker_size_in = mm_to_inches(float(style["marker_size_mm"]))
            picture.elementWidth = marker_size_in
            picture.elementHeight = marker_size_in
            picture.elementPositionX = circle_x_in + circle_d_in * 0.53
            picture.elementPositionY = circle_y_in + circle_d_in * 0.62

    # Text positions
    title_y_in = circle_y_in - mm_to_inches(page_h_mm * float(style["title_top_gap_ratio"]))
    loc_y_in = title_y_in - mm_to_inches(page_h_mm * float(style["location_top_gap_ratio"]))
    date_y_in = loc_y_in - mm_to_inches(page_h_mm * float(style["date_top_gap_ratio"]))
    center_x_in = page_w_in / 2.0

    title = aprx.createTextElement(
        layout,
        arcpy.Point(center_x_in, title_y_in),
        "POINT",
        order["title"],
        float(style["title_font_size_pt"]),
        style["title_font_family"],
        "Regular",
        name="TitleText"
    )
    title.setAnchor("CENTER_POINT")

    location = aprx.createTextElement(
        layout,
        arcpy.Point(center_x_in, loc_y_in),
        "POINT",
        str(order["location_label"]).upper(),
        float(style["location_font_size_pt"]),
        style["location_font_family"],
        "Regular",
        name="LocationText"
    )
    location.setAnchor("CENTER_POINT")
    loc_cim = location.getDefinition("V3")
    try:
        loc_cim.textGraphic.symbol.symbol.symbolLayers[0].color.values = hex_to_rgb_list("#7D7D7D") + [100]
        location.setDefinition(loc_cim)
    except Exception:
        pass

    date = aprx.createTextElement(
        layout,
        arcpy.Point(center_x_in, date_y_in),
        "POINT",
        order["date_label"],
        float(style["date_font_size_pt"]),
        style["date_font_family"],
        "Regular",
        name="DateText"
    )
    date.setAnchor("CENTER_POINT")

    ensure_dir(output_dir)
    base_name = safe_filename(str(order["order_id"]), str(order["title"]), str(order["paper_size"]), str(order["orientation"]))
    outputs: Dict[str, str] = {}

    pdf_path = os.path.join(output_dir, f"{base_name}.pdf")
    png_path = os.path.join(output_dir, f"{base_name}.png")

    if bool(order.get("export_pdf", True)):
        layout.exportToPDF(pdf_path, resolution=300, embed_fonts=True)
        outputs["pdf"] = pdf_path
        _msg(f"Exported PDF: {pdf_path}")

    if bool(order.get("export_png", True)):
        layout.exportToPNG(png_path, resolution=220, transparent_background=False)
        outputs["png"] = png_path
        _msg(f"Exported PNG: {png_path}")

    aprx.save()
    if not keep_layout:
        layout.delete()
        aprx.save()
        _msg("Temporary layout deleted after export.")

    return outputs


if __name__ == "__main__":
    # Simple manual run example.
    ROOT = project_root()
    order = {
        "order_id": "DEMO001",
        "title": "Our First Home",
        "location_label": "BALMAIN, NSW",
        "date_label": "AUGUST 2020",
        "latitude": -33.8585,
        "longitude": 151.1790,
        "zoom_scale": 18000,
        "paper_size": "A4",
        "orientation": "portrait",
        "style_name": "minimal_mono",
        "marker_type": "heart",
        "export_pdf": True,
        "export_png": True,
    }
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python build_map_art.py <aprx_path> [map_name]")
    aprx_path = sys.argv[1]
    map_name = sys.argv[2] if len(sys.argv) > 2 else "WallArtMap"
    create_single_print(aprx_path, map_name, os.path.join(ROOT, "output"), order)
