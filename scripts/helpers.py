"""Helper functions for ArcGIS Pro map wall art generation."""
from __future__ import annotations

import csv
import json
import os
from dataclasses import dataclass
from typing import Any, Dict, List, Tuple

MM_PER_INCH = 25.4
POINTS_PER_INCH = 72.0


@dataclass
class OrderRow:
    order_id: str
    title: str
    location_label: str
    date_label: str
    latitude: float
    longitude: float
    zoom_scale: float
    paper_size: str
    orientation: str
    style_name: str
    marker_type: str
    export_pdf: bool
    export_png: bool


class ConfigError(Exception):
    pass


def project_root() -> str:
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load_json(path: str) -> Dict[str, Any]:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def mm_to_inches(mm: float) -> float:
    return mm / MM_PER_INCH


def mm_to_points(mm: float) -> float:
    return mm / MM_PER_INCH * POINTS_PER_INCH


def hex_to_rgb_list(color: str) -> List[int]:
    value = color.strip().lstrip("#")
    if len(value) != 6:
        raise ValueError(f"Invalid hex color: {color}")
    return [int(value[i:i+2], 16) for i in (0, 2, 4)]


def bool_from_string(value: Any) -> bool:
    if isinstance(value, bool):
        return value
    return str(value).strip().upper() in {"TRUE", "1", "YES", "Y"}


def read_orders(csv_path: str) -> List[OrderRow]:
    rows: List[OrderRow] = []
    with open(csv_path, "r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(
                OrderRow(
                    order_id=str(row["order_id"]),
                    title=str(row["title"]),
                    location_label=str(row["location_label"]),
                    date_label=str(row["date_label"]),
                    latitude=float(row["latitude"]),
                    longitude=float(row["longitude"]),
                    zoom_scale=float(row["zoom_scale"]),
                    paper_size=str(row["paper_size"]),
                    orientation=str(row["orientation"]),
                    style_name=str(row["style_name"]),
                    marker_type=str(row.get("marker_type", "heart") or "heart"),
                    export_pdf=bool_from_string(row.get("export_pdf", "TRUE")),
                    export_png=bool_from_string(row.get("export_png", "TRUE")),
                )
            )
    return rows


def get_page_spec(config_dir: str, paper_size: str, orientation: str) -> Dict[str, Any]:
    sizes = load_json(os.path.join(config_dir, "paper_sizes.json"))
    key = f"{paper_size}_{orientation}"
    if key not in sizes:
        raise ConfigError(f"Unknown page spec: {key}")
    return sizes[key]


def get_style(config_dir: str, style_name: str) -> Dict[str, Any]:
    styles = load_json(os.path.join(config_dir, "styles.json"))
    if style_name not in styles:
        raise ConfigError(f"Unknown style: {style_name}")
    return styles[style_name]


def ensure_dir(path: str) -> None:
    os.makedirs(path, exist_ok=True)


def safe_filename(*parts: str, ext: str = "") -> str:
    text = "_".join([p for p in parts if p])
    clean = "".join(ch if ch.isalnum() or ch in {"-", "_"} else "_" for ch in text)
    clean = "_".join([p for p in clean.split("_") if p])
    return f"{clean}{ext}" if ext else clean


def page_geometry_mm(page_spec: Dict[str, Any]) -> Tuple[float, float]:
    return float(page_spec["width_mm"]), float(page_spec["height_mm"])
