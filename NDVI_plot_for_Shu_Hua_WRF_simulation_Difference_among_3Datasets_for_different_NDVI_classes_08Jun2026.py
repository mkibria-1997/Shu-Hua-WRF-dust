#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Wed Jun 8 2026
@author: mkibria

Differences among the 0.01 deg fallowed-NDVI products (mean NDVI):
    (1) 16DW_2D - 8DW_3D
    (2) 16DW_2D - 8DW_4D
    (3) 8DW_4D  - 8DW_3D
For the overall mean and each of the 3 NDVI categories -> 12 figures total.
Diverging bwr colormap, symmetric about 0, auto-scaled per difference.
"""
import numpy as np
import matplotlib.pyplot as plt
import xarray as xr
import geopandas as gpd
import matplotlib.ticker as mticker

basedir  = '/home/mkibria/research_folder/codes/Shu_Hua_project/data'
basepath = '/home/mkibria/research_folder/codes/Shu_Hua_project/figures'
california = gpd.read_file('/home/mkibria/California_shapefile/california.shp').to_crs("EPSG:4326")

# ── Load full mean_ndvi (keep ndvi_class dimension) ───────────────────────────
def load_mean_ndvi(label):
    f = f'{basedir}/ndvi_0.01deg_central_CA_{label}_fallowed_ndvi_categories_2024.nc'
    return xr.open_dataset(f)['mean_ndvi']      # dims: (ndvi_class, lat, lon)

mean_16DW_2D = load_mean_ndvi('16DW_2D')
mean_8DW_4D  = load_mean_ndvi('8DW_4D')
mean_8DW_3D  = load_mean_ndvi('8DW_3D')

# category label -> filename fragment (None = overall mean across categories)
CATEGORIES = {
    "mean":    (None,      "mean"),
    "lt_0.2":  ("lt_0.2",  "ndvi_LT_02"),
    "0.2_0.4": ("0.2_0.4", "ndvi_02_04"),
    "gt_0.4":  ("gt_0.4",  "ndvi_GT_04"),
}

# the three differences: (label, a_dataset, b_dataset, filename fragment)
DIFFS = [
    ('16DW 2-day - 8DW 3-day', mean_16DW_2D, mean_8DW_3D, '16DW2D_minus_8DW3D'),
    ('16DW 2-day - 8DW 4-day', mean_16DW_2D, mean_8DW_4D, '16DW2D_minus_8DW4D'),
    ('8DW 4-day - 8DW 3-day',  mean_8DW_4D,  mean_8DW_3D, '8DW4D_minus_8DW3D'),
]

# ── Grid alignment helper ─────────────────────────────────────────────────────
def diff_on_common_grid(a, b):
    """a - b, with b reindexed onto a's lat/lon grid (nearest, small tolerance)."""
    b_on_a = b.reindex_like(a, method='nearest', tolerance=1e-4)
    d = a - b_on_a
    n_valid = int(np.isfinite(d.values).sum())
    print(f'    valid pixels: {n_valid:,}')
    if n_valid == 0:
        print('    WARNING: no overlapping valid pixels — check grids/extents.')
    return d

# ── Diverging plot function (symmetric about 0) ───────────────────────────────
def plot_diff(dataarray, title, filename, california_boundary, abs_max=None):
    fig, ax = plt.subplots(figsize=(15, 12), dpi=300)
    plt.rcParams['font.size'] = 16

    if abs_max is None:
        abs_max = float(np.nanpercentile(np.abs(dataarray.values), 98))
        if not np.isfinite(abs_max) or abs_max == 0:
            abs_max = 1.0
    levels = np.linspace(-abs_max, abs_max, 21)

    contour = ax.contourf(dataarray.lon, dataarray.lat, dataarray,
                          levels=levels, cmap='bwr', extend='both')

    cbar = plt.colorbar(contour, orientation='vertical', shrink=1, fraction=0.07, pad=0.02)
    cbar.set_label('NDVI difference', fontsize=30)
    cbar.ax.tick_params(labelsize=30)
    cbar.set_ticks(np.linspace(-abs_max, abs_max, 7))
    cbar.ax.yaxis.set_major_formatter(mticker.FormatStrFormatter('%.2f'))

    plt.title(title, fontsize=27)
    california_boundary.boundary.plot(ax=ax, color='black', linewidth=0.8)
    plt.xticks(fontsize=30)
    plt.yticks(fontsize=30)
    plt.savefig(filename, bbox_inches='tight')
    plt.show()
    plt.close()

# ── Loop: 3 differences x (overall mean + 3 categories) = 12 figures ──────────
for diff_label, a_full, b_full, diff_frag in DIFFS:
    print(f'\n=== {diff_label} ===')
    for cat_key, (cat_sel, cat_frag) in CATEGORIES.items():
        if cat_sel is None:
            a = a_full.mean(dim="ndvi_class", skipna=True)
            b = b_full.mean(dim="ndvi_class", skipna=True)
            cat_title = 'mean'
        else:
            a = a_full.sel(ndvi_class=cat_sel)
            b = b_full.sel(ndvi_class=cat_sel)
            cat_title = cat_sel

        print(f'  [{cat_title}]')
        d = diff_on_common_grid(a, b)
        plot_diff(
            d,
            title    = f'Fallowed NDVI diff [{cat_title}]: {diff_label}',
            filename = f'{basepath}/fallow_ndvi_diff_0.01deg_{diff_frag}_{cat_frag}.png',
            california_boundary = california,
            abs_max = 0.04)

print('\nAll done. (12 figures)')



