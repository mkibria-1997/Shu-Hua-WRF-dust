#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Mon Oct  5 2026
@author: mkibria

Plotting the 0.01 deg fallow land fraction and barren land fraction over Central CA 2024
(data from Create_0.01deg_fallow_and_barren_land_fraction_CA_2024_for_Shu_Hua_WRF_simul_05Oct2026.py).

Cells with zero fraction are left white so only cells with fallow (or barren) land are colored.
A few cells are slightly > 1 (up to 1.021) because of pixel-to-cell binning; colorbar is capped at 1.

"""
import numpy as np
import xarray as xr
import geopandas as gpd
import matplotlib.pyplot as plt


# ── Settings ──────────────────────────────────────────────────────────────────
DATA_FILE = '/home/mkibria/research_folder/codes/Shu_Hua_project/data/fallow_and_barren_land_fraction_0.01deg_central_CA_2024.nc'
LEVELS    = np.arange(0, 1.01, 0.1)

plt.rcParams['font.size'] = 16

california = gpd.read_file('/home/mkibria/California_shapefile/california.shp').to_crs("EPSG:4326")


# ── Load data ─────────────────────────────────────────────────────────────────
ds = xr.open_dataset(DATA_FILE)
lat_min, lat_max = float(ds.lat.min()), float(ds.lat.max())
lon_min, lon_max = float(ds.lon.min()), float(ds.lon.max())


# ── Plotting function ─────────────────────────────────────────────────────────
def plot_fraction(da, name):
    frac = da.where(da > 0)            # zero fraction -> white

    fig, ax = plt.subplots(figsize=(11, 11), dpi=300)
    im = ax.pcolormesh(frac.lon, frac.lat, frac, cmap='YlOrBr', vmin=0, vmax=1, shading='auto')
    california.boundary.plot(ax=ax, color='black', linewidth=0.8)

    cb = fig.colorbar(im, ax=ax, extend='max', shrink=0.85, pad=0.02, ticks=LEVELS)
    cb.set_label(f'{name} land fraction', fontsize=18)
    cb.ax.tick_params(labelsize=16)

    #ax.set_xlim(lon_min, lon_max)
    #ax.set_ylim(lat_min, lat_max)
    ax.set_aspect('equal')
     
    ax.set_title(f'{name} land fraction 2024, 0.01° grid', fontsize=20)
    ax.set_xlabel('Longitude (°)', fontsize=18)
    ax.set_ylabel('Latitude (°)', fontsize=18)
    ax.tick_params(labelsize=16)
    return fig


# ── Fallow land fraction ──────────────────────────────────────────────────────
fig = plot_fraction(ds['fallow_fraction'], 'Fallow')
plt.savefig('/home/mkibria/research_folder/codes/Shu_Hua_project/figures/fallow_land_fraction_0.01deg_central_CA_2024.png', bbox_inches='tight')
plt.show()
plt.close()

# ── Barren land fraction ──────────────────────────────────────────────────────
fig = plot_fraction(ds['barren_fraction'], 'Barren')
plt.savefig('/home/mkibria/research_folder/codes/Shu_Hua_project/figures/barren_land_fraction_0.01deg_central_CA_2024.png', bbox_inches='tight')
plt.show()
plt.close()

ds.close()
