#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Thu Dec  3 2026
@author: mkibria

New version of Plotting_0.01deg_fallow_plus_barren_land_fraction_CA_2024_for_Shu_Hua_WRF_simul_09Oct2026.py
with SHRUBLAND (CDL 152) added. Data from
Create_0.01deg_fallow_barren_and_shrubland_fraction_CA_2024_for_Shu_Hua_WRF_simul_03Dec2026.py.
Fig 1: shrubland fraction alone. Fig 2: fallow + barren + shrubland fraction (classes do not overlap, so just add).
Zero-fraction cells are white; colorbar capped at 1 (a few cells ~1.02 from binning).
"""
import numpy as np
import xarray as xr
import geopandas as gpd
import matplotlib.pyplot as plt


# ── Settings ──────────────────────────────────────────────────────────────────
DATA_FILE = '/home/mkibria/research_folder/Shu_Hua_project/data/fallow_barren_and_shrubland_fraction_0.01deg_central_CA_2024.nc'
LEVELS    = np.arange(0, 1.01, 0.1)

plt.rcParams['font.size'] = 16

california = gpd.read_file('/home/mkibria/California_shapefile/california.shp').to_crs("EPSG:4326")


# ── Load data ─────────────────────────────────────────────────────────────────
ds = xr.open_dataset(DATA_FILE)
lat_min, lat_max = float(ds.lat.min()), float(ds.lat.max())
lon_min, lon_max = float(ds.lon.min()), float(ds.lon.max())

shrub    = ds['shrubland_fraction']
# fallow + barren + shrubland fraction (NaN outside CA stays NaN)
combined = ds['fallow_fraction'] + ds['barren_fraction'] + ds['shrubland_fraction']

print(f'max shrubland fraction: {float(shrub.max()):.3f}')
print(f'max fallow+barren+shrubland fraction: {float(combined.max()):.3f}')
print(f'cells with shrubland > 0: {int((shrub > 0).sum())}')
print(f'cells with fallow+barren+shrubland > 0: {int((combined > 0).sum())}')


# ── Plotting function ─────────────────────────────────────────────────────────
def plot_fraction(da, name):
    frac = da.where(da > 0)            # zero fraction -> white

    fig, ax = plt.subplots(figsize=(11, 11), dpi=300)
    # pcolormesh: colors each grid cell as a box (no smoothing between cells like contourf)
    im = ax.pcolormesh(frac.lon, frac.lat, frac, cmap='YlOrBr', vmin=0, vmax=1, shading='auto')
    california.boundary.plot(ax=ax, color='black', linewidth=0.8)

    cb = fig.colorbar(im, ax=ax, extend='max', shrink=0.85, pad=0.02, ticks=LEVELS)
    cb.set_label(f'{name} fraction', fontsize=18)
    cb.ax.tick_params(labelsize=16)

    ax.set_xlim(lon_min, lon_max)
    ax.set_ylim(lat_min, lat_max)
    ax.set_aspect('equal')
    ax.set_title(f'{name} fraction 2024, 0.01° grid', fontsize=20)
    ax.set_xlabel('Longitude (°)', fontsize=18)
    ax.set_ylabel('Latitude (°)', fontsize=18)
    ax.tick_params(labelsize=16)
    return fig


# ── Fig 1: shrubland fraction alone ───────────────────────────────────────────
fig = plot_fraction(shrub, 'Shrubland')
plt.savefig('/home/mkibria/research_folder/Shu_Hua_project/figures/shrubland_fraction_0.01deg_central_CA_2024.png', bbox_inches='tight')
plt.show()
plt.close()

# ── Fig 2: fallow + barren + shrubland fraction ───────────────────────────────
fig = plot_fraction(combined, 'Fallow + barren + shrubland')
plt.savefig('/home/mkibria/research_folder/Shu_Hua_project/figures/fallow_plus_barren_plus_shrubland_fraction_0.01deg_central_CA_2024.png', bbox_inches='tight')
plt.show()
plt.close()

ds.close()
