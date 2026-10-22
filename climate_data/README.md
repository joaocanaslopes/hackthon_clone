### Climate Data Extraction (ERA5)

Climate data (Mean Annual Temperature and Total Annual Accumulated Precipitation) 
were programmatically extracted using the official Copernicus API (`cdsapi`) for 
the 144 geographic coordinates included in this study. 

To optimize processing time on the API server without compromising ecological 
precision, a standard synoptic temporal sampling of 6-hour intervals (00:00, 
06:00, 12:00, and 18:00 UTC) was adopted. These aggregated annual indices were 
then intersected with the soil and foliar nutritional analysis datasets to model nutrient deficiencies.

• Variables Included: temp_media_anual (°C), precip_total_anual (mm).

• Data Source: ERA5 single levels reanalysis via Copernicus Climate Data Store.

• Resolution: Native spatial grid (~0.25° grid mapping via nearest neighbor).
