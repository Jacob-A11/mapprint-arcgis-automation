# Automation Notes

This kit is intentionally config-driven so it can evolve into a fully automated order pipeline.

## Good automation pattern

1. Order arrives from Shopify / Etsy / custom storefront.
2. Order data is appended to CSV or written to a database table.
3. A Python process reads the order.
4. The order is passed into ArcPy.
5. ArcGIS Pro layout is generated.
6. PDF and PNG are exported.
7. Output file names use order ID.

## Why this structure works

- styles are kept outside the code
- page sizes are standardized
- all customer-facing text is data-driven
- export naming is predictable
- single and batch workflows use the same engine

## Suggested future extensions

- multiple shape masks: circle, square, rounded rectangle
- more marker types: heart, star, house, ring
- optional road labels layer toggle
- store-specific SKU mapping
- auto-upload to cloud storage
- watermark preview mode for customer approval
