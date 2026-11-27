# WRF dust simulation inputs (Shu-Hua Chen group, UC Davis)

Code I wrote to prepare land surface inputs for Dr. Shu-Hua Chen's group's WRF dust simulations of dust events in California's Central Valley. My part was making the input datasets, which were used as input for the WRF-Chem model simulations.

## What's here
- `project_2025/` : 2025 scripts. Landsat 8 NDVI over fallowed land, NDVI classes, and regridding from 30 m to 0.01 degrees.
- `Create_data_for_Shu_Hua_WRF_simul_*` : 2026 NDVI datasets in 3 NDVI classes at 0.01 degree (Data1 to Data3, and a fallow + barren version).
- `Create_30m_*` and `Create_0.01deg_*` : fallow + barren land maps for California 2024, at 30 m and 0.01 degree.
- `Create_and_Plot_NDVI_*` : 8-day and 16-day average NDVI.
- `NDVI_plot_*` and `Plotting_*` : plots and comparisons between the datasets.
- `Extracting_only_CA_from_the_whole_US_CDL_data_01June2026.py` : cuts California out of the national CDL.
- `convert_geotiff2nc_30m_monthly_NDVI_landsat8_Central_CA_01June2026` : shell script (GDAL) that converts the NDVI GeoTIFFs to NetCDF.

## Data
Input and output data are large and stay outside git.
