#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Mon Jun  1 16:32:24 2026
@author: mkibria

4-day average NDVI using an 8-day compositing window.
Plots three NDVI categories only.

First I used 3 days and plot and saved and then did the same thing for 4 dates because 3 dates
were not capturign the entire Central Valley. 
I only changed the file names.
"""

 
 
import numpy as np
import matplotlib.pyplot as plt
import xarray as xr
import geopandas as gpd

basedir  = '/home/mkibria/research_folder/codes/Shu_Hua_project/data'
basepath = '/home/mkibria/research_folder/codes/Shu_Hua_project/figures'
california = gpd.read_file('/home/mkibria/California_shapefile/california.shp').to_crs("EPSG:4326")

# ── Run settings ─────────────────────────────────────────────────────────────
ndays  = 4    # number of tiff files averaged
window = 8    # compositing window (days)

# ── Data loading ─────────────────────────────────────────────────────────────
ndvi_mean = xr.open_dataset(f'{basedir}/ndvi_30m_central_CA_4Days_mean_2024.nc')['NDVI']  # ← DataArray

# ── Plotting function ────────────────────────────────────────────────────────
def plot_ndvi(dataarray, title, filename, california_boundary, levels=None, cmap='RdYlGn'):
    fig, ax = plt.subplots(figsize=(15, 12), dpi=300)
    plt.rcParams['font.size'] = 16

    if levels is None:
        # clip to the data's actual spread so contrast lands where the data is
        vmin = float(np.nanpercentile(dataarray.values, 2))
        vmax = float(np.nanpercentile(dataarray.values, 98))
        levels = np.linspace(vmin, vmax, 21)

    contour = ax.contourf(dataarray.lon, dataarray.lat, dataarray,
                          levels=levels, cmap=cmap, extend='both')

    cbar = plt.colorbar(contour, orientation='vertical', shrink=1, fraction=0.07, pad=0.02)
    cbar.set_label('NDVI', fontsize=30)
    cbar.ax.tick_params(labelsize=30)

    plt.title(title, fontsize=25)
    california_boundary.boundary.plot(ax=ax, color='black', linewidth=0.8)
    plt.xticks(fontsize=30)
    plt.yticks(fontsize=30)
    plt.savefig(filename, bbox_inches='tight')
    plt.show()
    plt.close()

# ── NDVI classes ──────────────────────────────────────────────────────────────
ndvi_mean_lt02  = xr.where((ndvi_mean >= 0) & (ndvi_mean < 0.2),   ndvi_mean, np.nan)
ndvi_mean_02_04 = xr.where((ndvi_mean >= 0.2) & (ndvi_mean < 0.4), ndvi_mean, np.nan)
ndvi_mean_gt04  = xr.where(ndvi_mean >= 0.4,                       ndvi_mean, np.nan)

# ── Plot NDVI classes ─────────────────────────────────────────────────────────
plot_ndvi(ndvi_mean_lt02,
    title    = f'NDVI Class: < 0.2 ({window}-day window, {ndays} files)',
    filename = f'{basepath}/ndvi_30m_central_CA_{ndays}Days_avg_for_{window}day_ndvi_LT_02.png',
    california_boundary = california,
    levels   = np.arange(np.nanmin(ndvi_mean_lt02.values), 0.2, 0.025))

plot_ndvi(ndvi_mean_02_04,
    title    = f'NDVI Class: 0.2 – 0.4 ({window}-day window, {ndays} files)',
    filename = f'{basepath}/ndvi_30m_central_CA_{ndays}Days_avg_for_{window}day_ndvi_02_04.png',
    california_boundary = california,
    levels   = np.arange(0.2, 0.425, 0.025))

plot_ndvi(ndvi_mean_gt04,
    title    = f'NDVI Class: ≥ 0.4 ({window}-day window, {ndays} files)',
    filename = f'{basepath}/ndvi_30m_central_CA_{ndays}Days_avg_for_{window}day_ndvi_GT_04.png',
    california_boundary = california,
    levels   = np.arange(0.4, float(np.nanmax(ndvi_mean_gt04.values)) + 0.05, 0.05))

# ── Close dataset ─────────────────────────────────────────────────────────────
ndvi_mean.close()
print('All done.')


