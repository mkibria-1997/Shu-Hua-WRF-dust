#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Tue Jul  1 11:04:13 2025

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
ndvi_all_class = ndvi_lf.fallow_ndvi.isel(ndvi_class=[0, 1, 2, 3]).mean(dim="ndvi_class", skipna=True)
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
# Selecting year 2021
landband1 = landband1.Band1.sel(year = 2021)

# Now interpolating the fallowed land and the ndvi_gt and ndvi_lt's lat, lon to match each other
new_lat = ndvi_mean.lat
new_lon = ndvi_mean.lon
# First, interpolate the original NDVI dataset to match CDL lat/lon
xxx_cdl_interpolated = landband1.interp(lat=new_lat, lon=new_lon, method="nearest")

# For only the fallowed lands i.e. band = 61
fallow_interpolated = xr.where(xxx_cdl_interpolated == 61, 61, np.nan)

# Now masking ndvi data from the fallowed land 
fallow_ndvi = xr.where(fallow_interpolated > 0, ndvi_mean, np.nan)
    


#fallow_mask = xxx_cdl_interpolated == 61 #another way to do masking
#fallow_ndvi2 = ndvi_mean.where(fallow_mask)

# a function to convert the 30 meter resolution to 0.01 degree resolution to match with Yemi data
def modify(xxx_dat, yyy_dat):
    
    new_lat = xxx_dat.lat
    new_lon = xxx_dat.lon
    flat = yyy_dat.lat
    flon = yyy_dat.lon
    nlat = len(new_lat)
    nlon = len(new_lon)
    yyy_value = yyy_dat.values

    ndvi_fraction = np.full((nlat, nlon), np.nan)
    ndvi_mean = np.full((nlat, nlon), np.nan)
    
    for ilat in range(nlat -1):
        for ilon in range (nlon -1):
            indlat = np.where((flat >= new_lat[ilat]) & (flat <= new_lat[ilat+1]))[0]
            indlon = np.where((flon >= new_lon[ilon]) & (flon <= new_lon[ilon+1]))[0]
            
            if indlat.size == 0 or indlon.size == 0:
                continue  # Skip empty selections

            subgrid = yyy_value[np.ix_(indlat, indlon)]
            if not np.all(np.isnan(subgrid)):
                # store the fallowed fraction per 0.01 deg grid cell
                ndvi_fraction[ilat, ilon] = np.nanmean((~np.isnan(subgrid)).astype(float))
                #ndvi_fraction[ilat, ilon] = np.nansum(subgrid)/subgrid.size
                
                # mean value of the ndvi per 0.01 deg grdi cell. 
                ndvi_mean[ilat, ilon] = np.nanmean(subgrid)

    return ndvi_fraction, ndvi_mean

# call the function
fallow_ndvi_fraction, fallow_ndvi_mean = modify(ndvi_all_class, fallow_ndvi)


# Create DataArrays for each output
fraction_da = xr.DataArray(
    fallow_ndvi_fraction,
    dims=["lat", "lon"],
    coords={"lat": ndvi_all_class.lat.values[:], "lon": ndvi_all_class.lon.values[:]},
    name="fallow_ndvi_fraction"  #fallowed fraction per 0.01 deg grid cell
)

mean_da = xr.DataArray(
    fallow_ndvi_mean,
    dims=["lat", "lon"],
    coords={"lat": ndvi_all_class.lat.values[:], "lon": ndvi_all_class.lon.values[:]},
    name="fallow_ndvi_mean"   #mean NDVI value per 0.01 deg grid cell
)

# Combine into a Dataset
fld_ndvi_ds = xr.Dataset({
    "fallow_ndvi_fraction": fraction_da,  ##fallowed fraction per 0.01 deg grid cell
    "fallow_ndvi_mean": mean_da  ##mean NDVI value per 0.01 deg grid cell
})



             ################### now saving them in netcdf files    ##################
               

               
def save_netcdf(ds, file_name):
    # Ensure lat/lon are float32
    ds = ds.assign_coords({
        "lat": ds.lat.astype(np.float32),
        "lon": ds.lon.astype(np.float32)
    })

    # Compression settings for each variable
    encoding = {
        var: {"zlib": True, "complevel": 5}
        for var in ds.data_vars
    }

    # Save
    ds.to_netcdf(
        f"/home/mkibria/research_folder/codes/Shu_Hua_project/data/October2021ndvi/{file_name}",
        encoding=encoding
    )


# call the function to save in netcdf file
#save_netcdf(fld_ndvi_da, 'ndvi_0.01_deg_central_CA_2Days_avg_in_fallowed_locations.nc')

save_netcdf(fld_ndvi_ds,'ndvi_0.01_deg_central_CA_2Days_avg_in_fallowed_locations_V2.nc')

data = xr.open_dataset('/home/mkibria/research_folder/codes/Shu_Hua_project/data/October2021ndvi/ndvi_0.01_deg_central_CA_2Days_avg_in_fallowed_locations_V2.nc')

# Drop the variable
data2 = data.drop_vars('fallow_ndvi_fraction')

#  Save to NetCDF
data2.to_netcdf('/home/mkibria/research_folder/codes/Shu_Hua_project/data/October2021ndvi/ndvi_0.01_deg_central_CA_2Days_avg_in_fallowed_locations_V3.nc')

fld_ndvi_da2 = data2.fallow_ndvi_mean 
# for 3 classes suggested by Yemi (30 June 2025)
ndvi_mean2_lt02 = xr.where(0.2 > fld_ndvi_da2, fld_ndvi_da2, np.nan)

ndvi_mean2_02_04 = xr.where((0.2 <= fld_ndvi_da2) & (fld_ndvi_da2 < 0.4), fld_ndvi_da2, np.nan)
 
ndvi_mean2_04 = xr.where(0.4 <= fld_ndvi_da2, fld_ndvi_da2, np.nan)



             ################### now saving them in netcdf files    ##################
 
#ndvi_mean2_lt02.to_netcdf('/home/mkibria/research_folder/codes/Shu_Hua_project/data/October2021ndvi/ndvi_0.01_deg_central_CA_2Days_avg_ndvi_LT_02_in_fallowed_locations_V3.nc')
#ndvi_mean2_02_04.to_netcdf('/home/mkibria/research_folder/codes/Shu_Hua_project/data/October2021ndvi/ndvi_0.01_deg_central_CA_2Days_avg_ndvi_02_04_in_fallowed_locations_V3.nc')
#ndvi_mean2_04.to_netcdf('/home/mkibria/research_folder/codes/Shu_Hua_project/data/October2021ndvi/ndvi_0.01_deg_central_CA_2Days_avg_ndvi_GT_04_in_fallowed_locations_V3.nc')


ndvi_mean1 = xr.open_dataset('/home/mkibria/research_folder/codes/Shu_Hua_project/data/October2021ndvi/ndvi_0.01_deg_central_CA_2Days_avg_ndvi_LT_02_in_fallowed_locations_V3.nc')
ndvi_mean2 = xr.open_dataset('/home/mkibria/research_folder/codes/Shu_Hua_project/data/October2021ndvi/ndvi_0.01_deg_central_CA_2Days_avg_ndvi_02_04_in_fallowed_locations_V3.nc')
ndvi_mean3 = xr.open_dataset('/home/mkibria/research_folder/codes/Shu_Hua_project/data/October2021ndvi/ndvi_0.01_deg_central_CA_2Days_avg_ndvi_GT_04_in_fallowed_locations_V3.nc')


fld_ndvi1 = xr.open_dataset('/home/mkibria/research_folder/codes/Shu_Hua_project/data/October2021ndvi/ndvi_0.01_deg_central_CA_2Days_avg_ndvi_LT_02_in_fallowed_locations.nc')
fld_ndvi2 = xr.open_dataset('/home/mkibria/research_folder/codes/Shu_Hua_project/data/October2021ndvi/ndvi_0.01_deg_central_CA_2Days_avg_ndvi_02_04_in_fallowed_locations.nc')
fld_ndvi3 = xr.open_dataset('/home/mkibria/research_folder/codes/Shu_Hua_project/data/October2021ndvi/ndvi_0.01_deg_central_CA_2Days_avg_ndvi_GT_04_in_fallowed_locations.nc')







             ################### now saving them in netcdf files    ##################
 

# Define NDVI class labels (optional)
ndvi_classes = ["lt_0.2", "0.2_0.4", "gt_0.4"]

# Stack fallowed fractions
fallowed_ndvi = xr.concat(
    [
        fld_ndvi1.fallow_ndvi_fraction,
        fld_ndvi2.fallow_ndvi_fraction,
        fld_ndvi3.fallow_ndvi_fraction
    ],
    dim="ndvi_class"
)

# Stack mean NDVI values
mean_ndvi = xr.concat(
    [
        ndvi_mean1.fallow_ndvi_mean,
        ndvi_mean2.fallow_ndvi_mean,
        ndvi_mean3.fallow_ndvi_mean
    ],
    dim="ndvi_class"
)

# Assign class labels
fallowed_ndvi = fallowed_ndvi.assign_coords(ndvi_class=("ndvi_class", ndvi_classes))
mean_ndvi = mean_ndvi.assign_coords(ndvi_class=("ndvi_class", ndvi_classes))

# Combine into one dataset
fld_ndvi_ds = xr.Dataset({
    "fallowed_fraction": fallowed_ndvi,
    "mean_ndvi": mean_ndvi
})



fld_ndvi_ds.to_netcdf('/home/mkibria/research_folder/codes/Shu_Hua_project/data/October2021ndvi/ndvi_0.01_deg_central_CA_2Days_avg_ndvi_in_fallowed_locations_final_version.nc')

dataf = xr.open_dataset('/home/mkibria/research_folder/codes/Shu_Hua_project/data/October2021ndvi/ndvi_0.01_deg_central_CA_2Days_avg_ndvi_in_fallowed_locations_final_version.nc')


 




plt.contourf(ndvi_mean1.lon, ndvi_mean1.lat, ndvi_mean3.fallow_ndvi_mean)
plt.colorbar()


# mean of the two days
xxx_ndvi = dataf.mean_ndvi[2,:,:]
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



 


