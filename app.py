import os
import tempfile

import numpy as np
import pandas as pd
import streamlit as st
import xarray as xr

st.set_page_config(page_title="nc-viewer", layout="wide")
st.title("netCDF Viewer")
st.caption("Drop a `.nc` file below to inspect its contents.")

uploaded = st.file_uploader("Choose a netCDF file", type=["nc", "nc4", "netcdf"])

if uploaded is None:
    st.info("Waiting for a file…")
    st.stop()

with tempfile.NamedTemporaryFile(suffix=".nc", delete=False) as tmp:
    tmp.write(uploaded.read())
    tmp_path = tmp.name

try:
    ds = xr.open_dataset(tmp_path)
except Exception as e:
    st.error(f"Could not read file: {e}")
    os.unlink(tmp_path)
    st.stop()

st.subheader(f"File: {uploaded.name}")
c1, c2, c3 = st.columns(3)
c1.metric("Variables", len(ds.data_vars))
c2.metric("Coordinates", len(ds.coords))
c3.metric("Dimensions", len(ds.sizes))

with st.expander("Dimensions"):
    st.dataframe(
        pd.DataFrame([{"name": k, "size": int(v)} for k, v in ds.sizes.items()]),
        use_container_width=True,
        hide_index=True,
    )

with st.expander("Global attributes"):
    if ds.attrs:
        st.dataframe(
            pd.DataFrame([{"key": k, "value": str(v)} for k, v in ds.attrs.items()]),
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.write("(none)")

st.subheader("Variables")
all_vars = list(ds.data_vars) + [c for c in ds.coords if c not in ds.data_vars]
if not all_vars:
    st.warning("No variables in file.")
    ds.close()
    os.unlink(tmp_path)
    st.stop()

choice = st.selectbox("Pick a variable", all_vars)
var = ds[choice]
st.markdown(
    f"**`{choice}`** — shape `{tuple(var.shape)}` · dtype `{var.dtype}` · dims `{tuple(var.dims)}`"
)

if var.attrs:
    with st.expander("Attributes for this variable"):
        st.dataframe(
            pd.DataFrame([{"key": k, "value": str(v)} for k, v in var.attrs.items()]),
            use_container_width=True,
            hide_index=True,
        )


def to_dataframe(da: xr.DataArray) -> pd.DataFrame:
    """Render a 0-, 1-, or 2-D DataArray as a pandas DataFrame."""
    if da.ndim == 0:
        return pd.DataFrame({da.name or "value": [da.values.item()]})
    if da.ndim == 1:
        d = da.dims[0]
        idx = pd.Index(da[d].values if d in da.coords else range(da.shape[0]), name=d)
        return pd.DataFrame({da.name or "value": da.values}, index=idx)
    r, c = da.dims
    idx = pd.Index(da[r].values if r in da.coords else range(da.shape[0]), name=r)
    cols = pd.Index(da[c].values if c in da.coords else range(da.shape[1]), name=c)
    return pd.DataFrame(da.values, index=idx, columns=cols)


if var.ndim <= 2:
    df = to_dataframe(var)
else:
    st.info(
        f"This is a {var.ndim}-D variable. Pick which two dimensions to show as the table; "
        "fix the others to a single index."
    )
    dims = list(var.dims)
    row_dim = st.selectbox("Row dimension", dims, index=len(dims) - 2, key="rowdim")
    col_dim = st.selectbox(
        "Column dimension",
        [d for d in dims if d != row_dim],
        index=0,
        key="coldim",
    )
    slicer = {}
    for d in dims:
        if d in (row_dim, col_dim):
            continue
        size = var.sizes[d]
        if size == 1:
            slicer[d] = 0
        else:
            coords = var[d].values if d in var.coords else np.arange(size)
            i = st.select_slider(
                d,
                options=list(range(size)),
                format_func=lambda j, cs=coords: str(cs[j]),
                key=f"slice_{d}",
            )
            slicer[d] = i
    sliced = var.isel(**slicer).transpose(row_dim, col_dim)
    df = to_dataframe(sliced)

st.dataframe(df, use_container_width=True)

st.download_button(
    "Download current view as CSV",
    df.to_csv().encode(),
    file_name=f"{choice}.csv",
    mime="text/csv",
)

ds.close()
try:
    os.unlink(tmp_path)
except OSError:
    pass
