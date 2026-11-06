---
name: documents-presentations-spreadsheets-and-graphics
display-name: Documents, presentations, graphics & Canvas diagrams
description: Always read before creating, editing, converting, exporting, or visually reviewing documents, presentations, spreadsheets, PDFs, SVGs, charts, images, or Excalidraw Canvas diagrams (flows, architecture, state machines, mind maps, wireframes).
user-invocable: false
---

# Documents, Presentations, Graphics & Canvas Diagrams

When editing, preserve content and styling outside the requested changes. For forms and templates, fill only what the user asked for.

Before overwriting an Office file, check for signs it is open, such as a nearby `~$` lock file. Warn that Word may not refresh an already-open document until it is reopened.

For flows, architecture diagrams, state machines, mind maps, and wireframes, default to editable `.excalidraw` files in Bionic’s Canvas tab unless the user requests another format.

Before working with a supported format, read the corresponding guide:

- DOC, DOCX, DOTX, FODT, ODT, OTT, RTF, word-processing documents, forms, templates, or redlining: `formats/word-documents.md`
- PDF: `formats/pdf.md`
- FODP, ODP, OTP, POTX, PPS, PPSX, PPT, or PPTX presentations: `formats/presentations.md`
- CSV, FODS, ODS, OTS, XLS, XLSB, XLSX, XLT, or XLTX spreadsheets: `formats/spreadsheets.md`
- Editable diagrams, Excalidraw, or Canvas tasks: `formats/excalidraw.md`
- Charts, data visualizations, finished SVG illustrations, or other standalone graphics and images: `formats/graphics-and-images.md`

When creating or restyling visual content, also read `formats/visual-style.md` and `formats/colors.md`. When a task involves multiple formats, read every applicable guide.

## Delivery

For files generated with `run_python`, use `deliver_file_to_user` to save scratchpad output into the workspace. Link the delivered file and open it with `open_file_in_side_editor` when useful. To display a preview image, attach it with `attach_file` first.
