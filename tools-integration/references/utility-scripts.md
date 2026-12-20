# Common Utility Scripts

> Extracted from `../SKILL.md`. Loaded on demand when generating code or figures.

## Part 5: Common Utility Scripts

### 5.1 Landsat Data Download

```python
import requests
from sentinelsat import SentinelAPI, GeoJSON

# For Sentinel data
api = SentinelAPI('username', 'password')

footprint = GeoJSON.to_geojson(footprint_geojson)
products = api.query(footprint,
                     date=('20200101', '20201231'),
                     platformname='Sentinel-2',
                     cloudcoverpercentage=(0, 30))

api.download_all(products, directory_path='./data/')
```

### 5.2 Image Preprocessing Pipeline

```python
import rioxarray
import xarray as xr
from osgeo import gdal

def preprocess_landsat(input_path, output_path):
    """Preprocess Landsat data"""
    
    # Open dataset
    ds = gdal.Open(input_path)
    
    # Radiometric calibration
    # ... (implement calibration)
    
    # Atmospheric correction
    # ... (implement correction using 6S or Sen2Cor)
    
    # Save
    ds = None  # Close
    
    return output_path
```

### 5.3 Feature Extraction

```python
import numpy as np
import rasterio
from scipy import ndimage

def extract_features(raster_path):
    """Extract spectral and texture features"""
    
    with rasterio.open(raster_path) as src:
        bands = src.read()
    
    features = []
    
    # Spectral features
    # NDVI
    nir = bands[3].astype(float)
    red = bands[2].astype(float)
    ndvi = (nir - red) / (nir + red)
    features.append(ndvi)
    
    # Texture features (GLCM)
    for band in bands:
        for prop in ['mean', 'variance', 'homogeneity']:
            texture = ndimage.generic_filter(band, 
                lambda x: glcm_property(x, prop), 
                size=3)
            features.append(texture)
    
    return np.stack(features)
```

---


