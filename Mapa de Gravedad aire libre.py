'''Este código delimita y extrae datos gravimétricos correspondientes a un área de interés. Para ello, es necesario conocer las coordenadas de Longitud (máxima, mínima) y 
Latitud (máxima, mínima) en decimales. En dicho código se muestran las coordenadas correspondientes al complejo volcánico Telica, ubicado en el departamento de León, Nicaragua. 

Antes de ejecutar, es necesario el siguiente orden en la carpeta de trabajo:

| Carpeta principal
   |---> __pycache__(subcarpeta) 
   |        |-->data.cpython-312 (archivo de Python compilado)
   |
   |---> dg(subcarpeta) 
            |--> Archivos binarios (.dg) 
   |
   | * demás  códigos en la carpeta principal*

La subcarpeta "__pycache__" se encuentra disponible con el archivo de python en el repositorio.

En la subcarpeta "dg", se almacenan los archivos binarios que contienen valores de perturbación gravimétrica expresados en mGal y el alchivo de texto que genera el codigo (las
columnas X,Y,Z corresponden a longitud, latitud y valor de gravedad, respectivamente). Los archivos binarios contienen información espacial por cuadricula geográfica, por lo cual, proporcionan 
datos gravimétricos de entrada para una región que incluye el sitio de interés, el cual es recortado y extraído utilizando el código adjunto. Es importante que las coordenadas 
establecidas por el usuario se encuentren en el rango del archivo dg. 

Estos archivos están organizados y pueden ser descargados gratuitamente desde la base de datos GGMplus (Global Gravity Model plus) usando el siguiente enlace: https://ddfe.curtin.edu.au/models/GGMplus/data/dg/

Versión de Python utilizada:  Python 3.12 (64-bit)
'''
import matplotlib.pyplot as plt
from data import generateData
import numpy as np
import csv
import os

path_basis = os.getcwd()
print(path_basis)

# target area
minlon1 =  -86.95;
maxlon1 =  -86.71;
minlat1 =  12.52;
maxlat1 =  12.70;

facX = 1.0;
facY = 1.0;
method = 'cubic'


X, Y, Z = generateData("gravity", minlon1, maxlon1, minlat1, maxlat1, facX, facY, method, path_basis)

fig, ax = plt.subplots()
im = ax.imshow(np.rot90(Z.T), extent=[X[0,0], X[0,-1], Y[-1,0], Y[0,0]], origin='lower', aspect='equal', vmin=np.nanmin(Z), vmax=np.nanmax(Z))
im.set_cmap('jet')
ax.set(xlim=[minlon1, maxlon1], ylim=[minlat1, maxlat1], xlabel='Longitude [deg]', ylabel='Latitude [deg]', title='GGMplus Gravity disturbances (mGal)')
fig.colorbar(im)
ax.grid(True)

plt.show()

f = open('telica(prueba1).txt','w')
writer = csv.writer(f,delimiter=' ')
writer.writerow(['X','Y','Z'])

m, n = X.shape

for i in range(m):
    for j in range(n):
        writer.writerow([X[i,j],Y[i,j],Z[i,j]])

f.close()
