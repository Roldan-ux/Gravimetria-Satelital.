'''
El código mostrado tiene como función crear un archivo TIF utilizando los datos obtenidos en formato txt a partir del script nombrado: Mapa de Gravedad aire libre.
Este código se encarga de crear y mostrar visualmente la distribución espacial de las anomalías gravimétricas (corrección de aire libre). 

El valor de la gravedad medida en un punto disminuirá en función de la altura en la que se encuentra debido a que mientras mayor altura exista, mayor distancia
habrá entre dicho punto y el centro de masa de la tierra. La corrección de aire libre corrige ese efecto generado por la altura. Calcula matemáticamente el valor 
que se obtendría si se trasladara el punto de medición hacia el punto de referencia (nivel del geoide o nivel medio del mar). 

'''
import numpy as np
import geopandas as gpd
import pandas as pd
import matplotlib.pyplot as plt
from pykrige.ok import OrdinaryKriging
from rasterio.transform import from_bounds
import rasterio
from pyproj import CRS, Transformer
from scipy.interpolate import griddata

telicaA= pd.read_csv("telica(prueba1).txt", sep=" ", skiprows=1)
longitude= telicaA.iloc[:, 0]
latitude= telicaA.iloc[:, 1]
gravity= telicaA.iloc[:, 2]

crs_wgs84= CRS.from_epsg(4326)
crs_utm= CRS.from_epsg(32616)

transformer= Transformer.from_crs(crs_wgs84, crs_utm, always_xy=True)
utm_x, utm_y= transformer.transform(longitude.values, latitude.values)

x_min= np.min(utm_x)
x_max= np.max(utm_x)
y_min= np.min(utm_y)
y_max= np.max(utm_y)
step= 220

grid_x= np.arange(x_min, x_max, step)
grid_y= np.arange(y_min, y_max, step)

grid_z= griddata((utm_x, utm_y), gravity, (grid_x[None, :], grid_y[:, None]), method="linear")
gridinv=grid_z[::-1,:]
plt.imshow(gridinv, extent=(x_min, x_max, y_min, y_max), cmap="jet")
plt.colorbar()
plt.title("Perturbación gravimétrica")
plt.xticks(rotation=45)
plt.show()


transform= from_bounds(x_min, y_min, x_max, y_max, len(grid_x), len(grid_y))
with rasterio.open(
    "Telica(prueba1).tif",
    "w",
    driver="GTiff",
    height=len(grid_y),
    width=len(grid_x),
    count=1,
    crs="EPSG:32616",
    transform=transform,
    dtype=np.float64,
) as dst:
    dst.write(gridinv, 1)

print

