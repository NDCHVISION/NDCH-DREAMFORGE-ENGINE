# Print files, designs 1 to 4

Built Dec 16, 2026 from the locked ChatGPT illustrations (`src/`). Each illustration was flattened to its exact spot inks, traced to vector (potrace), and given vector lettering plus the brand mark. No raster AI pixels remain in the print files.

| Design | Print file (12 x 16 in, 300 dpi, transparent) | Printed size | Inks |
|---|---|---|---|
| 1 NDCH The [Surname] Legacy | `medallion_print.png` / `.svg` | 11.0 x 12.1 in | gold #C6A94F, cream #F2EBDD |
| 2 SONNARA The Art of Leaving Early | `floorplan_print.png` / `.svg` | 8.9 x 12.5 in | cream #F2EBDD, rust #B5562E, wordmark gold |
| 3 NDCH The Seeds Were Never Just Seeds | `seeds_print.png` / `.svg` | 9.1 x 12.5 in | gold #C6A94F, cream #F2EBDD |
| 4 SONNARA Memories Never Uploaded | `filmstrip_print.png` / `.svg` | 12.0 x 7.9 in | olive #7A7D5A, terracotta #C0643F, cream #F2EBDD, wordmark gold |

Garment: Comfort Colors 1717, dark colors (Black; Pepper also works). The original black/charcoal backgrounds and shadows are knocked out, so the shirt color shows through them.

Type: SONNARA headlines in Archivo Black with the V12 SONNARA '91 wordmark; NDCH headlines in Bitter Black with the NDCH arch-Y mark (flat redraw of the 3D logo) and NDCH GOLDEN STUDIOS. All text is converted to outlines.

Design 1 is personalized. The sample says THE JOHNSON LEGACY / GENERATION III. For each order: `cd tools && python3 -c "import compose; compose.build('medallion', lambda: compose.medallion('SURNAME', 'IV'))"` (needs the `src/` file at `src/medallion.png` and `pip install potracer fonttools opencv-python`). Long surnames (over about 10 letters) need a smaller size; check the render.

Not done yet: trademark and exact-match phrase checks, Printful mockups, listings, samples.
