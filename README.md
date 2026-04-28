# nc-viewer

A tiny web app for inspecting netCDF (`.nc`) files. Drag a file in, pick a
variable, view it as a table.

Built with [Streamlit](https://streamlit.io) and
[xarray](https://xarray.dev).

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

A browser tab opens at `http://localhost:8501`. Drop a `.nc` file onto the
upload area.

## Deploy free

The app is designed to run on **Streamlit Community Cloud**
(<https://share.streamlit.io>). Sign in with GitHub, point it at this repo,
and pick `app.py` as the entry point. You get a public URL anyone can
visit — no install required on their end.

## What it shows

- File-level summary: counts of variables / coordinates / dimensions
- Dimensions table and global attributes
- A picker for any variable, with its shape, dtype, dims, and attributes
- The data itself rendered as a table:
  - 0-D → scalar
  - 1-D → one-column table indexed by the variable's coordinate
  - 2-D → full table
  - 3-D and up → defaults to a **flat** view (one row per cell, every
    dimension as a column — e.g. `time, lat, lon, value`). Toggle to a
    **2-D slice (matrix)** view to pick two dims for the axes and scrub
    through the rest with sliders.
- A "download current view as CSV" button (works for any view)

## Limits

- Files are uploaded into memory; Streamlit Cloud's free tier caps uploads
  around 200 MB.
- Only the two-axis slice view is shown for high-dimensional variables —
  this is a viewer, not an analysis tool.
