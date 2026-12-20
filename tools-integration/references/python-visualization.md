# Python & Geospatial Visualization Templates

> Extracted from `../SKILL.md`. Loaded on demand when generating code or figures.

## Part 2: Python Visualization Templates

### 2.1 Basic Plotting (Matplotlib)

```python
import matplotlib.pyplot as plt
import numpy as np

# Basic line plot
fig, ax = plt.subplots(figsize=(10, 6))
ax.plot(x, y, 'b-', linewidth=2, label='Data')
ax.set_xlabel('Year', fontsize=12)
ax.set_ylabel('Area (km²)', fontsize=12)
ax.set_title('Urban Expansion', fontsize=14)
ax.legend()
ax.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig('figure1.png', dpi=300)
plt.show()
```

### 2.2 Classification Results Map

```python
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import ListedColormap

# Define colormap for land cover classes
classes = ['Water', 'Forest', 'Urban', 'Agriculture', 'Bare']
colors = ['#1E90FF', '#228B22', '#FF6347', '#FFD700', '#D3D3D3']
cmap = ListedColormap(colors)

fig, ax = plt.subplots(figsize=(12, 10))
im = ax.imshow(classification_result, cmap=cmap, vmin=0, vmax=4)

# Add colorbar
cbar = plt.colorbar(im, ticks=range(5))
cbar.set_label('Land Cover Class', fontsize=12)
cbar.ax.set_yticklabels(classes)

# Add elements
ax.set_title('Land Cover Classification Result', fontsize=14)
ax.set_xlabel('Longitude', fontsize=12)
ax.set_ylabel('Latitude', fontsize=12)

# Add north arrow
ax.annotate('N', xy=(0.95, 0.95), xycoords='axes fraction',
            fontsize=14, fontweight='bold', ha='center')

plt.tight_layout()
plt.savefig('classification_map.png', dpi=300)
plt.show()
```

### 2.3 Accuracy Assessment Visualization

```python
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from sklearn.metrics import confusion_matrix

# Confusion matrix
cm = confusion_matrix(y_true, y_pred)

fig, ax = plt.subplots(figsize=(10, 8))
sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', ax=ax,
            xticklabels=classes, yticklabels=classes)

ax.set_xlabel('Predicted Label', fontsize=12)
ax.set_ylabel('True Label', fontsize=12)
ax.set_title('Confusion Matrix', fontsize=14)

plt.tight_layout()
plt.savefig('confusion_matrix.png', dpi=300)
plt.show()
```

### 2.4 Time Series Visualization

```python
import matplotlib.pyplot as plt
import pandas as pd

# Time series with multiple variables
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8), sharex=True)

# Top: LST
ax1.plot(dates, lst, 'r-', linewidth=2, label='LST')
ax1.set_ylabel('Land Surface Temperature (°C)', fontsize=12)
ax1.legend()
ax1.grid(True, alpha=0.3)
ax1.set_title('Temporal Analysis of LST and NDVI', fontsize=14)

# Bottom: NDVI
ax2.plot(dates, ndvi, 'g-', linewidth=2, label='NDVI')
ax2.set_xlabel('Date', fontsize=12)
ax2.set_ylabel('NDVI', fontsize=12)
ax2.legend()
ax2.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('time_series.png', dpi=300)
plt.show()
```

### 2.5 Multi-Panel Figure

```python
fig, axes = plt.subplots(2, 2, figsize=(14, 12))

# Panel A
ax1 = axes[0, 0]
im1 = ax1.imshow(data1, cmap='viridis')
ax1.set_title('(a) Study Area', fontsize=12)
plt.colorbar(im1, ax=ax1)

# Panel B
ax2 = axes[0, 1]
ax2.scatter(x, y, c=values, cmap='RdYlBu_r')
ax2.set_title('(b) Spatial Distribution', fontsize=12)

# Panel C
ax3 = axes[1, 0]
ax3.bar(categories, values, color='steelblue')
ax3.set_title('(c) Category Comparison', fontsize=12)

# Panel D
ax4 = axes[1, 1]
ax4.plot(time, series1, 'b-', label='Series 1')
ax4.plot(time, series2, 'r--', label='Series 2')
ax4.set_title('(d) Temporal Trend', fontsize=12)
ax4.legend()

plt.tight_layout()
plt.savefig('multi_panel.png', dpi=300)
plt.show()
```

---

## Part 3: Geospatial Visualization (Geopandas/Folium)

### 3.1 Choropleth Map

```python
import geopandas as gpd
import matplotlib.pyplot as plt

# Load shapefile
gdf = gpd.read_file('study_area.shp')

fig, ax = plt.subplots(figsize=(10, 8))
gdf.plot(column='value', cmap='YlOrRd', legend=True,
         edgecolor='black', linewidth=0.5, ax=ax)

ax.set_title('Choropleth Map', fontsize=14)
ax.set_xlabel('Longitude')
ax.set_ylabel('Latitude')

# Add scale and north arrow
ax.annotate('N', xy=(0.95, 0.95), xycoords='axes fraction',
            fontsize=14, fontweight='bold')

plt.tight_layout()
plt.savefig('choropleth.png', dpi=300)
plt.show()
```

### 3.2 Interactive Map (Folium)

```python
import folium
from folium.plugins import MarkerCluster

# Create base map
m = folium.Map(location=[lat, lon], zoom_start=11, tiles='CartoDB positron')

# Add study area boundary
folium.GeoJson(
    boundary_geojson,
    name='Study Area',
    style_function=lambda x: {'fillColor': 'blue', 'color': 'blue', 'fillOpacity': 0.1}
).add_to(m)

# Add sample points
marker_cluster = MarkerCluster().add_to(m)
for idx, row in samples.iterrows():
    folium.CircleMarker(
        location=[row['lat'], row['lon']],
        radius=5,
        popup=f"Class: {row['class']}",
        color='blue',
        fill=True
    ).add_to(marker_cluster)

# Add layer control
folium.LayerControl().add_to(m)

# Save
m.save('interactive_map.html')
```

---


