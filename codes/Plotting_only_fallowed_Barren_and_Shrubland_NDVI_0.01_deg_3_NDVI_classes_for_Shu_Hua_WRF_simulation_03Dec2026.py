#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Thu Dec  3 2026 (new version of the 10Oct2026 fallow+barren plot script)

@author: mkibria

Same plots as ..._fallowed_and_Barren_NDVI_..._10Oct2026.py, but reads the fallow + barren + shrubland
(CDL 61, 65, 131, 152) file from
Create_data_..._Fallowed+Barren+Shrubland_NDVI_..._Data2_03Dec2026.py. New figure names (old figures kept).

Plot mean NDVI at 0.01 deg: the mean across NDVI categories and each
category individually. 4 figures per input file, saved separately.
Loop through all the available datasets.
"""
import numpy as np
import matplotlib.pyplot as plt
import xarray as xr
import geopandas as gpd
import matplotlib.ticker as mticker

# ── PER-RUN SETTINGS ──────────────────────────────────────────────────────────
all_files = ['8DW_3D']

# ── Fixed paths ───────────────────────────────────────────────────────────────
basepath   = '/home/mkibria/research_folder/Shu_Hua_project/figures'
california = gpd.read_file('/home/mkibria/California_shapefile/california.shp').to_crs("EPSG:4326")

# class label -> (title fragment, filename fragment)
CLASS_INFO = {
    "lt_0.2":  ("NDVI < 0.2",     "ndvi_LT_02", np.linspace(0.0, 0.2, 21)),
    "0.2_0.4": ("NDVI 0.2 - 0.4", "ndvi_02_04", np.linspace(0.2, 0.4, 21)),
    "gt_0.4":  ("NDVI >= 0.4",    "ndvi_GT_04", np.linspace(0.4, 0.8, 21)),
}

# ── Plotting function ────────────────────────────────────────────────────────
def plot_fraction(dataarray, title, filename, california_boundary, levels=None,
                  cmap='RdYlGn', n_ticks=6):
    fig, ax = plt.subplots(figsize=(15, 12), dpi=300)
    plt.rcParams['font.size'] = 16
    if levels is None:
        vmin = float(np.nanpercentile(dataarray.values, 2))
        vmax = float(np.nanpercentile(dataarray.values, 98))
        levels = np.linspace(vmin, vmax, 21)
    contour = ax.contourf(dataarray.lon, dataarray.lat, dataarray,
                          levels=levels, cmap=cmap) #, extend='both'

    cbar = plt.colorbar(contour, orientation='vertical', shrink=1, fraction=0.07, pad=0.02)
    cbar.set_label('NDVI', fontsize=30)
    cbar.ax.tick_params(labelsize=30)
    cbar.set_ticks(np.linspace(levels[0], levels[-1], n_ticks))   # ← endpoints always shown
    cbar.ax.yaxis.set_major_formatter(mticker.FormatStrFormatter('%.2f'))

    plt.title(title, fontsize=25)
    california_boundary.boundary.plot(ax=ax, color='black', linewidth=0.8)
    plt.xticks(fontsize=30)
    plt.yticks(fontsize=30)
    plt.savefig(filename, bbox_inches='tight')
    plt.show()
    plt.close()

# ── Loop over datasets ────────────────────────────────────────────────────────
for FILE_LABEL in all_files:
    FRACTION_FILE = f'/home/mkibria/research_folder/Shu_Hua_project/data/ndvi_0.01deg_central_CA_{FILE_LABEL}_Fallow_Barren_and_Shrubland_ndvi_categories_2024.nc'
    ds = xr.open_dataset(FRACTION_FILE)
    frac = ds['mean_ndvi']          # dims: (ndvi_class, lat, lon)
    values = np.nanmax(frac)
    print(f"for data one {FRACTION_FILE} ====== {values}")

    # 1) mean fallowed fraction across the 3 categories
    frac_mean = frac.mean(dim="ndvi_class", skipna=True)
    plot_fraction(
        frac_mean,
        title    = f'Fallow, Barren & Shrubland NDVI 0.01Deg ({FILE_LABEL})',
        filename = f'{basepath}/fallow_barren_and_shrubland_ndvi_{FILE_LABEL}_mean.png',
        california_boundary = california,
        levels   = np.linspace(0.0, 1.0, 21),
        n_ticks  = 6)                                   # 0.00, 0.10, ... 1.00

    # 2-4) each NDVI category individually
    for cls in frac.ndvi_class.values:
        cls = str(cls)
        title_frag, file_frag, levs = CLASS_INFO[cls]
        da = frac.sel(ndvi_class=cls)
        plot_fraction(
            da,
            title    = f'Fallow, Barren & Shrubland (NDVI): {title_frag} ({FILE_LABEL})',
            filename = f'{basepath}/fallow_barren_and_shrubland_ndvi_{FILE_LABEL}_{file_frag}.png',
            california_boundary = california,
            levels   = levs, #np.linspace(0.0, 1.0, 21),
            n_ticks  = 6)

    ds.close()
    print(f'Done: {FILE_LABEL}')
    
    
    
    