# Known Notes

- ArcGIS Pro Python APIs can differ slightly by version. The toolkit targets ArcGIS Pro 3.x.
- The exact circle clipping behavior can vary depending on the CIM capabilities available in your installed version.
- For production use, keep your cartographic styling in the ArcGIS Pro map and let the script handle layout/text/export.
- If you want a more handwritten title style, install your preferred commercial-use script font on the machine running ArcGIS Pro and update `config/styles.json`.
