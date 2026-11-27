 
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Wed Jun  3 2026
@author: mkibria

Differences between NDVI mean products:
    (1) 16DW_2Davg - 8DW_3Davg
    (2) 16DW_2Davg - 8DW_4Davg
    (3) 8DW_4Davg  - 8DW_3Davg
Diverging bwr colormap, symmetric about 0.
"""




import numpy as np
import matplotlib.pyplot as plt
import xarray as xr
import geopandas as gpd
import matplotlib.ticker as mticker   # add near your other imports

basedir  = '/home/mkibria/research_folder/codes/Shu_Hua_project/data'
basepath = '/home/mkibria/research_folder/codes/Shu_Hua_project/figures'
california = gpd.read_file('/home/mkibria/California_shapefile/california.shp').to_crs("EPSG:4326")

# ── Input files ───────────────────────────────────────────────────────────────
f_16DW_2D = f'{basedir}/ndvi_30m_central_CA_2Days_mean_2024_for_16day_avg_data.nc'
f_8DW_4D  = f'{basedir}/ndvi_30m_central_CA_4Days_mean_2024.nc'
f_8DW_3D  = f'{basedir}/ndvi_30m_central_CA_3Days_mean_2024.nc'   

ndvi_16DW_2D = xr.open_dataset(f_16DW_2D)['NDVI']
ndvi_8DW_4D  = xr.open_dataset(f_8DW_4D)['NDVI']
ndvi_8DW_3D  = xr.open_dataset(f_8DW_3D)['NDVI']

# ── Grid alignment helper ─────────────────────────────────────────────────────
def diff_on_common_grid(a, b):
    """a - b, with b reindexed onto a's lat/lon grid (nearest, small tolerance)."""
    b_on_a = b.reindex_like(a, method='nearest', tolerance=1e-4)
    d = a - b_on_a
    n_valid = int(np.isfinite(d.values).sum())
    print(f' valid pixels in difference: {n_valid:,}')
    if n_valid == 0:
        print(' WARNING: no overlapping valid pixels — check that grids/extents match.')
    return d



# ── Diverging plot function (symmetric about 0) ───────────────────────────────
def plot_diff(dataarray, title, filename, california_boundary, abs_max=None):
    fig, ax = plt.subplots(figsize=(15, 12), dpi=300)
    plt.rcParams['font.size'] = 16

    if abs_max is None:
        # symmetric range from the data's spread (98th pct of |diff|, ignores outliers)
        abs_max = float(np.nanpercentile(np.abs(dataarray.values), 98))
        if not np.isfinite(abs_max) or abs_max == 0:
            abs_max = 1.0
    levels = np.linspace(-abs_max, abs_max, 21)   # odd count keeps 0 centered

    contour = ax.contourf(dataarray.lon, dataarray.lat, dataarray,
                          levels=levels, cmap='bwr', extend='both')

    cbar = plt.colorbar(contour, orientation='vertical', shrink=1, fraction=0.07, pad=0.02)
    cbar.set_label('NDVI difference', fontsize=30)
    cbar.ax.tick_params(labelsize=30)
    # explicit, symmetric ticks built from abs_max
    ticks = np.linspace(-abs_max, abs_max, 7)        # 7 → -0.15,-0.10,-0.05,0,0.05,0.10,0.15
    cbar.set_ticks(ticks)
    cbar.ax.yaxis.set_major_formatter(mticker.FormatStrFormatter('%.2f'))
    
    
    plt.title(title, fontsize=22)
    california_boundary.boundary.plot(ax=ax, color='black', linewidth=0.8)
    plt.xticks(fontsize=30)
    plt.yticks(fontsize=30)
    plt.savefig(filename, bbox_inches='tight')
    plt.show()
    plt.close()




# ── Compute differences ───────────────────────────────────────────────────────
print('(1) 16DW_2Davg - 8DW_3Davg')
diff1 = diff_on_common_grid(ndvi_16DW_2D, ndvi_8DW_3D)
print('(2) 16DW_2Davg - 8DW_4Davg')
diff2 = diff_on_common_grid(ndvi_16DW_2D, ndvi_8DW_4D)
print('(3) 8DW_4Davg - 8DW_3Davg')
diff3 = diff_on_common_grid(ndvi_8DW_4D, ndvi_8DW_3D)



ABX_MAX = 0.15
# ── Plot ──────────────────────────────────────────────────────────────────────
plot_diff(diff1,
    title    = 'NDVI diff: 16DW 2-day avg − 8DW 3-day avg',
    filename = f'{basepath}/ndvi_diff_16DW2D_minus_8DW3D.png',
    california_boundary = california,
    abs_max = ABX_MAX)

plot_diff(diff2,
    title    = 'NDVI diff: 16DW 2-day avg − 8DW 4-day avg',
    filename = f'{basepath}/ndvi_diff_16DW2D_minus_8DW4D.png',
    california_boundary = california,
    abs_max = ABX_MAX)

plot_diff(diff3,
    title    = 'NDVI diff: 8DW 4-day avg − 8DW 3-day avg',
    filename = f'{basepath}/ndvi_diff_8DW4D_minus_8DW3D.png',
    california_boundary = california,
    abs_max = ABX_MAX)

# ── Cleanup ───────────────────────────────────────────────────────────────────
ndvi_16DW_2D.close(); ndvi_8DW_4D.close(); ndvi_8DW_3D.close()
print('All done.')







