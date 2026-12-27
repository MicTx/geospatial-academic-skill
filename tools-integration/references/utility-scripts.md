# Common Utility Scripts

> Extracted from `../SKILL.md`. Loaded on demand when generating code or figures.

## Part 5: Common Utility Scripts

### 5.1 Data access and preprocessing

Use the authorized catalog connector for the named sensor. Keep authentication in the provider. Record the product IDs, processing level, dates and coverage. Validate input and output CRS, extent, masks and units against the requested product. Record actual calibration steps and verify the output can be reopened before reporting completion.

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


