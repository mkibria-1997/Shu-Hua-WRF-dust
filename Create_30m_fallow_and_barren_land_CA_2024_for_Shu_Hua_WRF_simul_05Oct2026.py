#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Mon Oct  5 2026
@author: mkibria

Fallow land and barren land for California 2024 at the native CDL resolution
(~30 m; lat/lon grid with 0.0003259 deg step) for Shu-Hua's WRF dust simulation
(Nov 11, 2024 dust event).

Output file has two variables on the CDL grid:
    fallow_land : 1 = fallow (CDL 61),          0 = other land, 255 = outside CA
    barren_land : 1 = barren (CDL 65 and 131),  0 = other land, 255 = outside CA

"""
import numpy as np
import xarray as xr


# ── Paths / constants ─────────────────────────────────────────────────────────
basedir       = '/home/mkibria/research_folder/codes/Shu_Hua_project/data'
CDL_FILE      = f'{basedir}/crop_data_30m_cdls_CA_2024.nc'   # CDL 2024 already clipped to CA
OUT_FILE      = f'{basedir}/fallow_and_barren_land_30m_CA_2024.nc'

FALLOW_CODES  = [61]           # Fallow/Idle Cropland
BARREN_CODES  = [65, 131]      # Barren (65), Barren (131)
FILL          = 255            # outside CA (NaN in the CDL file)


# ── Load CDL ──────────────────────────────────────────────────────────────────
cdl = xr.open_dataset(CDL_FILE)['Band1']
cdl_val = cdl.values
outside = np.isnan(cdl_val)     # CDL was clipped to CA, outside CA is NaN


# ── Build 0/1 masks (255 outside CA) ──────────────────────────────────────────
def make_mask(codes):
    mask = np.isin(cdl_val, codes).astype(np.uint8)
    mask[outside] = FILL
    return mask

fallow_land = make_mask(FALLOW_CODES)
barren_land = make_mask(BARREN_CODES)

print(f'fallow pixels: {int((fallow_land == 1).sum()):,}')
print(f'barren pixels: {int((barren_land == 1).sum()):,}')


# ── Assemble dataset ──────────────────────────────────────────────────────────
ds = xr.Dataset(
    {
        "fallow_land": (["lat", "lon"], fallow_land),
        "barren_land": (["lat", "lon"], barren_land),
    },
    coords={"lat": cdl.lat.values, "lon": cdl.lon.values},
)
ds["fallow_land"].attrs = {'long_name': 'Fallow land (CDL 61)',
                           'flag_values': '0 = other land, 1 = fallow'}
ds["barren_land"].attrs = {'long_name': 'Barren land (CDL 65, 131)',
                           'flag_values': '0 = other land, 1 = barren'}
ds.attrs = {
    'description'  : 'Fallow and barren land masks for California, 2024, from USDA CDL',
    'source'       : 'USDA NASS Cropland Data Layer 2024 (30 m, regridded to lat/lon)',
    'resolution'   : '0.0003259 deg (~36 m N-S, ~29 m E-W at 37N)',
    'created_by'   : 'mkibria',
    'creation_date': '2026-10-05'
}


# ── Save ──────────────────────────────────────────────────────────────────────
encoding = {v: {"zlib": True, "complevel": 5, "dtype": "uint8", "_FillValue": FILL}
            for v in ds.data_vars}
ds.to_netcdf(OUT_FILE, encoding=encoding)
print(f'saved: {OUT_FILE}')


#data = xr.open_dataset('/home/mkibria/research_folder/codes/Shu_Hua_project/data/fallow_and_barren_land_30m_CA_2024.nc')
