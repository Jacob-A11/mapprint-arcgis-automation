# -*- coding: utf-8 -*-
"""ArcGIS Pro Python Toolbox for minimalist map wall art exports."""
from __future__ import annotations

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
if os.path.dirname(__file__) not in sys.path:
    sys.path.insert(0, os.path.dirname(__file__))

from build_map_art import create_single_print
from helpers import read_orders


class Toolbox(object):
    def __init__(self):
        self.label = "Map Wall Art Tools"
        self.alias = "mapwallart"
        self.tools = [CreateSingleMapPrint, BatchExportMapPrints]


class CreateSingleMapPrint(object):
    def __init__(self):
        self.label = "Create Single Map Print"
        self.description = "Generate one personalized map art export from direct parameters."
        self.canRunInBackground = False

    def getParameterInfo(self):
        import arcpy
        params = []

        p0 = arcpy.Parameter(displayName="ArcGIS Pro Project (.aprx)", name="aprx_path", datatype="DEFile", parameterType="Required", direction="Input")
        p1 = arcpy.Parameter(displayName="Map Name", name="map_name", datatype="GPString", parameterType="Required", direction="Input")
        p1.value = "WallArtMap"
        p2 = arcpy.Parameter(displayName="Output Folder", name="output_dir", datatype="DEFolder", parameterType="Required", direction="Input")
        p3 = arcpy.Parameter(displayName="Order ID", name="order_id", datatype="GPString", parameterType="Required", direction="Input")
        p4 = arcpy.Parameter(displayName="Title", name="title", datatype="GPString", parameterType="Required", direction="Input")
        p5 = arcpy.Parameter(displayName="Location Label", name="location_label", datatype="GPString", parameterType="Required", direction="Input")
        p6 = arcpy.Parameter(displayName="Date Label", name="date_label", datatype="GPString", parameterType="Required", direction="Input")
        p7 = arcpy.Parameter(displayName="Latitude", name="latitude", datatype="GPDouble", parameterType="Required", direction="Input")
        p8 = arcpy.Parameter(displayName="Longitude", name="longitude", datatype="GPDouble", parameterType="Required", direction="Input")
        p9 = arcpy.Parameter(displayName="Zoom Scale", name="zoom_scale", datatype="GPDouble", parameterType="Required", direction="Input")
        p9.value = 18000
        p10 = arcpy.Parameter(displayName="Paper Size", name="paper_size", datatype="GPString", parameterType="Required", direction="Input")
        p10.filter.list = ["A4", "A3"]
        p10.value = "A4"
        p11 = arcpy.Parameter(displayName="Orientation", name="orientation", datatype="GPString", parameterType="Required", direction="Input")
        p11.filter.list = ["portrait", "landscape"]
        p11.value = "portrait"
        p12 = arcpy.Parameter(displayName="Style Name", name="style_name", datatype="GPString", parameterType="Required", direction="Input")
        p12.filter.list = ["minimal_mono", "clean_black_white"]
        p12.value = "minimal_mono"
        p13 = arcpy.Parameter(displayName="Marker Type", name="marker_type", datatype="GPString", parameterType="Optional", direction="Input")
        p13.filter.list = ["heart", "none"]
        p13.value = "heart"
        p14 = arcpy.Parameter(displayName="Export PDF", name="export_pdf", datatype="GPBoolean", parameterType="Optional", direction="Input")
        p14.value = True
        p15 = arcpy.Parameter(displayName="Export PNG", name="export_png", datatype="GPBoolean", parameterType="Optional", direction="Input")
        p15.value = True

        params.extend([p0, p1, p2, p3, p4, p5, p6, p7, p8, p9, p10, p11, p12, p13, p14, p15])
        return params

    def isLicensed(self):
        return True

    def updateParameters(self, parameters):
        return

    def updateMessages(self, parameters):
        return

    def execute(self, parameters, messages):
        order = {
            "order_id": parameters[3].valueAsText,
            "title": parameters[4].valueAsText,
            "location_label": parameters[5].valueAsText,
            "date_label": parameters[6].valueAsText,
            "latitude": float(parameters[7].value),
            "longitude": float(parameters[8].value),
            "zoom_scale": float(parameters[9].value),
            "paper_size": parameters[10].valueAsText,
            "orientation": parameters[11].valueAsText,
            "style_name": parameters[12].valueAsText,
            "marker_type": parameters[13].valueAsText or "heart",
            "export_pdf": bool(parameters[14].value),
            "export_png": bool(parameters[15].value),
        }
        create_single_print(
            aprx_path=parameters[0].valueAsText,
            map_name=parameters[1].valueAsText,
            output_dir=parameters[2].valueAsText,
            order=order,
            keep_layout=False,
        )


class BatchExportMapPrints(object):
    def __init__(self):
        self.label = "Batch Export Map Prints"
        self.description = "Generate multiple personalized map art exports from CSV."
        self.canRunInBackground = False

    def getParameterInfo(self):
        import arcpy
        p0 = arcpy.Parameter(displayName="ArcGIS Pro Project (.aprx)", name="aprx_path", datatype="DEFile", parameterType="Required", direction="Input")
        p1 = arcpy.Parameter(displayName="Map Name", name="map_name", datatype="GPString", parameterType="Required", direction="Input")
        p1.value = "WallArtMap"
        p2 = arcpy.Parameter(displayName="Orders CSV", name="orders_csv", datatype="DEFile", parameterType="Required", direction="Input")
        p3 = arcpy.Parameter(displayName="Output Folder", name="output_dir", datatype="DEFolder", parameterType="Required", direction="Input")
        return [p0, p1, p2, p3]

    def isLicensed(self):
        return True

    def updateParameters(self, parameters):
        return

    def updateMessages(self, parameters):
        return

    def execute(self, parameters, messages):
        rows = read_orders(parameters[2].valueAsText)
        for row in rows:
            create_single_print(
                aprx_path=parameters[0].valueAsText,
                map_name=parameters[1].valueAsText,
                output_dir=parameters[3].valueAsText,
                order=row.__dict__,
                keep_layout=False,
            )
