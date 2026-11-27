#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Mon Oct  5 2026
@author: mkibria

Plotting the 30 m fallow land and barren land for California 2024
(data from Create_30m_fallow_and_barren_land_CA_2024_for_Shu_Hua_WRF_simul_05Oct2026.py).

The full CA grid is 29086 x 31561 pixels. If it is plotted directly, matplotlib/ncview
only show every Nth pixel and the small fallow fields disappear. So for each land type:
    left panel  : whole CA, fraction of fallow (or barren) pixels in 32x32 pixel blocks (~1 km)
    right panel : zoom box at native ~30 m resolution (every pixel shown)

"""
import numpy as np
import xarray as xr
import geopandas as gpd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.colors import ListedColormap, BoundaryNorm


# ── Settings ──────────────────────────────────────────────────────────────────
DATA_FILE = '/home/mkibria/research_folder/codes/Shu_Hua_project/data/fallow_and_barren_land_30m_CA_2024.nc'
FILL      = 255     # outside CA
BLOCK     = 32      # 32 x 32 pixels ~ 1 km block for the CA overview

# zoom boxes (lat_min, lat_max, lon_min, lon_max): densest 0.5 deg box of each land type
ZOOM_FALLOW = (36.28, 36.78, -120.58, -120.08)   # west side of San Joaquin Valley
ZOOM_BARREN = (36.28, 36.78, -118.58, -118.08)   # southern Sierra Nevada

plt.rcParams['font.size'] = 16

california = gpd.read_file('/home/mkibria/California_shapefile/california.shp').to_crs("EPSG:4326")


# ── Load data ─────────────────────────────────────────────────────────────────
ds = xr.open_dataset(DATA_FILE, mask_and_scale=False)


# ── Fraction of land-type pixels in BLOCK x BLOCK blocks (whole CA overview) ──
def block_fraction(da):
    x = da.where(da != FILL).astype('float32')        # outside CA -> NaN
    frac = x.coarsen(lat=BLOCK, lon=BLOCK, boundary='trim').mean()
    return frac.where(frac > 0)                       # show only blocks that have the land type


# ── Native-resolution subset for the zoom box ─────────────────────────────────
def zoom_subset(da, box):
    lat_min, lat_max, lon_min, lon_max = box
    sub = da.sel(lat=slice(lat_min, lat_max), lon=slice(lon_min, lon_max))
    return sub.where(sub != FILL)                     # outside CA -> NaN


# ── Plotting function (CA overview + native zoom) ─────────────────────────────
def plot_land(da, box, name, color):
    frac = block_fraction(da)
    sub  = zoom_subset(da, box)
    lat_min, lat_max, lon_min, lon_max = box

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(18, 9), dpi=300,
                                   gridspec_kw={'width_ratios': [1, 1.05]})

    # left: whole CA, fraction per ~1 km block
    im1 = ax1.pcolormesh(frac.lon, frac.lat, frac, cmap='YlOrBr', vmin=0, vmax=0.5, shading='auto')
    california.boundary.plot(ax=ax1, color='black', linewidth=0.8)
    ax1.add_patch(mpatches.Rectangle((lon_min, lat_min), lon_max - lon_min, lat_max - lat_min,
                                     fill=False, edgecolor='blue', linewidth=2))
    cb1 = fig.colorbar(im1, ax=ax1, extend='max', shrink=0.85, pad=0.02)
    cb1.set_label(f'{name} fraction (~1 km block)', fontsize=16)
    cb1.ax.tick_params(labelsize=14)
    ax1.set_title(f'{name} land 2024, California', fontsize=18)
    ax1.set_xlabel('Longitude (°)', fontsize=16)
    ax1.set_ylabel('Latitude (°)', fontsize=16)
    ax1.tick_params(labelsize=14)
    ax1.set_aspect('equal')

    # right: zoom box at native ~30 m (grey = other land, color = land type)
    cmap = ListedColormap(['lightgrey', color])
    norm = BoundaryNorm([-0.5, 0.5, 1.5], cmap.N)
    im2 = ax2.imshow(sub.values, origin='lower', cmap=cmap, norm=norm, interpolation='nearest',
                     extent=[float(sub.lon.min()), float(sub.lon.max()),
                             float(sub.lat.min()), float(sub.lat.max())])
    cb2 = fig.colorbar(im2, ax=ax2, ticks=[0, 1], shrink=0.85, pad=0.02)
    cb2.ax.set_yticklabels(['other land', name.lower()], fontsize=14)
    ax2.set_title(f'Zoom (blue box), native ~30 m', fontsize=18)
    ax2.set_xlabel('Longitude (°)', fontsize=16)
    ax2.tick_params(labelsize=14)
    ax2.set_aspect('equal')

    plt.tight_layout()
    return fig


# ── Fallow land ───────────────────────────────────────────────────────────────
fig = plot_land(ds['fallow_land'], ZOOM_FALLOW, 'Fallow', 'saddlebrown')
plt.savefig('/home/mkibria/research_folder/codes/Shu_Hua_project/figures/fallow_land_30m_CA_2024_with_zoom.png', bbox_inches='tight')
plt.show()
plt.close()

# ── Barren land ───────────────────────────────────────────────────────────────
fig = plot_land(ds['barren_land'], ZOOM_BARREN, 'Barren', 'darkorange')
plt.savefig('/home/mkibria/research_folder/codes/Shu_Hua_project/figures/barren_land_30m_CA_2024_with_zoom.png', bbox_inches='tight')
plt.show()
plt.close()

ds.close()
