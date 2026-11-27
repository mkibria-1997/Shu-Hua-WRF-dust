#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Mon Jun  1 15:49:06 2026

@author: mkibria
"""

"""
This code plots three categories of NDVI data for 2024
"""
 


import numpy as np
import matplotlib.pyplot as plt 
import xarray as xr
import geopandas as gpd
import pandas as pd
from shapely.geometry import mapping 
import time 

# Opening the CDL band1 data including all the lands. fallowed, non-fallowed and all the agricultural and 
# non-agricultural lands in CA-2008-2022. includes all the bands [0-255].
landband1 = xr.open_dataset('/home/mkibria/research_folder/codes/Shu_Hua_project/data/crop_data_30m_cdls_CA_2024.nc')       


# Opening the NDVI
ndvi_dat1 = xr.open_dataset('/home/mkibria/research_folder/codes/Shu_Hua_project/data/NDVI_30m_Central_CA_2024_10_20_8days_online_method.nc')
ndvi_dat2 = xr.open_dataset('/home/mkibria/research_folder/codes/Shu_Hua_project/data/NDVI_30m_Central_CA_2024_10_28_8days_online_method.nc')
ndvi_dat3 = xr.open_dataset('/home/mkibria/research_folder/codes/Shu_Hua_project/data/NDVI_30m_Central_CA_2024_11_05_8days_online_method.nc')

# Read the shapefile data for Central valley
california = gpd.read_file('/home/mkibria/California_shapefile/california.shp')
# Ensure CRS match
california = california.to_crs("EPSG:4326")

 


                  ############        Now making the mean of the two days        ###########
                                
# Add time dimension manually
ndvi1_band = ndvi_dat1.Band1.expand_dims(time=[np.datetime64("2024-10-20")])
ndvi2_band = ndvi_dat2.Band1.expand_dims(time=[np.datetime64("2024-10-28")])
ndvi3_band = ndvi_dat3.Band1.expand_dims(time=[np.datetime64("2024-11-05")])
# Combine along time
ndvi_stack = xr.concat([ndvi1_band, ndvi2_band], dim="time")

# Compute mean across time
ndvi_mean = ndvi_stack.mean(dim="time", skipna=True)






                  ############        masking fallowed land        ###########
 
    
 
# Now crop the fallowed land data using the shape file for the CV
# selecting year 2024
landband1 = landband1.Band1.sel(year = 2024)

# Now interpolating the fallowed land and the ndvi_gt and ndvi_lt's lat, lon to match each other
new_lat = ndvi_mean.lat
new_lon = ndvi_mean.lon
# First, interpolate the original NDVI dataset to match CDL lat/lon
xxx_cdl_interpolated = landband1.interp(lat=new_lat, lon=new_lon, method="nearest")

# for only the fallowed lands i.e. band = 61
fallow_interpolated = xr.where(xxx_cdl_interpolated == 61, 61, np.nan)

# now masking ndvi data from the fallowed land 
fallow_ndvi = xr.where(fallow_interpolated > 0, ndvi_mean, np.nan)
    

fallow_ndvi_fraction = xr.open_dataset('/home/mkibria/research_folder/All_data/satellite/LandSat8/landsat8_NDVI_30m/central_valley/netcdf/ndvi_0.01_deg_central_CA_2Days_avg_in_fallowed_locations.nc')            

    

                    ###########       Plotting the mean of the two days        ##############
                    
# mean of the two days
xxx_ndvi = fallow_ndvi_fraction.fallow_ndvi_fraction #fallow_ndvi_fraction   fallow_ndvi
fig, ax = plt.subplots(figsize=(15, 12), dpi=300)
plt.rcParams['font.size'] = '16'
n_mean = plt.contourf(xxx_ndvi.lon, xxx_ndvi.lat, xxx_ndvi)

# adding colorbar
cbar = plt.colorbar(n_mean, orientation = 'vertical', shrink=1, fraction = 0.07 , pad=0.02)
cbar.set_label('NDVI', fontsize=30)  # Optional: Add label to colorbar
cbar.ax.tick_params(labelsize=30)  # Customize tick size
plt.title('Fallow_ndvi_0.01_deg_central_CA_2Days_avg', fontsize=25)
# plot california boundary
california.boundary.plot(ax=ax)
# Customize ticks and grid
plt.xticks(fontsize=30)
plt.yticks(fontsize=30)
plt.savefig('/home/mkibria/research_folder/figures/ndvi_0.01_deg_central_CA_2Days_avgerage_in_fallowed_locations.png')



           ##################       Now calculating three classes of NDVI           ################## 

fld_ndvi_da = fallow_ndvi_fraction.fallow_ndvi_fraction
# for 3 classes suggested by Yemi (30 June 2025)
ndvi_mean_lt02 = xr.where(0.2 > fld_ndvi_da, fld_ndvi_da, np.nan)

ndvi_mean_02_04 = xr.where((0.2 <= fld_ndvi_da) & (fld_ndvi_da < 0.4), fld_ndvi_da, np.nan)
 
ndvi_mean_04 = xr.where(0.4 <= fld_ndvi_da, fld_ndvi_da, np.nan)




             ################### now saving them in netcdf files    ##################
               
'''
               
def save_netcdf(data, file_name):
    # Convert lat/lon to float32
    data = data.assign_coords({
        "lat": data.lat.astype(np.float32),
        "lon": data.lon.astype(np.float32)
    })
    # Define compression settings for the main data variable
    encoding = {
        data.name: {
            "zlib": True,
            "complevel": 5  # Compression level: 1 (fast) to 9 (slow, max compression)
        }
    }
    
    # Save with compression
    data.to_netcdf(
        f"/home/mkibria/research_folder/All_data/satellite/LandSat8/landsat8_NDVI_30m/central_valley/netcdf/{file_name}",
        encoding=encoding
    )
'''
# call the function to save in netcdf file
#save_netcdf(fld_ndvi_da, 'ndvi_0.01_deg_central_CA_2Days_avg_in_fallowed_locations.nc')
#save_netcdf(ndvi_mean_lt02, 'ndvi_0.01_deg_central_CA_2Days_avg_ndvi_LT_02_in_fallowed_locations.nc')
#save_netcdf(ndvi_mean_02_04, 'ndvi_0.01_deg_central_CA_2Days_avg_ndvi_02_04_in_fallowed_locations.nc')
#save_netcdf(ndvi_mean_04, 'ndvi_0.01_deg_central_CA_2Days_avg_ndvi_GT_04_in_fallowed_locations.nc')



  


           ##################       Now plotting three classes of NDVI           ################## 
 
    
def plot_ndvi_class(dataarray, title, filename, california_boundary, levels):
    fig, ax = plt.subplots(figsize=(15, 12), dpi=300)
    plt.rcParams['font.size'] = 16
    
    # Plot NDVI contour
    contour = plt.contourf(dataarray.lon, dataarray.lat, dataarray, levels)
    
    # Add colorbar
    cbar = plt.colorbar(contour, ticks=levels, orientation='vertical', shrink=1, fraction=0.07, pad=0.02)
    cbar.set_label('NDVI', fontsize=30)
    cbar.ax.tick_params(labelsize=30)
    
    # Add title
    plt.title(title, fontsize=25)
    
    # Plot California boundary
    california_boundary.boundary.plot(ax=ax)
    
    # Ticks
    plt.xticks(fontsize=30)
    plt.yticks(fontsize=30)
    
    # Save figure
    plt.savefig(filename, bbox_inches='tight')
    plt.show()


                    ###################### 30 June 2025 for the 2 days avg data


plot_ndvi_class(
    ndvi_mean_lt02,
    title='(Fallow) NDVI Class:< 0.2 ',
    filename='/home/mkibria/research_folder/figures/ndvi_0.01_deg_central_CA_2Days_avgerage_for_ndvi_LT_02_in_fallowed_locations.png',
    levels = np.arange(0, 0.2+0.04, 0.04),
    california_boundary=california
)

plot_ndvi_class(
    ndvi_mean_02_04,
    title='(Fallow) NDVI Class: 0.2 – 0.4',
    filename='/home/mkibria/research_folder/figures/ndvi_0.01_deg_central_CA_2Days_avgerage_for_ndvi_02_04_in_fallowed_locations.png',
    levels = np.arange(0.2, 0.425, 0.025),
    california_boundary=california
)

plot_ndvi_class(
    ndvi_mean_04,
    title='(Fallow) NDVI Class: ≥ 0.4',
    filename='/home/mkibria/research_folder/figures/ndvi_0.01_deg_central_CA_2Days_avgerage_for_ndvi_GT_04_in_fallowed_locations.png',
    levels = np.arange(0.4, 0.85, 0.05),
    california_boundary=california
)

 
 