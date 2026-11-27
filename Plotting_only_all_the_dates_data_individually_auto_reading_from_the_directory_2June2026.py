#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Tue Jun  2 12:40:54 2026

@author: mkibria
"""

 
"""
This code is exploratory. Did not use it for the main purpose.

Plot individual NDVI dates to check spatial coverage over Central Valley.
Auto-reads all NetCDF files from the data directory.
"""

import numpy as np
import matplotlib.pyplot as plt
import xarray as xr
import geopandas as gpd
import os

# ── Paths ────────────────────────────────────────────────────────────────────
basedir  = '/home/mkibria/research_folder/codes/Shu_Hua_project/data'
basepath = '/home/mkibria/research_folder/codes/Shu_Hua_project/figures'

california = gpd.read_file('/home/mkibria/California_shapefile/california.shp').to_crs("EPSG:4326")

# ── Auto-read all matching NetCDF files from directory ───────────────────────
ndvi_files = sorted([
    os.path.join(basedir, f)
    for f in os.listdir(basedir)
    if f.startswith('NDVI_30m_Central_CA_2024') and f.endswith('.nc')
])

print(f'Found {len(ndvi_files)} files:')
for f in ndvi_files:
    print(f'  {os.path.basename(f)}')

# ── Plotting function (unchanged) ────────────────────────────────────────────
def plot_ndvi(dataarray, title, filename, california_boundary, levels=None):
    fig, ax = plt.subplots(figsize=(15, 12), dpi=300)
    plt.rcParams['font.size'] = 16

    if levels is None:
        vmin = np.nanmin(dataarray.values)
        vmax = np.nanmax(dataarray.values)
        levels = np.linspace(vmin, vmax, 20)

    contour = ax.contourf(dataarray.lon, dataarray.lat, dataarray, levels=levels)

    cbar = plt.colorbar(contour, orientation='vertical', shrink=1, fraction=0.07, pad=0.02)
    cbar.set_label('NDVI', fontsize=30)
    cbar.ax.tick_params(labelsize=30)

    plt.title(title, fontsize=25)
    california_boundary.boundary.plot(ax=ax)
    plt.xticks(fontsize=30)
    plt.yticks(fontsize=30)
    plt.savefig(filename, bbox_inches='tight')
    plt.close()

# ── Plot each file ────────────────────────────────────────────────────────────
for filepath in ndvi_files:
    fname    = os.path.basename(filepath).replace('.nc', '')   # strip extension
    print(f'Plotting {fname}...')
    ds = xr.open_dataset(filepath)
    plot_ndvi(
        ds.Band1,
        title    = fname,
        filename = f'{basepath}/{fname}.png',
        california_boundary = california
    )
    ds.close()
    print(f'  Saved: {basepath}/{fname}.png')

print('All plots done.')