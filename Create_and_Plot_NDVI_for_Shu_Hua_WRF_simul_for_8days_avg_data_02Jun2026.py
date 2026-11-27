
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Mon Jun  1 16:32:24 2026
@author: mkibria

Takes two/three NDVI datasets, averages them, plots each date and the mean,
 

First I used 3 days and plot and saved and then did the same thing for 4 dates because 3 dates
were not capturign the entire Central Valley. 
I only changed the file names.
"""


import numpy as np
import matplotlib.pyplot as plt
import xarray as xr
import geopandas as gpd
import os

# ── GLOBAL DATE CONFIGURATION — change dates here only ──────────────────────
DATES = [
    #'2024-10-16',
    '2024-10-24',
    '2024-11-01',
    '2024-11-09',
]
# ────────────────────────────────────────────────────────────────────────────

basedir  = '/home/mkibria/research_folder/codes/Shu_Hua_project/data'
basepath = '/home/mkibria/research_folder/codes/Shu_Hua_project/figures'

california = gpd.read_file('/home/mkibria/California_shapefile/california.shp').to_crs("EPSG:4326")

# ── Auto-load files using global dates ──────────────────────────────────────
ndvi_datasets = {}
for date in DATES:
    d = date.replace('-', '_')
    filepath = f'{basedir}/NDVI_30m_Central_CA_{d}_8days_online_method.nc'
    if os.path.exists(filepath):
        ndvi_datasets[date] = xr.open_dataset(filepath)
        print(f'Loaded: {os.path.basename(filepath)}')
    else:
        print(f'WARNING: File not found for {date}: {filepath}')

# ── Stack and compute mean using global dates ────────────────────────────────
ndvi_stack = xr.concat([
    ndvi_datasets[date].Band1.expand_dims(time=[np.datetime64(date)])
    for date in DATES
], dim="time")

ndvi_mean = ndvi_stack.mean(dim="time", skipna=True)

# ── Save with description using global dates ─────────────────────────────────
ndays   = len(DATES)
outfile = f'{basedir}/ndvi_30m_central_CA_{ndays}Days_mean_2024.nc'
 

ndvi_mean.to_dataset(name='NDVI').assign_attrs({
    'description'     : f'Mean NDVI computed from {ndays} Landsat 8 8-day composites over Central California',
    'dates_used'      : ', '.join(DATES),
    'number_of_dates' : ndays,
    'source'          : 'Landsat 8 OLI/TIRS C02 T1_L2, USGS/Google Earth Engine',
    'spatial_coverage': 'California Central Valley (34.79N-40.45N, 123.07W-117.62W)',
    'resolution'      : '30m',
    'created_by'      : 'mkibria',
}).to_netcdf(
    outfile,
    encoding={
        'NDVI': {
            'zlib'     : True,
            'complevel': 5,
            'dtype'    : 'float32'
        }
    }
)
print(f'Saved: {outfile}')

 


# ── Plotting function ────────────────────────────────────────────────────────


def plot_ndvi(dataarray, title, filename, california_boundary, levels=None):
    fig, ax = plt.subplots(figsize=(15, 12), dpi=300)
    plt.rcParams['font.size'] = 16

    if levels is None:
        vmin = 0 #np.nanmin(dataarray.values)
        vmax = 1 #np.nanmax(dataarray.values)
        # Make colorbar symmetric around 0
        abs_max = max(abs(vmin), abs(vmax))
        #levels = np.linspace(-abs_max, abs_max, 21)  # odd number keeps 0 in the middle
        levels = np.arange(vmin, vmax, 0.1)

    contour = ax.contourf(dataarray.lon, dataarray.lat, dataarray,
                          levels=levels, cmap='RdYlGn',  # bwr coolwarm_r RdYlBu PiYG 
                          extend='both')

    cbar = plt.colorbar(contour, orientation='vertical', shrink=1, fraction=0.07, pad=0.02)
    cbar.set_label('NDVI', fontsize=30)
    cbar.ax.tick_params(labelsize=30)

    # Add a clear line at 0 on the colorbar
    #cbar.ax.axhline(y=0, color='black', linewidth=1.5)

    plt.title(title, fontsize=25)
    california_boundary.boundary.plot(ax=ax)
    plt.xticks(fontsize=30)
    plt.yticks(fontsize=30)
    plt.savefig(filename, bbox_inches='tight')
    plt.show()
    plt.close()



# ── Plot mean ────────────────────────────────────────────────────────────────
plot_ndvi(ndvi_mean,
    title    = f'NDVI-30m Central CA {ndays}Dates avg (8D window)',
    filename = f'{basepath}/ndvi_30m_central_CA_{ndays}Days_average.png',
    california_boundary = california)

 
# ── Plot each individual date using global dates ─────────────────────────────
for date in DATES:
    d = date.replace('-', '_')
    plot_ndvi(
        ndvi_datasets[date].Band1,
        title    = f'NDVI-30m Central CA {d}',
        filename = f'{basepath}/ndvi_30m_central_CA_{d}_8days.png',
        california_boundary = california
    )
    print(f'Saved plot: ndvi_30m_central_CA_{d}_8days.png')

 
