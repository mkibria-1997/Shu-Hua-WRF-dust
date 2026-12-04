#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Thu Dec  3 2026
@author: mkibria

New version of Create_0.01deg_fallow_and_barren_land_fraction_CA_2024_for_Shu_Hua_WRF_simul_05Oct2026.py
with SHRUBLAND added (CDL 152). Same method: true pixel area / true 0.01 deg cell area,
same 0.01 deg WRF grid. Cells outside CA are NaN.
Output: fallow_fraction, barren_fraction, shrubland_fraction (0-1)
        -> data/fallow_barren_and_shrubland_fraction_0.01deg_central_CA_2024.nc (new file, old one kept)
"""
import numpy as np
import xarray as xr


# ── Paths / constants ─────────────────────────────────────────────────────────
basedir       = '/home/mkibria/research_folder/Shu_Hua_project/data'
CDL_FILE      = f'{basedir}/crop_data_30m_cdls_CA_2024.nc'   # CDL 2024 already clipped to CA
GRID_FILE     = f'{basedir}/ndvi_0.01deg_central_CA_8DW_3D_fallowed_ndvi_categories_2024.nc'  # WRF 0.01 deg grid
OUT_FILE      = f'{basedir}/fallow_barren_and_shrubland_fraction_0.01deg_central_CA_2024.nc'

FALLOW_CODES  = [61]           # Fallow/Idle Cropland
BARREN_CODES  = [65, 131]      # Barren (65), Barren (131)
SHRUB_CODES   = [152]          # CHOICE: Shrubland = CDL 152 only (old code 64 not used), decided 3 Dec 2026
R_EARTH       = 6371.0         # km


# ── Area function (true area of each cell, km^2; accounts for curvature) ──────
def compute_area(lat, lon, R=R_EARTH):
    dlat = np.deg2rad(np.abs(np.mean(np.diff(lat))))
    dlon = np.deg2rad(np.abs(np.mean(np.diff(lon))))
    lat_rad = np.deg2rad(lat)
    return (R**2) * dlat * dlon * np.cos(lat_rad[:, np.newaxis]) * np.ones((len(lat), len(lon)))


# ── Target 0.01 deg grid (cell centers) from the earlier WRF file ─────────────
grid = xr.open_dataset(GRID_FILE)
TARGET_LAT = grid.lat.values.astype(np.float64)
TARGET_LON = grid.lon.values.astype(np.float64)
grid.close()
nlat, nlon = len(TARGET_LAT), len(TARGET_LON)
print(f'target grid: {nlat} lat x {nlon} lon')

cell_area = compute_area(TARGET_LAT, TARGET_LON)    # km^2 per 0.01 deg cell

# cell edges: each center +/- half a cell (length N+1)
dlat_t = np.mean(np.diff(TARGET_LAT))
dlon_t = np.mean(np.diff(TARGET_LON))
lat_edges = np.append(TARGET_LAT - dlat_t / 2, TARGET_LAT[-1] + dlat_t / 2)
lon_edges = np.append(TARGET_LON - dlon_t / 2, TARGET_LON[-1] + dlon_t / 2)


# ── Load CDL and crop it to the target grid to save RAM ───────────────────────
cdl = xr.open_dataset(CDL_FILE)['Band1'].sortby('lat').sortby('lon')
cdl = cdl.sel(lat=slice(lat_edges[0], lat_edges[-1]), lon=slice(lon_edges[0], lon_edges[-1]))
flat = cdl.lat.values
flon = cdl.lon.values
cdl_val = cdl.values

# CHECK: shrubland pixels must exist in this CDL (if 0, the code 152 is wrong for this file)
n_shrub_pix = int(np.isin(cdl_val, SHRUB_CODES).sum())
print(f'shrubland (CDL 152) 30 m pixels in domain: {n_shrub_pix:,}')

# true area of each CDL pixel (km^2); depends only on latitude, so one value per row
dlat_p = np.deg2rad(np.abs(np.mean(np.diff(flat))))
dlon_p = np.deg2rad(np.abs(np.mean(np.diff(flon))))
pix_area_row = (R_EARTH**2) * dlat_p * dlon_p * np.cos(np.deg2rad(flat))
print(f'CDL pixel area at {flat.mean():.2f}N: {pix_area_row.mean() * 1e6:.0f} m^2')

# which 0.01 deg cell each CDL row / column falls in (half-open [lo, hi))
# np.searchsorted: for each value, finds its position in the sorted edges array
ilat_row = np.searchsorted(lat_edges, flat, side='right') - 1
ilon_col = np.searchsorted(lon_edges, flon, side='right') - 1
ilat_row = np.clip(ilat_row, 0, nlat - 1)
ilon_col = np.clip(ilon_col, 0, nlon - 1)


# ── Sum true pixel area of a class inside every 0.01 deg cell ─────────────────
def area_per_cell(mask2d):
    rows, cols = np.nonzero(mask2d)
    idx = ilat_row[rows] * nlon + ilon_col[cols]
    # np.bincount with weights: adds up pixel areas that share the same cell index
    area = np.bincount(idx, weights=pix_area_row[rows], minlength=nlat * nlon)
    return area.reshape(nlat, nlon)

fallow_area = area_per_cell(np.isin(cdl_val, FALLOW_CODES))
barren_area = area_per_cell(np.isin(cdl_val, BARREN_CODES))
shrub_area  = area_per_cell(np.isin(cdl_val, SHRUB_CODES))
valid_area  = area_per_cell(~np.isnan(cdl_val))     # CDL area inside CA

fallow_fraction    = fallow_area / cell_area
barren_fraction    = barren_area / cell_area
shrubland_fraction = shrub_area  / cell_area

# cells with no CDL data at all (outside CA) -> NaN
no_data = valid_area == 0
fallow_fraction[no_data]    = np.nan
barren_fraction[no_data]    = np.nan
shrubland_fraction[no_data] = np.nan

total_fraction = fallow_fraction + barren_fraction + shrubland_fraction
print(f'max fallow fraction:    {np.nanmax(fallow_fraction):.3f}  (should be <= ~1.0)')
print(f'max barren fraction:    {np.nanmax(barren_fraction):.3f}  (should be <= ~1.0)')
print(f'max shrubland fraction: {np.nanmax(shrubland_fraction):.3f}  (should be <= ~1.0)')
print(f'max fallow+barren+shrubland: {np.nanmax(total_fraction):.3f}  (should be <= ~1.0)')
print(f'cells with shrubland > 0: {int(np.nansum(shrubland_fraction > 0)):,}')
print(f'NaN cells (outside CA): {int(no_data.sum()):,} of {nlat * nlon:,}')
print(f'max (CDL area / cell area): {np.nanmax(valid_area / cell_area):.3f}  (should be ~1.0)')


# ── Assemble dataset ──────────────────────────────────────────────────────────
ds = xr.Dataset(
    {
        "fallow_fraction":    (["lat", "lon"], fallow_fraction),
        "barren_fraction":    (["lat", "lon"], barren_fraction),
        "shrubland_fraction": (["lat", "lon"], shrubland_fraction),
    },
    coords={"lat": TARGET_LAT.astype(np.float32), "lon": TARGET_LON.astype(np.float32)},
)
ds["fallow_fraction"].attrs    = {'long_name': 'Fraction of 0.01 deg cell area that is fallow land (CDL 61)',
                                  'units': '1'}
ds["barren_fraction"].attrs    = {'long_name': 'Fraction of 0.01 deg cell area that is barren land (CDL 65, 131)',
                                  'units': '1'}
ds["shrubland_fraction"].attrs = {'long_name': 'Fraction of 0.01 deg cell area that is shrubland (CDL 152)',
                                  'units': '1'}
ds.attrs = {
    'description'  : 'Fallow, barren and shrubland fraction at 0.01 deg over Central California, 2024',
    'method'       : 'sum of lat-dependent CDL pixel area / lat-dependent cell area, area = R^2*dlat*dlon*cos(lat)',
    'source'       : 'USDA NASS Cropland Data Layer 2024 (30 m, regridded to lat/lon)',
    'grid'         : 'same 0.01 deg grid as ndvi_0.01deg_central_CA_*_fallowed_ndvi_categories_2024.nc',
    'classes'      : 'fallow = CDL 61; barren = CDL 65, 131; shrubland = CDL 152',
    'script'       : 'Create_0.01deg_fallow_barren_and_shrubland_fraction_CA_2024_for_Shu_Hua_WRF_simul_03Dec2026.py',
    'created_by'   : 'mkibria',
    'creation_date': '2026-12-03'
}


# ── Save ──────────────────────────────────────────────────────────────────────
encoding = {v: {"zlib": True, "complevel": 5, "dtype": "float32", "_FillValue": np.nan}
            for v in ds.data_vars}
ds.to_netcdf(OUT_FILE, encoding=encoding)
print(f'saved: {OUT_FILE}')
