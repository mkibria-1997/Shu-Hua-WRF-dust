#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Mon Jun 30 17:09:52 2025

@author: mkibria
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
landband1 = xr.open_dataset('/home/mkibria/research_folder/All_data/crop_data/crop_data_2008_2022_CA/crop_cdls_Band1_2008-2022_CA.nc')

# Yemi's masked ndvi in fallowed lands
ndvi_lf = xr.open_dataset('/home/mkibria/shared_data/Cropland_Data_Layer/lf_001deg/2021_0.01deg_LF_NDVI.nc')

# Sum NDVI values for classes 0 to 3 (i.e., NDVI all classes)
ndvi_all_class = ndvi_lf.landfallow_fraction.isel(ndvi_class=[0, 1, 2, 3]).mean(dim="ndvi_class", skipna=True)
#ndvi_all_class = xr.where(ndvi_all_class == 0, np.nan, ndvi_all_class)
plt.contourf(ndvi_lf.lon, ndvi_lf.lat, ndvi_all_class[:,:])
plt.colorbar()
 

# Opening the NDVI
ndvi_dat1 = xr.open_dataset('/home/mkibria/research_folder/All_data/satellite/LandSat8/landsat8_NDVI_30m/central_valley/netcdf/NDVI_30m_Central_CA_2021_09_25_8days_online_method.nc')
ndvi_dat2 = xr.open_dataset('/home/mkibria/research_folder/All_data/satellite/LandSat8/landsat8_NDVI_30m/central_valley/netcdf/NDVI_30m_Central_CA_2021_10_03_8days_online_method.nc')

# Read the shapefile data for Central valley
california = gpd.read_file('/home/mkibria/California_shapefile/california.shp')
# Ensure CRS match
california = california.to_crs("EPSG:4326")

 


                  ############        now making the mean of the two days        ###########
                                
# Add time dimension manually
ndvi1_band = ndvi_dat1.Band1.expand_dims(time=[np.datetime64("2021-09-25")])
ndvi2_band = ndvi_dat2.Band1.expand_dims(time=[np.datetime64("2021-10-03")])

# Combine along time
ndvi_stack = xr.concat([ndvi1_band, ndvi2_band], dim="time")

# Compute mean across time
ndvi_mean = ndvi_stack.mean(dim="time", skipna=True)





                  ############        masking fallowed land        ###########
 
    
 
# Now crop the fallowed land data using the shape file for the CV
# selecting year 2021
landband1 = landband1.Band1.sel(year = 2021)

# Now interpolating the fallowed land and the ndvi_gt and ndvi_lt's lat, lon to match each other
new_lat = ndvi_mean.lat
new_lon = ndvi_mean.lon
# First, interpolate the original NDVI dataset to match CDL lat/lon
xxx_cdl_interpolated = landband1.interp(lat=new_lat, lon=new_lon, method="nearest")

# for only the fallowed lands i.e. band = 61
fallow_interpolated = xr.where(xxx_cdl_interpolated == 61, 61, np.nan)

# now masking ndvi data from the fallowed land 
fallow_ndvi = xr.where(fallow_interpolated > 0, ndvi_mean, np.nan)
    


#fallow_mask = xxx_cdl_interpolated == 61 # another way to do masking
#fallow_ndvi2 = ndvi_mean.where(fallow_mask)
'''
# a function to convert the 30 meter resolution to 0.01 degree resolution to match with Yemi data
def modify(xxx_dat, yyy_dat):
    
    new_lat = xxx_dat.lat
    new_lon = xxx_dat.lon
    flat = yyy_dat.lat
    flon = yyy_dat.lon
    nlat = len(new_lat)
    nlon = len(new_lon)
    yyy_value = yyy_dat.values
    new_fallow_fraction = np.full((nlat, nlon), np.nan)
    
    for ilat in range(nlat -1):
        for ilon in range (nlon -1):
            indlat = np.where((flat >= new_lat[ilat]) & (flat <= new_lat[ilat+1]))[0]
            indlon = np.where((flon >= new_lon[ilon]) & (flon <= new_lon[ilon+1]))[0]
            
            if indlat.size == 0 or indlon.size == 0:
                continue  # Skip empty selections

            subgrid = yyy_value[np.ix_(indlat, indlon)]
            if not np.all(np.isnan(subgrid)):
                new_fallow_fraction[ilat, ilon] = np.nanmean((~np.isnan(subgrid)).astype(float))

    return new_fallow_fraction

# call the function
#fallow_ndvi_fraction = modify(ndvi_all_class, fallow_ndvi)
# make a datarray and save into netcdf file
'''

fallow_ndvi_fraction = xr.open_dataset('/home/mkibria/research_folder/Shu_Hua_project/data/October2021ndvi/ndvi_0.01_deg_central_CA_2Days_avg_in_fallowed_locations.nc')            

    

                    ###########       plotting the mean of the two days        ##############
                    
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
plt.savefig('/home/mkibria/research_folder/Shu_Hua_project/figures/ndvi_0.01_deg_central_CA_2Days_avgerage_in_fallowed_locations.png')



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
        f"/home/mkibria/research_folder/Shu_Hua_project/data/October2021ndvi/{file_name}",
        encoding=encoding
    )
'''
# call the function to save in netcdf file
#save_netcdf(fld_ndvi_da, 'ndvi_0.01_deg_central_CA_2Days_avg_in_fallowed_locations.nc')
#save_netcdf(ndvi_mean_lt02, 'ndvi_0.01_deg_central_CA_2Days_avg_ndvi_LT_02_in_fallowed_locations.nc')
#save_netcdf(ndvi_mean_02_04, 'ndvi_0.01_deg_central_CA_2Days_avg_ndvi_02_04_in_fallowed_locations.nc')
#save_netcdf(ndvi_mean_04, 'ndvi_0.01_deg_central_CA_2Days_avg_ndvi_GT_04_in_fallowed_locations.nc')



           ##################       Now calculating three classes of NDVI for Yemi data          ################## 



# for 3 classes suggested by Yemi (30 June 2025)
ndvi_y_lt02 = xr.where(0.2 > ndvi_all_class, ndvi_all_class, np.nan)

ndvi_y_02_04 = xr.where((0.2 <= ndvi_all_class) & (ndvi_all_class < 0.4), ndvi_all_class, np.nan)
 
ndvi_y_04 = xr.where(0.4 <= ndvi_all_class, ndvi_all_class, np.nan)




                    ###########       plotting the mean of Yemi's NDVI       ##############
                    
# mean of the two days
xxx_ndvi = ndvi_all_class
fig, ax = plt.subplots(figsize=(15, 12), dpi=300)
plt.rcParams['font.size'] = '16'
n_mean = plt.contourf(xxx_ndvi.lon, xxx_ndvi.lat, xxx_ndvi) #, np.arange(-1, 1.25, 0.25)  ticks=np.arange(-1, 1.25, 0.25), 

# adding colorbar
cbar = plt.colorbar(n_mean,orientation = 'vertical', shrink=1, fraction = 0.07 , pad=0.02)
cbar.set_label('NDVI', fontsize=30)  # Optional: Add label to colorbar
cbar.ax.tick_params(labelsize=30)  # Customize tick size
plt.title('Fallow_ndvi_avg_2021(Yemi data)', fontsize=25)
# plot california boundary
california.boundary.plot(ax=ax)
# Customize ticks and grid
plt.xticks(fontsize=30)
plt.yticks(fontsize=30)
plt.savefig('/home/mkibria/research_folder/Shu_Hua_project/figures/Yemi_Fallow_ndvi_average_2021.png')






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
    filename='/home/mkibria/research_folder/Shu_Hua_project/figures/ndvi_0.01_deg_central_CA_2Days_avgerage_for_ndvi_LT_02_in_fallowed_locations.png',
    levels = np.arange(0, 0.2+0.04, 0.04),
    california_boundary=california
)

plot_ndvi_class(
    ndvi_mean_02_04,
    title='(Fallow) NDVI Class: 0.2 – 0.4',
    filename='/home/mkibria/research_folder/Shu_Hua_project/figures/ndvi_0.01_deg_central_CA_2Days_avgerage_for_ndvi_02_04_in_fallowed_locations.png',
    levels = np.arange(0.2, 0.425, 0.025),
    california_boundary=california
)

plot_ndvi_class(
    ndvi_mean_04,
    title='(Fallow) NDVI Class: ≥ 0.4',
    filename='/home/mkibria/research_folder/Shu_Hua_project/figures/ndvi_0.01_deg_central_CA_2Days_avgerage_for_ndvi_GT_04_in_fallowed_locations.png',
    levels = np.arange(0.4, 0.85, 0.05),
    california_boundary=california
)





                    ###################### 30 June 2025 for Yemi's fallow masked ndvi data





plot_ndvi_class(
    ndvi_y_lt02,
    title='(Fallow) NDVI Class:< 0.2 (Yemi data) ',
    filename='/home/mkibria/research_folder/figures/Yemi_Fallow_ndvi_average_2021_for_ndvi_LT_02_in_fallowed_locations.png',
    levels = np.arange(0, 0.2+0.04, 0.04),
    california_boundary=california
)

plot_ndvi_class(
    ndvi_y_02_04,
    title='(Fallow) NDVI Class: 0.2 – 0.4 (Yemi data) ',
    filename='/home/mkibria/research_folder/figures/Yemi_Fallow_ndvi_average_2021_for_ndvi_02_04_in_fallowed_locations.png',
    levels = np.arange(0.2, 0.425, 0.025),
    california_boundary=california
)

plot_ndvi_class(
    ndvi_y_04,
    title='(Fallow) NDVI Class: ≥ 0.4 (Yemi data) ',
    filename='/home/mkibria/research_folder/figures/Yemi_Fallow_ndvi_average_2021_for_ndvi_GT_04_in_fallowed_locations.png',
    levels = np.arange(0.4, 0.85, 0.05),
    california_boundary=california
)



            ############### Difference between my data and Yemi's ndvi data #########
#ndvi_02_04 = np.nan_to_num(ndvi_mean_02_04.values, nan=0)
#ndviy_02_04 = np.nan_to_num(ndvi_y_02_04.values, nan=0)


#ndvi_diff_mean = np.nan_to_num(fld_ndvi_da.values, nan=0) - np.nan_to_num(ndvi_all_class.values, nan=0)
#ndvi_diff_mean = xr.where(ndvi_diff_mean == 0, np.nan, ndvi_diff_mean)
ndvi_diff_mean = fld_ndvi_da.values - ndvi_all_class.values


#ndvi_diff_lt02 = np.nan_to_num(ndvi_mean_lt02.values, nan=0)  - np.nan_to_num(ndvi_y_lt02.values, nan=0)
#ndvi_diff_lt02 = xr.where(ndvi_diff_lt02 == 0, np.nan, ndvi_diff_lt02)
ndvi_diff_lt02 = (ndvi_mean_lt02.values - ndvi_y_lt02.values) 
 

#ndvi_diff_02_04 = np.nan_to_num(ndvi_mean_02_04.values, nan=0) - np.nan_to_num(ndvi_y_02_04.values, nan=0)
ndvi_diff_02_04 = ndvi_mean_02_04.values - ndvi_y_02_04.values

#ndvi_diff_gt04 = np.nan_to_num(ndvi_mean_04.values, nan=0) - np.nan_to_num(ndvi_y_04.values, nan=0)
ndvi_diff_gt04 =  ndvi_mean_04.values - ndvi_y_04.values



             ###################     calling the function to plot the difference    ###################


def plot_ndvi_class2(dataarray, plot_data, title, filename, california_boundary, levels):
    fig, ax = plt.subplots(figsize=(15, 12), dpi=300)
    plt.rcParams['font.size'] = 16
    
    # Plot NDVI contour
    contour = plt.contourf(dataarray.lon, dataarray.lat, plot_data, levels, cmap='seismic')
    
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
 
plot_ndvi_class2(
    ndvi_all_class,
    ndvi_diff_mean,
    title='(Fallow) Mean NDVI-Difference',
    filename='/home/mkibria/research_folder/figures/difference_Fallow_ndvi_average_2021_in_fallowed_locations.png',
    levels = np.arange(-0.5, 0.7, 0.2),
    california_boundary=california
)

plot_ndvi_class2(
    ndvi_all_class,
    ndvi_diff_lt02,
    title='(Fallow) NDVI Class:< 0.2 (difference) ',
    filename='/home/mkibria/research_folder/figures/difference_Fallow_ndvi_average_2021_for_ndvi_LT_02_in_fallowed_locations.png',
    levels = np.arange(-0.07, 0.07, 0.02),
    california_boundary=california
)

plot_ndvi_class2(
    ndvi_all_class,
    ndvi_diff_02_04,
    title='(Fallow) NDVI Class: 0.2 – 0.4 (difference) ',
    filename='/home/mkibria/research_folder/figures/difference_Fallow_ndvi_average_2021_for_ndvi_02_04_in_fallowed_locations.png',
    levels = np.arange(-0.07, 0.07, 0.02),
    california_boundary=california
)

plot_ndvi_class2(
    ndvi_all_class,
    ndvi_diff_gt04,
    title='(Fallow) NDVI Class: ≥ 0.4 (difference) ',
    filename='/home/mkibria/research_folder/figures/difference_Fallow_ndvi_average_2021_for_ndvi_GT_04_in_fallowed_locations.png',
    levels = np.arange(-0.5, 0.7, 0.2),
    california_boundary=california
)



                 # now making the netcdf file for the different class of my fallow masked ndvi data
                 


fig, ax = plt.subplots(figsize=(15, 12), dpi=300)
plt.rcParams['font.size'] = 16

# Plot NDVI contour
contour = plt.contourf(ndvi_lf.lon, ndvi_lf.lat, ndvi_diff_gt04, cmap='seismic')

# Add colorbar
cbar = plt.colorbar(contour,  orientation='vertical', shrink=1, fraction=0.07, pad=0.02)
cbar.set_label('NDVI', fontsize=30)
cbar.ax.tick_params(labelsize=30)
