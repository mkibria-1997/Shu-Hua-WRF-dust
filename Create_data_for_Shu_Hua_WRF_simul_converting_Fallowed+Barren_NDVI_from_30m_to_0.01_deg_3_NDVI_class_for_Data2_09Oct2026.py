#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Fri Oct  9 12:46:40 2026

@author: mkibria


Convert one 30 m fallow+Barren-collocated NDVI file to 0.01 deg resolution.
Per 0.01 deg cell:
    fallowed_fraction = (total number of fallow pixels) / (total number of all pixels)
    mean_ndvi         = mean NDVI of the fallow-collocated pixels in the cell
Then split both into 3 NDVI categories (driven by the cell mean NDVI) and save.


"""
import numpy as np
import xarray as xr
import geopandas as gpd

# ── PER-RUN SETTINGS (change these two per node) ──────────────────────────────
NDVI_FILE = '/home/mkibria/research_folder/codes/Shu_Hua_project/data/ndvi_30m_central_CA_3Days_mean_2024.nc'                
OUT_LABEL = '8DW_3D'     # e.g. '16DW_2D', '8DW_4D', '8DW_3D'
 
 
# ── Fixed paths / constants ───────────────────────────────────────────────────
basedir        = '/home/mkibria/research_folder/codes/Shu_Hua_project/data'
CDL_FILE       = f'{basedir}/crop_data_30m_cdls_CA_2024.nc'
FALLOW_CLASS   = [61, 65, 131]
TARGET_RES     = 0.01                      # degrees
PIXEL_AREA_KM2 = 900e-6                     # 30 m x 30 m = 900 m^2 = 0.0009 km^2
NDVI_CLASSES   = ["lt_0.2", "0.2_0.4", "gt_0.4"]

california = gpd.read_file('/home/mkibria/California_shapefile/california.shp').to_crs("EPSG:4326")


'''
# ── Area function (true area of each cell, km^2; accounts for curvature) ──────
def compute_area(lat, lon, R=6371.0):
    dlat = np.deg2rad(np.abs(np.mean(np.diff(lat))))
    dlon = np.deg2rad(np.abs(np.mean(np.diff(lon))))
    lat_rad = np.deg2rad(lat)
    return (R**2) * dlat * dlon * np.cos(lat_rad[:, np.newaxis]) * np.ones((len(lat), len(lon)))

'''

# ── Coarsening loop: 30 m fallow NDVI -> 0.01 deg fraction + mean ─────────────
def coarsen_to_grid(fallow_ndvi, tgt_lat_centers, tgt_lon_centers, res):
    """
    fallow_ndvi     : 2D DataArray, NDVI where fallow else NaN (fine 30 m grid)
    tgt_lat_centers : 1D array of target cell-center latitudes
    tgt_lon_centers : 1D array of target cell-center longitudes
    res             : target resolution (deg), used to build cell edges

    Returns (fraction, mean_ndvi) on the target grid:
        fraction  = (count of fallow pixels in cell * PIXEL_AREA_KM2) / true cell area
        mean_ndvi = mean NDVI of the fallow pixels in the cell
    """
    flat = fallow_ndvi.lat.values
    flon = fallow_ndvi.lon.values
    ndvi_val = fallow_ndvi.values

    nlat, nlon = len(tgt_lat_centers), len(tgt_lon_centers)
    #cell_area = compute_area(tgt_lat_centers, tgt_lon_centers)   # km^2 per cell

    # cell edges: each center +/- half a cell (length N+1)
    lat_edges = np.append(tgt_lat_centers - res / 2, tgt_lat_centers[-1] + res / 2)
    lon_edges = np.append(tgt_lon_centers - res / 2, tgt_lon_centers[-1] + res / 2)

    fraction  = np.full((nlat, nlon), np.nan)
    mean_ndvi = np.full((nlat, nlon), np.nan)

    for ilat in range(nlat):  # full range, no skipped cell
        lo_lat, hi_lat = sorted([lat_edges[ilat], lat_edges[ilat + 1]])
        indlat = np.where((flat >= lo_lat) & (flat < hi_lat))[0]   # half-open [lo, hi)
        if indlat.size == 0:
            continue
        for ilon in range(nlon):
            lo_lon, hi_lon = sorted([lon_edges[ilon], lon_edges[ilon + 1]])
            indlon = np.where((flon >= lo_lon) & (flon < hi_lon))[0]
            if indlon.size == 0:
                continue

            sub_ndvi = ndvi_val[np.ix_(indlat, indlon)]
            n_fallow = int(np.sum(~np.isnan(sub_ndvi))) # fallow-collocated pixels
            n_total  = sub_ndvi.size 
            
            # fraction = fallow ground area / true cell area
            fraction[ilat, ilon] = n_fallow / n_total if n_total > 0 else np.nan
 
            # fraction = fallow ground area / true cell area
            #fraction[ilat, ilon] = (n_fallow * PIXEL_AREA_KM2) / cell_area[ilat, ilon]

            # mean NDVI of fallow pixels only
            if n_fallow > 0:
                mean_ndvi[ilat, ilon] = np.nanmean(sub_ndvi)
    return fraction, mean_ndvi





# ── Load NDVI ─────────────────────────────────────────────────────────────────
ndvi_mean = xr.open_dataset(NDVI_FILE)['NDVI']
landband1 = xr.open_dataset(CDL_FILE)['Band1']

# ── Crop CDL to the NDVI region first to save gigabytes of RAM ────────────────
lat_vals = landband1.lat.values
lon_vals = landband1.lon.values
lat_slc = (slice(float(ndvi_mean.lat.min()), float(ndvi_mean.lat.max()))
           if lat_vals[0] < lat_vals[-1]
           else slice(float(ndvi_mean.lat.max()), float(ndvi_mean.lat.min())))
lon_slc = (slice(float(ndvi_mean.lon.min()), float(ndvi_mean.lon.max()))
           if lon_vals[0] < lon_vals[-1]
           else slice(float(ndvi_mean.lon.max()), float(ndvi_mean.lon.min())))
landband1 = landband1.sel(lat=lat_slc, lon=lon_slc)

# ── Build fallow barren-collocated NDVI on the fine grid ─────────────────────────────
# cast bool -> float so interp accepts it; nearest keeps values clean 0.0 / 1.0
fallow_fine = landband1.isin(FALLOW_CLASS).astype('float32').interp(
    lat=ndvi_mean.lat, lon=ndvi_mean.lon, method="nearest")
fallow_ndvi = xr.where(fallow_fine > 0, ndvi_mean, np.nan)





# ── Target 0.01 deg grid (cell centers) from the fallow-collocated NDVI extent ─
lat_min, lat_max = float(fallow_ndvi.lat.min()), float(fallow_ndvi.lat.max())
lon_min, lon_max = float(fallow_ndvi.lon.min()), float(fallow_ndvi.lon.max())
TARGET_LAT = np.arange(lat_min, lat_max, TARGET_RES, dtype=np.float32)   # centers
TARGET_LON = np.arange(lon_min, lon_max, TARGET_RES, dtype=np.float32)
print(f'target grid: {len(TARGET_LAT)} lat x {len(TARGET_LON)} lon')

# ── Coarsen ───────────────────────────────────────────────────────────────────
print('coarsening to 0.01 deg (this can take a while)...')
fraction, mean_ndvi = coarsen_to_grid(fallow_ndvi, TARGET_LAT, TARGET_LON, TARGET_RES)
print(f'valid mean-NDVI cells: {int(np.isfinite(mean_ndvi).sum()):,}')
print(f'max fallowed fraction: {np.nanmax(fraction):.3f}  (should be <= 1.0)')

frac_da = xr.DataArray(fraction,  dims=["lat", "lon"],
                       coords={"lat": TARGET_LAT, "lon": TARGET_LON})
mean_da = xr.DataArray(mean_ndvi, dims=["lat", "lon"],
                       coords={"lat": TARGET_LAT, "lon": TARGET_LON})




# ── 3 NDVI categories (classification driven by the cell mean NDVI) ───────────
cond = [
     (mean_da < 0.2),
    (mean_da >= 0.2) & (mean_da < 0.4),
    (mean_da >= 0.4),
]
frac_stack = xr.concat([xr.where(c, frac_da, np.nan) for c in cond], dim="ndvi_class")
mean_stack = xr.concat([xr.where(c, mean_da, np.nan) for c in cond], dim="ndvi_class")
frac_stack = frac_stack.assign_coords(ndvi_class=("ndvi_class", NDVI_CLASSES))
mean_stack = mean_stack.assign_coords(ndvi_class=("ndvi_class", NDVI_CLASSES))

 


# ── Assemble dataset (variable order: fallowed_fraction, then mean_ndvi) ──────
fld_ndvi_ds = xr.Dataset({
    "fallow_barren_fraction": frac_stack,
    "mean_ndvi": mean_stack,
})
fld_ndvi_ds = fld_ndvi_ds.assign_coords(lat=fld_ndvi_ds.lat.astype(np.float32),
                                        lon=fld_ndvi_ds.lon.astype(np.float32))



# ── Save ──────────────────────────────────────────────────────────────────────
outfile = f'{basedir}/ndvi_0.01deg_central_CA_{OUT_LABEL}_Fallow_and_Barren_ndvi_categories_2024.nc'
encoding = {v: {"zlib": True, "complevel": 5} for v in fld_ndvi_ds.data_vars}
fld_ndvi_ds.to_netcdf(outfile, encoding=encoding)
print(f'saved: {outfile}')
print('Done.')


 

