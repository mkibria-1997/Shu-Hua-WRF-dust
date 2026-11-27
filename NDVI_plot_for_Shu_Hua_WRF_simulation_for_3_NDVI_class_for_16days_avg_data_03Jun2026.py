#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Wed Jun  3 16:02:00 2026
@author: mkibria

Uses the 16-day-window averaged Landsat 8 mean NDVI.
Plots three NDVI categories only.
"""
import numpy as np
import matplotlib.pyplot as plt
import xarray as xr
import geopandas as gpd

# ── Data loading ────────────────────────────────────────────────────────────
ndvi_mean = xr.open_dataset(
    '/home/mkibria/research_folder/codes/Shu_Hua_project/data/'
    'ndvi_30m_central_CA_2Days_mean_2024_for_16day_avg_data.nc')['NDVI']   # ← DataArray, not Dataset

california = gpd.read_file('/home/mkibria/California_shapefile/california.shp').to_crs("EPSG:4326")

# ── Plotting function ────────────────────────────────────────────────────────
def plot_ndvi(dataarray, title, filename, california_boundary, levels=None,
              cmap='RdYlGn'):                       # ← sequential, perceptually uniform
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

# ── Paths ─────────────────────────────────────────────────────────────────────
basepath = '/home/mkibria/research_folder/codes/Shu_Hua_project/figures'

# ── NDVI classes ──────────────────────────────────────────────────────────────
ndvi_mean_lt02  = xr.where((ndvi_mean >= 0) & (ndvi_mean < 0.2),   ndvi_mean, np.nan)
ndvi_mean_02_04 = xr.where((ndvi_mean >= 0.2) & (ndvi_mean < 0.4), ndvi_mean, np.nan)
ndvi_mean_gt04  = xr.where(ndvi_mean >= 0.4,                       ndvi_mean, np.nan)

# ── Plot NDVI classes ─────────────────────────────────────────────────────────
plot_ndvi(ndvi_mean_lt02,
    title='NDVI Class: < 0.2',
    filename=f'{basepath}/ndvi_30m_central_CA_2Days_avg_for_ndvi_LT_02_16days.png',
    california_boundary=california,
    levels=np.arange(np.nanmin(ndvi_mean_lt02.values), 0.2, 0.025))

plot_ndvi(ndvi_mean_02_04,
    title='NDVI Class: 0.2 – 0.4',
    filename=f'{basepath}/ndvi_30m_central_CA_2Days_avg_for_ndvi_02_04_16days.png',
    california_boundary=california,
    levels=np.arange(0.2, 0.425, 0.025))

plot_ndvi(ndvi_mean_gt04,
    title='NDVI Class: ≥ 0.4',
    filename=f'{basepath}/ndvi_30m_central_CA_2Days_avg_for_ndvi_GT_04_16days.png',
    california_boundary=california,
    levels=np.arange(0.4, float(np.nanmax(ndvi_mean_gt04.values)) + 0.05, 0.05))


# close the dataset 
ndvi_mean.close()


