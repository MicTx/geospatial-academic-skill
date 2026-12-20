# Statistical Analysis Templates

> Extracted from `../SKILL.md`. Loaded on demand when generating code or figures.

## Part 4: Statistical Analysis Templates

### 4.1 Accuracy Metrics Calculation

```python
import numpy as np
from sklearn.metrics import accuracy_score, cohen_kappa_score, f1_score

def calculate_metrics(y_true, y_pred, class_names):
    """Calculate comprehensive accuracy metrics"""
    
    # Overall accuracy
    oa = accuracy_score(y_true, y_pred)
    
    # Kappa
    kappa = cohen_kappa_score(y_true, y_pred)
    
    # Per-class metrics
    f1_per_class = f1_score(y_true, y_pred, average=None)
    
    # Macro F1
    f1_macro = f1_score(y_true, y_pred, average='macro')
    
    results = {
        'Overall Accuracy': oa,
        'Kappa': kappa,
        'F1 (Macro)': f1_macro,
        'Per-class F1': dict(zip(class_names, f1_per_class))
    }
    
    return results
```

### 4.2 Spatial Correlation Analysis

```python
from scipy import stats
import numpy as np

def spatial_autocorrelation(values, coordinates):
    """Calculate Moran's I"""
    from libpysal.weights import Queen
    import esda
    
    # Create spatial weights
    gdf = gpd.GeoDataFrame({'value': values, 'geometry': points})
    w = Queen.from_dataframe(gdf)
    w.transform = 'r'
    
    # Calculate Moran's I
    moran = esda.Moran(values, w)
    
    return moran.I, moran.p_sim
```

### 4.3 Trend Analysis

```python
from scipy import stats
import numpy as np

def linear_trend(time_series):
    """Calculate linear trend"""
    x = np.arange(len(time_series))
    slope_value, p_value, intercept, r, std_err = stats.linregress(x, time_series)
    
    return {
        'slope': slope,
        'intercept': intercept,
        'r_squared': r_value**2,
        'p_value': p_value,
        'trend': 'increasing' if slope > 0 and p_value < 0.05 else 'decreasing' if slope < 0 and p_value < 0.05 else 'no significant trend'
    }
```

---


