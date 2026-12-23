import json
import os
import time
from datetime import datetime, timezone
from spotapi import PublicAlbum, Config, Logger

IDS_ALBUMES = [
    # --- OLIVIA RODRIGO ---
    "6s84u2TUpR3wdUv4NgKA2j",  # SOUR
    "1xJHno7SmdVtZAtXbdbDZp",  # GUTS (spilled)
    "3WZZF72ihlKPZBS4zSsNHl",  # you seem pretty sad for a girl so in love

    # --- BILLIE EILISH ---
    "7fRrTyKvE4Skh93v97gtcU",  # dont smile at me (EP)
    "0S0KGZnfBGSIssfF54WSJh",  # WHEN WE ALL FALL ASLEEP, WHERE DO WE GO?
    "0JGOiO34nwfUdDrD612dOp",  # Happier Than Ever
    "7aJuG4TFXa2hmE4z1yxc3n",  # HIT ME HARD AND SOFT

    # --- SABRINA CARPENTER ---
    "2g4aJTa5ejGpp0O0GKzWAQ",  # emails i can't send fwd:
    "3iPSVi54hsacKKl1xIR2eH",  # Short n' Sweet
    "1aqg30bNvLSWgShZgX4oop",  # Man's Best Friend
    "5MLcU3cT4hB4VvcoaIWqzj",  # fruitcake (EP de Navidad)

    # --- ARIANA GRANDE ---
    "3euz4vS7ezKGnNSwgyvKcd",  # Positions
    "5EYKrEDnKhhcNxGedaRQeK",  # eternal sunshine

    # --- SENCILLOS DE OLIVIA RODRIGO ---
    "50o3Wm98DQENFLiiX3zd5B",  # take me home (4 christmas)
    "1q9LM9xC5ebSY216u31FOx",  # expectations (feat. Chappell Roan)
    "4Eaos5gWjHqi2OlQv13OJ0",  # cigarette smoke (live from The Unraveled Tour)
]

cfg = Config(logger=Logger())
album_client = PublicAlbum(cfg=cfg)
album_client.base.client.cookies["sp_dc"] = os.environ["SPOTIFY_SP_DC"]

fecha_hoy = datetime.now(timezone.utc).strftime("%Y-%m-%d")

try:
    with open("streams.json", "r", encoding="utf-8") as f:
        historial = json.load(f)
except FileNotFoundError:
    historial = {}

resultado_hoy = {}

for album_id in IDS_ALBUMES:
    try:
        data = album_client.get_album_info(album_id)
        album_data = data["data"]["albumUnion"]
        nombre_album = album_data["name"]
        canciones = {}

        for item in album_data["tracks"]["items"]:
            track = item["track"]
            titulo = track["name"]
            streams = int(track.get("playcount", 0))
            canciones[titulo] = streams

        resultado_hoy[nombre_album] = {
            "url": "https://open." + "https://spotify.com" + album_id,
            "tracks": canciones
        }
        print(f"Extraído: {nombre_album} ({len(canciones)} canciones)")
        time.sleep(1.2)
    except Exception as e:
        print(f"Error con {album_id}: {e}")

historial[fecha_hoy] = resultado_hoy

with open("streams.json", "w", encoding="utf-8") as f:
    json.dump(historial, f, indent=2, ensure_ascii=False)
