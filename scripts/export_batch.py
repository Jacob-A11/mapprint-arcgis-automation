"""Batch export personalized map wall art prints from CSV."""
from __future__ import annotations

import os
import sys

from build_map_art import create_single_print
from helpers import project_root, read_orders


def main(aprx_path: str, csv_path: str, map_name: str = "WallArtMap") -> None:
    root = project_root()
    output_dir = os.path.join(root, "output")
    orders = read_orders(csv_path)
    for order in orders:
        create_single_print(
            aprx_path=aprx_path,
            map_name=map_name,
            output_dir=output_dir,
            order=order.__dict__,
            keep_layout=False,
        )


if __name__ == "__main__":
    if len(sys.argv) < 3:
        raise SystemExit("Usage: python export_batch.py <aprx_path> <csv_path> [map_name]")
    aprx = sys.argv[1]
    csv_path = sys.argv[2]
    map_name = sys.argv[3] if len(sys.argv) > 3 else "WallArtMap"
    main(aprx, csv_path, map_name)
