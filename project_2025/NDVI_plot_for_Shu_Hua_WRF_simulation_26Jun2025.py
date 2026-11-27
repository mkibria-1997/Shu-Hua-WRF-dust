#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Thu Jun 26 13:30:49 2025

@author: mkibria


This code take two NDVI data and average them together and then plot for each of the four
NDVI categories. 
"""


import numpy as np
import matplotlib.pyplot as plt 
import xarray as xr
import geopandas as gpd
import pandas as pd
from shapely.geometry import mapping 
import time 


 
# Opening the NDVI
ndvi_dat1 = xr.open_dataset('/home/mkibria/research_folder/All_data/satellite/LandSat8/landsat8_NDVI_30m/central_valley/netcdf/NDVI_30m_Central_CA_2021_09_25_8days_online_method.nc')           
ndvi_dat2 = xr.open_dataset('/home/mkibria/research_folder/All_data/satellite/LandSat8/landsat8_NDVI_30m/central_valley/netcdf/NDVI_30m_Central_CA_2021_10_03_8days_online_method.nc')                   

# Read the shapefile data for Central valley
california = gpd.read_file('/home/mkibria/California_shapefile/california.shp')
# Ensure CRS match
california = california.to_crs("EPSG:4326")



                            ########### plotting date: 09-25-2021  ##############

# for day 9-25-2021 
ndvi1_ban1 = ndvi_dat1.Band1

fig, ax = plt.subplots(figsize=(15, 12), dpi=300)
plt.rcParams['font.size'] = '16'

m1 = plt.contourf(ndvi1_ban1.lon, ndvi1_ban1.lat, ndvi1_ban1)

# adding colorbar
cbar = plt.colorbar(m1, orientation = 'vertical', shrink=1, fraction = 0.07 , pad=0.02)
cbar.set_label('NDVI', fontsize=30)  # Optional: Add label to colorbar
cbar.ax.tick_params(labelsize=30)  # Customize tick size
 
plt.title('ndvi_30m_central_CA_2021_09_25', fontsize=25)
# plot california boundary
california.boundary.plot(ax=ax)
# Customize ticks and grid
plt.xticks(fontsize=30)
plt.yticks(fontsize=30)
plt.savefig('/home/mkibria/research_folder/codes/Shu_Hua_project/figures/ndvi_30m_central_CA_2021_09_25_8days.png')



                            ########### plotting date: 10-03-2021  ##############

# for other 10-03-2021
ndvi2_ban1 = ndvi_dat2.Band1
fig, ax = plt.subplots(figsize=(15, 12), dpi=300)
plt.rcParams['font.size'] = '16'
m2 = plt.contourf(ndvi_dat2.lon, ndvi_dat2.lat, ndvi2_ban1)

# adding colorbar
cbar = plt.colorbar(m2, orientation = 'vertical', shrink=1, fraction = 0.07 , pad=0.02)
cbar.set_label('NDVI', fontsize=30)  # Optional: Add label to colorbar
cbar.ax.tick_params(labelsize=30)  # Customize tick size
plt.title('ndvi_30m_central_CA_2021_10_03', fontsize=25)
# plot california boundary
california.boundary.plot(ax=ax)
# Customize ticks and grid
plt.xticks(fontsize=30)
plt.yticks(fontsize=30)
plt.savefig('/home/mkibria/research_folder/codes/Shu_Hua_project/figures/ndvi_30m_central_CA_2021_10_03_8days.png')




                  ############        Now making the mean of the two days        ###########
                                
# Add time dimension manually
ndvi1_band = ndvi_dat1.Band1.expand_dims(time=[np.datetime64("2021-09-25")])
ndvi2_band = ndvi_dat2.Band1.expand_dims(time=[np.datetime64("2021-10-03")])

# Combine along time
ndvi_stack = xr.concat([ndvi1_band, ndvi2_band], dim="time")

# Compute mean across time
ndvi_mean = ndvi_stack.mean(dim="time", skipna=True)



                    ###########       Plotting the mean of the two days        ##############
                    
# mean of the two days
ndvi_mean_2days = ndvi_mean 
fig, ax = plt.subplots(figsize=(15, 12), dpi=300)
plt.rcParams['font.size'] = '16'
n_mean = plt.contourf(ndvi_mean_2days.lon, ndvi_mean_2days.lat, ndvi_mean_2days)

# adding colorbar
cbar = plt.colorbar(n_mean, orientation = 'vertical', shrink=1, fraction = 0.07 , pad=0.02)
cbar.set_label('NDVI', fontsize=30)  # Optional: Add label to colorbar
cbar.ax.tick_params(labelsize=30)  # Customize tick size
plt.title('ndvi_30m_central_CA_2Days_avg', fontsize=25)
# plot california boundary
california.boundary.plot(ax=ax)
# Customize ticks and grid
plt.xticks(fontsize=30)
plt.yticks(fontsize=30)
plt.savefig('/home/mkibria/research_folder/codes/Shu_Hua_project/figures/ndvi_30m_central_CA_2Days_avgerage.png')



           ##################       Now calculating four classes of NDVI           ################## 

 
ndvi_mean_01 = xr.where(ndvi_mean_2days < 0.1, ndvi_mean_2days, np.nan)
 
ndvi_mean_01_02 = xr.where((0.1 <= ndvi_mean_2days) & (ndvi_mean_2days < 0.2), ndvi_mean_2days, np.nan)


# for 3 classes suggested by Yemi (30 June 2025)
ndvi_mean_lt02 = xr.where(0.2 > ndvi_mean_2days, ndvi_mean_2days, np.nan)

ndvi_mean_02_04 = xr.where((0.2 <= ndvi_mean_2days) & (ndvi_mean_2days < 0.4), ndvi_mean_2days, np.nan)
 
ndvi_mean_04 = xr.where(0.4 <= ndvi_mean_2days, ndvi_mean_2days, np.nan)




           ##################       Now plotting four classes of NDVI           ################## 
 
def plot_ndvi_class(dataarray, title, filename, california_boundary, levels):
    fig, ax = plt.subplots(figsize=(15, 12), dpi=300)
    plt.rcParams['font.size'] = 16
    
    # Plot NDVI contour
    contour = plt.contourf(dataarray.lon, dataarray.lat, dataarray, levels)
    
    # Add colorbar
    cbar = plt.colorbar(contour, ticks = levels, orientation='vertical', shrink=1, fraction=0.07, pad=0.02)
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
    plt.close()


# Calling the function for each category
plot_ndvi_class(
    ndvi_mean_01,
    title='NDVI Class:< 0.1',
    filename='/home/mkibria/research_folder/codes/Shu_Hua_project/figures/ndvi_30m_central_CA_2Days_avgerage_for_ndvi_LT_01.png',
 
    california_boundary=california
)

plot_ndvi_class(
    ndvi_mean_01_02,
    title='NDVI Class: 0.1 – 0.2',
    filename='/home/mkibria/research_folder/codes/Shu_Hua_project/figures/ndvi_30m_central_CA_2Days_avgerage_for_ndvi_01_02.png',
  
    california_boundary=california
)



plot_ndvi_class(
    ndvi_mean_02_04,
    title='NDVI Class: 0.2 – 0.4',
    filename='/home/mkibria/research_folder/codes/Shu_Hua_project/figures/ndvi_30m_central_CA_2Days_avgerage_for_ndvi_02_04.png',
    levels = np.arange(0.2, 0.425, 0.025),
    california_boundary=california
)



plot_ndvi_class(
    ndvi_mean_04,
    title='NDVI Class: ≥ 0.4',
    filename='/home/mkibria/research_folder/codes/Shu_Hua_project/figures/ndvi_30m_central_CA_2Days_avgerage_for_ndvi_GT_04.png',
    levels = np.arange(0.4, 0.85, 0.05),
    california_boundary=california
)

















