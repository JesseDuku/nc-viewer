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
  - 3-D and up → pick two dimensions for the table axes; the rest become
    sliders so you can scrub through slices
- A "download current view as CSV" button

## Limits

- Files are uploaded into memory; Streamlit Cloud's free tier caps uploads
  around 200 MB.
- Only the two-axis slice view is shown for high-dimensional variables —
  this is a viewer, not an analysis tool.
