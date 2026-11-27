#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Tue Jun  2 16:51:52 2026

@author: mkibria
"""

 
"""

I did not use figure from this code. THis was exploratory code. 
Please see other codes (with the same name but for_8day_avg_data..)
I did use 16 days averaged landsat8 data. 

Takes two/three NDVI datasets, averages them, plots each date and the mean,
then plots three NDVI categories only.


"""

import numpy as np
import matplotlib.pyplot as plt
import xarray as xr
import geopandas as gpd


# ── GLOBAL DATE CONFIGURATION — change dates here only ──────────────────────
DATES = [
    #'2024-10-16',
    '2024-10-17',
    '2024-11-02',
     
]
# ── Data loading ────────────────────────────────────────────────────────────
#landband1 = xr.open_dataset('/home/mkibria/research_folder/codes/Shu_Hua_project/data/crop_data_30m_cdls_CA_2024.nc')

#ndvi_dat1 = xr.open_dataset('/home/mkibria/research_folder/codes/Shu_Hua_project/data/NDVI_30m_Central_CA_2024_10_01_16days_online_method.nc')
ndvi_dat2 = xr.open_dataset('/home/mkibria/research_folder/codes/Shu_Hua_project/data/NDVI_30m_Central_CA_2024_10_17_16days_online_method.nc')
ndvi_dat3 = xr.open_dataset('/home/mkibria/research_folder/codes/Shu_Hua_project/data/NDVI_30m_Central_CA_2024_11_02_16days_online_method.nc')

# total number of days
ndays = len(DATES)


california = gpd.read_file('/home/mkibria/California_shapefile/california.shp').to_crs("EPSG:4326")


 
# ── Time mean ───────────────────────────────────────────────────────────────
ndvi_stack = xr.concat([
    #ndvi_dat1.Band1.expand_dims(time=[np.datetime64("2024-10-01")]),
    ndvi_dat2.Band1.expand_dims(time=[np.datetime64("2024-10-17")]),
    ndvi_dat3.Band1.expand_dims(time=[np.datetime64("2024-11-02")]),
     
], dim="time")

ndvi_mean = ndvi_stack.mean(dim="time", skipna=True)

# Save ndvi_mean to NetCDF with compression for three dates
outfile = '/home/mkibria/research_folder/codes/Shu_Hua_project/data/ndvi_30m_central_CA_2Days_mean_2024_for_16day_avg_data.nc'

 
ndvi_mean.to_dataset(name='NDVI').assign_attrs({
    'description'  : 'Mean NDVI computed from 16-day Landsat 8 composites over Central California',
    'dates_used'   : '2024-10-17, 2024-11-02',
    'source'       : 'Landsat 8 OLI/TIRS C02 T1_L2, USGS/Google Earth Engine',
    'spatial_coverage': 'California Central Valley (34.79N-40.45N, 123.07W-117.62W)',
    'resolution'   : '30m regridded',
    'created_by'   : 'mkibria',
    'creation_date': '2026-06-02'
}).to_netcdf(
    outfile,
    encoding={
        'NDVI': {
            'zlib': True,
            'complevel': 5,  # compression level 5-9; higher = smaller file but slower
            'dtype': 'float32'  # saves ~50% space vs float64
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
        #abs_max = max(abs(vmin), abs(vmax))
#        levels = np.linspace(-abs_max, abs_max, 21)  # odd number keeps 0 in the middle
        levels = np.arange(vmin, vmax, 0.1)
    contour = ax.contourf(dataarray.lon, dataarray.lat, dataarray,
                          levels=levels, cmap='RdYlGn',  # RdYlGn coolwarm_r
                          extend='both')

    cbar = plt.colorbar(contour, orientation='vertical', shrink=1, fraction=0.07, pad=0.02)
    cbar.set_label('NDVI', fontsize=30)
    cbar.ax.tick_params(labelsize=30)

    # Add a clear line at 0 on the colorbar
    cbar.ax.axhline(y=0, color='black', linewidth=1.5)

    plt.title(title, fontsize=25)
    california_boundary.boundary.plot(ax=ax)
    plt.xticks(fontsize=30)
    plt.yticks(fontsize=30)
    plt.savefig(filename, bbox_inches='tight')
    plt.show()
    plt.close()


# ── Plot each date ───────────────────────────────────────────────────────────
basepath = '/home/mkibria/research_folder/codes/Shu_Hua_project/figures'

 
plot_ndvi(ndvi_mean,
    title=f'NDVI-30m Central CA {ndays}Dates avg (16D window)',   #'ndvi_30m_central_CA_3Days_avg',  
    filename=f'{basepath}/ndvi_30m_central_CA_{ndays}Days_avgerage_for_16days_data.png',
    california_boundary=california)

 
# ── Plot each individual date using global dates ─────────────────────────────
# map each date in DATES to its loaded dataset (keys must match DATES exactly)
ndvi_datasets = {
     
    '2024-10-17': ndvi_dat2,
    '2024-11-02': ndvi_dat3,
}

for date in DATES:
    d = date.replace('-', '_')
    plot_ndvi(
        ndvi_datasets[date].Band1,
        title    = f'NDVI-30m Central CA {date}',
        filename = f'{basepath}/ndvi_30m_central_CA_{d}_16days.png',
        california_boundary = california
    )
    print(f'Saved plot: ndvi_30m_central_CA_{d}_16days.png')

