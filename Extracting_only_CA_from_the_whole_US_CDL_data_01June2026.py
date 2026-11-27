#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Mon Jun  1 13:22:02 2026

@author: mkibria

I did this because of Shu-hua's project on the dust event for Nov 11, 2024. That's why I needed this
Fallowed land dataset. 
"""

import numpy as np
import xarray as xr
import matplotlib.pyplot as plt
from shapely.geometry import mapping
import geopandas as gpd
import rasterio
import rioxarray as rxr
from rasterio.crs import CRS


# Read the shapefile data for U.S. borders
western_us_shapefile = gpd.read_file('/home/mkibria/research_folder/western_us_shapefil/western_us_shapefile.shp')
western_us_shapefile.boundary.plot(ax=plt.gca(), color = 'black', linewidth = 1 )

# Read the shapefile data for Central valley
#ca_central_v = gpd.read_file('/Users/mdminhazulkibria/Academics/Research-units/CA_central_valley/CA_Central_valley.shp') /home/mkibria/shared_data/Cropland_Data_Layer/netcdf/2008_30m_cdls.nc

# Selecting the states from the Western US shapefile. 
california = western_us_shapefile[(western_us_shapefile['NAME_1'] == 'California')]

#arizona = western_us_shapefile[(western_us_shapefile['NAME_1'] == 'Arizona')]

def modify(year):
	# Read the NetCDF file
	filename = f'/home/mkibria/shared_data/Cropland_Data_Layer/netcdf/{year}_30m_cdls.nc'
	dataset = xr.open_dataset(filename, decode_coords="all")
	#dataset = dataset.sel(lat = slice(22, 50),  lon = slice(-125, -70))
	## Set the CRS information for dod data 
	dataset.rio.set_spatial_dims(x_dim="lon", y_dim="lat", inplace=True)
	data_arrayl = dataset.rio.write_crs('epsg:4326', inplace=True)

	# Crop the land data to the California's shapefile boundary
	ca_dat = data_arrayl.rio.clip(california.geometry.apply(mapping), california.crs) 


 
	# Save the Dataset to a NetCDF file
	new_filename = '/home/mkibria/research_folder/codes/Shu_Hua_project/data/crop_data_30m_cdls_CA_2024.nc'
	ca_dat.to_netcdf(new_filename)

	 
# Clipping the CDL data for CA for 2024
modify(2024)



#for year in range(2008, 2009):
	#modify(year)
 
