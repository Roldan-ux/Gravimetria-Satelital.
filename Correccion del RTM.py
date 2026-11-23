'''
La base de datos satelitales (GGMplus) presenta un modelo del campo gravitacional incorporando 
datos gravimétricos  satelitales (GRACE y GOCE), datos gravimétricos  obtenidos del EGM2008 y 
efectos gravitacionales generados por la geologia local, derivado del modelo del terreno residual (RTM) 

De acuerdo con (Ananda, Arisbaya, & Grandis, 2025) el modelo RTM le aporta una imagen de alta resolución a los datos de
GGMplus, sin embargo, al estar incorporado se muestran solo los efectos gravitacionales de las características topográficas 
del terreno, no la representación geológica real del suelo. 

en otras palabras, el modelo RTM es un modelo matemático que se ajusta a los valores reales, pero no deja de ser una 
representacion artificial. Por lo tanto, se elimina este efecto gravimétrico al mapa de la corrección de aire libre
(Mapa de gravedad aire libre en el repositorio), con el proposito de obtener unicamente la representacion espacial de
la gravedad real. 

Los datos gravimétricos del modelo del terreno residual se obtienen mediante el siguiente enlace: 
https://ddfe.curtin.edu.au/gravitymodels/ERTM2160/data/dg/ 
'''


import numpy as np
import rasterio
import matplotlib.pyplot as plt

from pyproj import CRS, Transformer

from rasterio.transform import from_bounds

from rasterio.warp import (
    reproject,
    Resampling
)




minlon, maxlon = -86.95, -86.71
minlat, maxlat = 12.52, 12.70




#- int16 BIG-ENDIAN
#- reshape FORTRAN
#- flipud()
#- factor 0.1


# leer binario
raw = np.fromfile(
    "N10W090.dg",
    dtype=">i2"
)

# reshape FORTRAN
rtm = raw.reshape(
    (2500, 2500),
    order='F'
)

# invertir norte-sur
rtm = np.flipud(rtm)

# convertir a float y aplicar escala
rtm = rtm.astype(np.float32) * 0.1

# nodata
rtm[rtm < -3000] = np.nan

print("Archivo .dg leído correctamente")



# 5 grados / 2500 pixeles
res = 5.0 / 2500.0


# TILE ORIGINAL


tile_minlon = -90
tile_maxlat = 15


# EXTRAER SUBAREA

col1 = int((minlon - tile_minlon) / res)
col2 = int((maxlon - tile_minlon) / res)

row1 = int((tile_maxlat - maxlat) / res)
row2 = int((tile_maxlat - minlat) / res)

rtm_sub = rtm[
    row1:row2,
    col1:col2
]

print("Subárea RTM extraída")


# TRANSFORMAR A UTM

crs_wgs84 = CRS.from_epsg(4326)


crs_utm = CRS.from_epsg(32616)

transformer = Transformer.from_crs(
    crs_wgs84,
    crs_utm,
    always_xy=True
)

x_min, y_min = transformer.transform(
    minlon,
    minlat
)

x_max, y_max = transformer.transform(
    maxlon,
    maxlat
)


# GEOREFERENCIA RTM

transform = from_bounds(
    x_min,
    y_min,
    x_max,
    y_max,
    rtm_sub.shape[1],
    rtm_sub.shape[0]
)


# EXPORTAR RTM A TIFF


with rasterio.open(
    "RTM_Telica.tif",
    "w",
    driver="GTiff",
    height=rtm_sub.shape[0],
    width=rtm_sub.shape[1],
    count=1,
    dtype=np.float32,
    crs=crs_utm,
    transform=transform,
    nodata=np.nan
) as dst:

    dst.write(
        rtm_sub.astype(np.float32),
        1
    )

print("RTM exportado a TIFF")


# LEER TIFF DE GRAVEDAD


with rasterio.open("Telica(prueba1).tif") as src:

    grav = src.read(1)

    profile = src.profile

    rtm_interp = np.empty_like(
        grav,
        dtype=np.float32
    )


    # INTERPOLAR RTM AL GRID DEL TIFF


    reproject(
        source=rtm_sub.astype(np.float32),

        destination=rtm_interp,

        src_transform=transform,
        src_crs=crs_utm,

        dst_transform=src.transform,
        dst_crs=src.crs,

        resampling=Resampling.bilinear
    )

    grav_bounds = src.bounds


# MOSTRAR RTM INTERPOLADO


plt.figure(figsize=(7,5.5))

plt.imshow(
    rtm_interp,

    extent=(
        grav_bounds.left,
        grav_bounds.right,
        grav_bounds.bottom,
        grav_bounds.top
    ),

    cmap="jet"
)

plt.colorbar(label="mGal")

plt.title("Modelo de Terreno Residual (RTM)")

plt.xlabel("Este")
plt.ylabel("Norte")

plt.xticks(rotation=45)

plt.tight_layout()

plt.show()


# CALCULAR GRAVEDAD PURA


grav_pura = grav - rtm_interp


# MOSTRAR GRAVEDAD PURA

plt.figure(figsize=(7,5.5))

plt.imshow(
    grav_pura,

    extent=(
        grav_bounds.left,
        grav_bounds.right,
        grav_bounds.bottom,
        grav_bounds.top
    ),

    cmap="jet"
)

plt.colorbar(label="mGal")

plt.title("Anomalia aire libre (FA)")

plt.xlabel("Este")
plt.ylabel("Norte")

plt.xticks(rotation=45)

plt.tight_layout()

plt.show()



with rasterio.open(
    "gravedad_pura.tif",
    "w",
    **profile
) as dst:

    dst.write(
        grav_pura.astype(np.float32),
        1
    )

print("TIFF gravedad pura guardado")



transformer_inv = Transformer.from_crs(
    src.crs,
    crs_wgs84,
    always_xy=True
)

rows, cols = grav_pura.shape

row_idx, col_idx = np.indices(
    (rows, cols)
)

x, y = rasterio.transform.xy(
    src.transform,
    row_idx.flatten(),
    col_idx.flatten()
)

x = np.array(x)
y = np.array(y)

lon, lat = transformer_inv.transform(
    x,
    y
)

z = grav_pura.flatten()

datos = np.column_stack((
    lon,
    lat,
    z
))



np.savetxt(
    "gravedad_pura.txt",

    datos,

    fmt="%.8f %.8f %.4f",

    delimiter=" ",

    header='x y z',

    comments=""
)

print("Archivo TXT guardado")
