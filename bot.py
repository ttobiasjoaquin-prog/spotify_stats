import json
import time
from datetime import datetime, timezone
from spotify_scraper import SpotifyClient

#Lista con todos los álbumes, EPs y sencillos a rastrear
ALBUMES = [
# --- OLIVIA RODRIGO ---
"https://open.spotify.com/album/6s84u2TUpR3wdUv4NgKA2j" , # SOUR
"https://open.spotify.com/album/1xJHno7SmdVtZAtXbdbDZp" , # GUTS (spilled)
"https://open.spotify.com/album/3WZZF72ihlKPZBS4zSsNHl" , # you seem pretty sad for a girl so in love

# --- BILLIE EILISH ---
"https://open.spotify.com/album/7fRrTyKvE4Skh93v97gtcU", # dont smile at me (EP)
"https://open.spotify.com/album/0S0KGZnfBGSIssfF54WSJh", # WHEN WE ALL FALL ASLEEP, WHERE DO WE GO?
"https://open.spotify.com/album/0JGOiO34nwfUdDrD612dOp", # Happier Than Ever
"https://open.spotify.com/album/7aJuG4TFXa2hmE4z1yxc3n", # HIT ME HARD AND SOFT

# --- SABRINA CARPENTER ---
"https://open.spotify.com/album/2g4aJTa5ejGpp0O0GKzWAQ", # emails i can't send fwd:
"https://open.spotify.com/album/3iPSVi54hsacKKl1xIR2eH", # Short n' Sweet
"https://open.spotify.com/album/1aqg30bNvLSWgShZgX4oop", # Man's Best Friend
"https://open.spotify.com/album/5MLcU3cT4hB4VvcoaIWqzj", # fruitcake (EP de Navidad)

# --- ARIANA GRANDE ---
"https://open.spotify.com/album/5EYKrEDnKhhcNxGedaRQeK", # eternal sunshine

# --- SENCILLOS DE OLIVIA RODRIGO ---
"https://open.spotify.com/album/50o3Wm98DQENFLiiX3zd5B", # take me home (4 christmas)
"https://open.spotify.com/album/1q9LM9xC5ebSY216u31FOx", # expectations (feat. Chappell Roan)
"https://open.spotify.com/album/4Eaos5gWjHqi2OlQv13OJ0", # cigarette smoke (live from The Unraveled Tour)
]

client = SpotifyClient()
fecha_hoy = datetime.now(timezone.utc).strftime("%Y-%m-%d")

#Cargar datos anteriores si existen para mantener historial
try:
with open("streams.json", "r", encoding="utf-8") as f:
historial = json.load(f)
except FileNotFoundError:
historial = {}

resultado_hoy = {
"fecha": fecha_hoy,
"albumes": {}
}

for url in ALBUMES:
try:
info = client.get_album_info(url)
nombre_album = info.get("name", url)
canciones = {}

for track in info.get("tracks", []):
titulo = track.get("name")
streams = track.get("playcount", 0)
canciones[titulo] = streams

resultado_hoy["albumes"][nombre_album] = {
"url": url,
"tracks": canciones
}
print(f"Extraído: {nombre_album}")
time.sleep(1.5) # Pausa breve para evitar bloqueos por exceso de consultas
except Exception as e:
print(f"Error con {url}: {e}")

historial[fecha_hoy] = resultado_hoy["albumes"]

with open("streams.json", "w", encoding="utf-8") as f:
json.dump(historial, f, indent=2, ensure_ascii=False)

client.close()

