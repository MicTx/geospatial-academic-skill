# Publication-Ready Visualization (Enhanced)

> Extracted from `../SKILL.md`. Loaded on demand when generating code or figures.

## Part 8: Publication-Ready Visualization (Enhanced)

### 8.1 Journal Figure Standards

| Journal Type | Resolution | Format | Color Mode |
|-------------|------------|--------|------------|
| Elsevier (ISPRS, RSE) | 300+ dpi | TIFF, PNG | CMYK/RGB |
| IEEE | 300+ dpi | TIFF, EPS | RGB |
| Nature/Science | 300+ dpi | PDF, TIFF | RGB |
| MDPI | 300+ dpi | PNG, TIFF | RGB |

### 8.2 Color Schemes

**Sequential (Continuous Data):**
```
- White → Blue: Viridis, Blues, Cubehelix
- White → Red: YlOrRd, Reds, Magma
```

**Diverging (With Midpoint):**
```
- Blue → White → Red: RdBu, Coolwarm
- Purple → White → Green: PuOr
```

**Categorical (Discrete Classes):**
```
- Set1 (9 colors): Good for 5-9 classes
- Set2 (8 colors): Muted colors
- Tableau10: Colorblind-friendly
```

### 8.3 Publication-Ready Maps

```python
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors

# Professional map with all elements
fig, ax = plt.subplots(figsize=(12, 10))

# Use perceptually uniform colormap
cmap = plt.cm.viridis
im = ax.imshow(data, cmap=cmap, extent=extent)

# Colorbar with proper formatting
cbar = plt.colorbar(im, ax=ax, shrink=0.8, pad=0.02)
cbar.set_label('Variable (unit)', fontsize=12)

# Professional styling
ax.set_xlabel('Longitude (°E)', fontsize=12)
ax.set_ylabel('Latitude (°N)', fontsize=12)
ax.set_title('Figure Title', fontsize=14, fontweight='bold')

# Grid
ax.grid(True, alpha=0.3, linestyle='--')

# Scale bar (manual)
ax.plot([lon1, lon2], [lat1, lat1], 'k-', lw=2)
ax.text((lon1+lon2)/2, lat1-0.5, '50 km', ha='center', fontsize=10)

# North arrow
ax.annotate('N', xy=(0.95, 0.95), xycoords='axes fraction',
            fontsize=14, fontweight='bold', ha='center')

plt.tight_layout()
plt.savefig('figure_map.tiff', dpi=300, bbox_inches='tight')
plt.show()
```

### 8.4 Multi-Panel Figures

```python
# Professional multi-panel figure
fig = plt.figure(figsize=(16, 12))

# GridSpec for flexible layout
gs = fig.add_gridspec(3, 3, hspace=0.3, wspace=0.3)

# (a) Study area
ax1 = fig.add_subplot(gs[0, 0])
ax1.imshow(study_area_map, cmap='terrain')
ax1.set_title('(a) Study Area', fontsize=12, fontweight='bold')
ax1.set_xlabel('Longitude')
ax1.set_ylabel('Latitude')

# (b) Results map
ax2 = fig.add_subplot(gs[0, 1:])
ax2.imshow(results_map, cmap='RdYlBu_r')
ax2.set_title('(b) Classification Result', fontsize=12, fontweight='bold')

# (c) Time series
ax3 = fig.add_subplot(gs[1, :2])
ax3.plot(years, data1, 'o-', label='Series 1', markersize=4)
ax3.plot(years, data2, 's-', label='Series 2', markersize=4)
ax3.set_xlabel('Year')
ax3.set_ylabel('Value')
ax3.set_title('(c) Temporal Trend', fontsize=12, fontweight='bold')
ax3.legend()
ax3.grid(True, alpha=0.3)

# (d) Accuracy comparison
ax4 = fig.add_subplot(gs[1, 2])
methods = ['Method A', 'Method B', 'Method C']
accuracy = [85, 89, 92]
colors = ['#3498db', '#2ecc71', '#e74c3c']
bars = ax4.bar(methods, accuracy, color=colors)
ax4.set_ylabel('Accuracy (%)')
ax4.set_title('(d) Accuracy', fontsize=12, fontweight='bold')
ax4.set_ylim([80, 95])

# (e) Scatter plot
ax5 = fig.add_subplot(gs[2, 0])
ax5.scatter(x, y, c=values, cmap='viridis', alpha=0.7)
ax5.set_xlabel('Variable X')
ax5.set_ylabel('Variable Y')
ax5.set_title('(e) Correlation', fontsize=12, fontweight='bold')

# (f) Box plot
ax6 = fig.add_subplot(gs[2, 1])
ax6.boxplot([data1, data2, data3], labels=['A', 'B', 'C'])
ax6.set_ylabel('Value')
ax6.set_title('(f) Distribution', fontsize=12, fontweight='bold')

# (g) Summary table
ax7 = fig.add_subplot(gs[2, 2])
ax7.axis('off')
table_data = [['Metric', 'Value'], ['OA', '89%'], ['Kappa', '0.86']]
table = ax7.table(cellText=table_data, loc='center', cellLoc='center')
table.auto_set_font_size(False)
table.set_fontsize(10)
table.scale(1, 2)
ax7.set_title('(g) Summary', fontsize=12, fontweight='bold')

plt.savefig('multi_panel_figure.tiff', dpi=300, bbox_inches='tight')
plt.show()
```

### 8.5 Statistical Visualization

**Effect Size Plot:**
```python
# Forest plot / Effect size plot
fig, ax = plt.subplots(figsize=(10, 6))

studies = ['Study A', 'Study B', 'Study C', 'Study D', 'Meta-analysis']
effects = [0.5, 0.8, 0.3, 0.6, 0.55]
ci_lower = [0.3, 0.5, 0.1, 0.3, 0.45]
ci_upper = [0.7, 1.1, 0.5, 0.9, 0.65]

y_pos = np.arange(len(studies))

# Plot points and error bars
ax.errorbar(effects, y_pos, xerr=[np.array(effects)-np.array(ci_lower), 
                                    np.array(ci_upper)-np.array(effects)],
            fmt='o', capsize=5, color='black')

# Reference line
ax.axvline(x=0, color='red', linestyle='--', linewidth=1)

ax.set_yticks(y_pos)
ax.set_yticklabels(studies)
ax.set_xlabel('Effect Size (Cohen\'s d)')
ax.set_title('Forest Plot', fontsize=14, fontweight='bold')

plt.tight_layout()
plt.savefig('forest_plot.png', dpi=300)
plt.show()
```

**Confidence Interval Plot:**
```python
# Coefficient plot with confidence intervals
fig, ax = plt.subplots(figsize=(10, 6))

variables = ['Intercept', 'Variable 1', 'Variable 2', 'Variable 3', 'Variable 4']
coefs = [2.5, 0.8, -0.5, 1.2, 0.3]
ci_lower = [2.0, 0.4, -0.9, 0.7, 0.0]
ci_upper = [3.0, 1.2, -0.1, 1.7, 0.6]

y_pos = np.arange(len(variables))

ax.barh(y_pos, coefs, xerr=[np.array(coefs)-np.array(ci_lower), 
                             np.array(ci_upper)-np.array(coefs)],
        color='steelblue', alpha=0.7, capsize=3)

ax.axvline(x=0, color='red', linestyle='--')
ax.set_yticks(y_pos)
ax.set_yticklabels(variables)
ax.set_xlabel('Coefficient Value')
ax.set_title('Regression Coefficients with 95% CI', fontsize=14, fontweight='bold')

plt.tight_layout()
plt.savefig('coefficient_plot.png', dpi=300)
plt.show()
```

### 8.6 Interactive Visualizations (Web)

```python
# Create interactive map with Plotly
import plotly.express as px
import pandas as pd

# Interactive scatter map
df = pd.DataFrame({
    'lat': [39.9, 40.0, 40.1],
    'lon': [116.4, 116.5, 116.6],
    'value': [100, 200, 150],
    'category': ['A', 'B', 'A']
})

fig = px.scatter_mapbox(df, lat='lat', lon='lon', color='value',
                        size='value', zoom=10,
                        mapbox_style='carto-positron')
fig.update_layout(title='Interactive Map')
fig.write_html('interactive_map.html')
```

### 8.7 Animation for Time Series

```python
# Create time series animation
import matplotlib.animation as animation
from matplotlib.animation import FuncAnimation

fig, ax = plt.subplots(figsize=(10, 6))

def animate(frame):
    ax.clear()
    ax.plot(x[:frame], y[:frame], 'b-')
    ax.set_xlim([0, max(x)])
    ax.set_ylim([min(y), max(y)])
    ax.set_title(f'Time Step: {frame}')
    ax.set_xlabel('X')
    ax.set_ylabel('Y')

ani = FuncAnimation(fig, animate, frames=100, interval=50)
ani.save('time_series.gif', writer='pillow', fps=10)
```

---


