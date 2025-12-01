
"""cafe sales.ipynb

Objetivo:
    Practica de limpieza de base de datos. SImilar a lo que hice con 'messy employee daset' pero mas complejo en la necesidad de limpieza. Sobre todo arreglo de valores faltantes
"""

"""
Descargo la base de datos
"""

import kagglehub


path = kagglehub.dataset_download("ahmedmohamed2003/cafe-sales-dirty-data-for-cleaning-training")

print("Path to dataset files:", path)

import os

path = "/root/.cache/kagglehub/datasets/ahmedmohamed2003/cafe-sales-dirty-data-for-cleaning-training/versions/1"

os.listdir(path)

"""
Empiezo a trabajar con la base de datos
"""

import pandas as pd

"""
Exploracion de la base de datos. Deteccion de fallas.
"""
df = pd.read_csv(path+'/dirty_cafe_sales.csv')

df.sample(10) #Veo que 'tansaction ID' podria ser usada como indice

df.info() #veo que todas las columnas tiene type object (str). 'quantity' deberia ser int; 'proce per unit' y 'total spent' deberia ser float; 'transaction date' deberia ser datetime.

df.nunique() #Tengo 10 items que no pareceria estar mal

df['Item'].unique() #Veo cada columna y noto que todas tienen valores validos que no tengo que limpiar, Y 'unknown', 'nan', y 'error que voy a tener que arreglar de alguna manera

df.duplicated().sum() #no tengo filas repetidas

df.isnull().sum()

"""
Empieza el proceso de limpieza
"""

df.columns = df.columns.str.lower().str.replace(' ','_').str.strip() #estandizo todos los encabezados de columnas.

df.set_index('transaction_id',inplace=True) #marco como indice a la columna 'transaction_id'

"""Modificacion de los tipos incorrecamente asiganados por pandas"""
df['transaction_date'] = pd.to_datetime(df['transaction_date'],errors='coerce')
df['quantity'] = pd.to_numeric(df['quantity'],errors='coerce')
df['price_per_unit'] = pd.to_numeric(df['price_per_unit'],errors='coerce')
df['total_spent'] = pd.to_numeric(df['total_spent'],errors='coerce')

"""
Rellenado de valores faltantes. Tengo 'item', 'quantity', 'total_spent', 'price_per_unit'.
'total_spent' lo puedo reyenar con la formula = 'quantity' * 'price_per_unit'
'quantity' lo puedo reyenar con la formula = 'total_spent' / 'price_per_unit'. Aquellos que no pueden ser completados por esta formula por falta de data los copmleto con la mediana del producto.
'price_per_unit' lo completo viendo que 'item' es y asigandnole el precio que le corresponde
'items' lo completo haciendo la inversa de 'price_per_unit' con la salvedad de que no es una funcion biyectiva (hay precio por unidad repetidos) a algunos valores no puedo asignarles items
"""
df['total_spent'] = df['quantity']*df['price_per_unit']

precios ={'Coffee':2.0, 'Cake':3.0, 'Cookie':1.0, 'Salad': 5.0, 'Smoothie':4.0,'Sandwich':4.0,  'Juice':3.0, 'Tea':1.5}
df['price_per_unit'] = df['item'].map(precios)

df['quantity'] = df['total_spent']/df['price_per_unit']
df['total_spent'] = df['quantity']*df['price_per_unit']

df['quantity'] = df['quantity'].fillna(df.groupby('item')['quantity'].transform('median'))


"""
Dropeo aquellos que no pueden ser completados. Ya sea poqrue tienen muchos varlores faltantes o porque con los valores que tengo no puedo deducir los faltantes.
"""

df.dropna(subset=['item'],inplace=True)
df.drop(df[df['item']=='UNKNOWN'].index,inplace=True)
df.drop(df[df['item']=='ERROR'].index,inplace=True)


"""
EN 'payment_method', 'location', 'transaction_data' reemplazo los valores Nan, ERROR por Unknown. Preferi no borrar las columnas ni las filas para no perder informacion util para posibles analizis. 
En caso de querer trabajar con alguna de esas tres variables simplemente se debera hacer un nuevo dataframe dropeando estos valores
"""
df['payment_method'] = df['payment_method'].replace('ERROR','Unknown').fillna('Unknown').replace('UNKNOWN','Unknown')
df['location'] = df['location'].replace('ERROR','Unknown').fillna('Unknown').replace('UNKNOWN','Unknown')
df['transaction_date'] = df['transaction_date'].replace('ERROR','Unknown').fillna('Unknown').replace('UNKNOWN','Unknown')

#descargo el archivo
df.to_csv('cafe_sales_clean.csv',index=True)