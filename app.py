from pathlib import Path

import streamlit as st
from streamlit_folium import st_folium
import pandas as pd
import folium
import numpy as np
from math import radians, cos, sin, asin, sqrt

st.title('GPS- data-analyysi')

df = pd.read_csv('./Data/Location.csv')

#Rajoitetaan epätarkka data pois
df = df[df['Horizontal Accuracy (m)'] < 6]
df = df.reset_index(drop=True)


# Haversine-funktion määritys
def haversine(lon1, lat1, lon2, lat2):
    lon1, lat1, lon2, lat2 = map(radians, [lon1, lat1, lon2, lat2])

    dlon = lon2 - lon1
    dlat = lat2 - lat1 

    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    c = 2 * asin(sqrt(a))
    r = 6371 
    return c * r

#Lasketaan kuljettu matka Haversine-kaavalla
df['distance'] = np.zeros(len(df))
#Lasketaan havaintopisteiden välimatkat for-loopilla
for i in range(len(df) - 1):
    lon_1 = df["Longitude (°)"][i]
    lon_2 = df["Longitude (°)"][i+1]
    lat_1 = df["Latitude (°)"][i]
    lat_2 = df["Latitude (°)"][i+1]
    df.loc[i+1, 'distance'] = haversine(lon_1, lat_1, lon_2, lat_2) # Peräkkäisten pisteiden välimatka kilometreinä
#Lasketaan kokonaismatka
df['total_distance'] = df['distance'].cumsum()


#Lasketaan nopeus (m/s)
df['dt'] = df['Time (s)'].diff()
df['speed'] = (df['distance'] * 1000) / df['dt']
df['speed'] = df['speed'].fillna(0)


#Tehdään kuvaaja Streamlitillä
st.line_chart(df,x = 'Time (s)', y = 'total_distance', x_label = 'Aika (s)', y_label = 'Kokonaismatka (km)')

#Tehdään kuvaaja matplotlibillä
# Rajoitetaan aluksi nopeus 5 m/s:iin, jotta saadaan tarkempi kuvaaja
df_plot = df[df['speed'] <= 0.05]

import matplotlib.pyplot as plt
fig, ax = plt.subplots(figsize=(10, 6))
plt.plot(df['Time (s)'], df['speed'], color='blue', linewidth=2)
plt.xlabel('Aika (s)')
plt.ylabel('Nopeus (m/s)')
st.pyplot(fig)

#Tehdään kartta
lat1 = df["Latitude (°)"].mean()
lon1 = df["Longitude (°)"].mean() 
my_map = folium.Map(location=[lat1, lon1], zoom_start=15) #Määritellään keskipiste ja zoomaus kartalle
folium.PolyLine(df[["Latitude (°)", "Longitude (°)"]], color="#ff1493", weight=3.5, opacity=1).add_to(my_map)

st_map = st_folium(my_map, width=1100, height=600)


