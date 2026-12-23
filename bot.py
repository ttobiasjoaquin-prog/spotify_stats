import json
import os
import time
from datetime import datetime, timezone
import pyotp
import requests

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

DOMINIO = "spotify.com"
URL_OPEN = "https://open." + DOMINIO + "/"
URL_TOKEN = "https://open." + DOMINIO + "/api/token"
URL_API = "https://api-partner." + DOMINIO + "/pathfinder/v1/query"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "App-Platform": "WebPlayer",
    "Cookie": f"sp_dc={os.environ['SPOTIFY_SP_DC']}",
}

def obtener_token():
    # Secreto TOTP v61 actual de Spotify Web Player
    secreto_bytes = bytes([v ^ ((i % 33) + 9) for i, v in enumerate([
        44, 55, 47, 42, 70, 40, 34, 114, 76, 74, 50, 111, 120, 97, 75, 76, 94, 102, 43, 69, 49, 120, 118, 80, 64, 78
    ])])
    import base64
    secreto_b32 = base64.b32encode(secreto_bytes).decode("utf-8")
    totp = pyotp.TOTP(secreto_b32, digits=6, interval=30)

    server_time = requests.get("https://open." + DOMINIO + "/api/server-time", headers=HEADERS, timeout=15).json()["serverTime"]
    codigo = totp.at(server_time)

    params = {
        "reason": "transport",
        "productType": "web-player",
        "totp": codigo,
        "totpServer": codigo,
        "totpVer": "61",
    }
    r = requests.get(URL_TOKEN, headers=HEADERS, params=params, timeout=20)
    data = r.json()
    if "accessToken" in data:
        return data["accessToken"]
    raise RuntimeError(f"Respuesta token: {data}")

def obtener_album(album_id, token):
    params = {
        "operationName": "getAlbum",
        "variables": json.dumps({
            "uri": f"spotify:album:{album_id}",
            "locale": "",
            "offset": 0,
            "limit": 100
        }),
        "extensions": json.dumps({
            "persistedQuery": {
                "version": 1,
                "sha256Hash": "46ae954ef2d2fe7732b4b2b4022157b2e18b7ea84f70591ceb164e4de1b5d5d3"
            }
        })
    }
    h = {**HEADERS, "Authorization": f"Bearer {token}"}
    r = requests.get(URL_API, headers=h, params=params, timeout=20)
    return r.json()

token = obtener_token()
fecha_hoy = datetime.now(timezone.utc).strftime("%Y-%m-%d")

try:
    with open("streams.json", "r", encoding="utf-8") as f:
        historial = json.load(f)
except FileNotFoundError:
    historial = {}

resultado_hoy = {}

for album_id in IDS_ALBUMES:
    try:
        data = obtener_album(album_id, token)
        album_data = data["data"]["albumUnion"]
        nombre_album = album_data["name"]
        canciones = {}

        for item in album_data["tracks"]["items"]:
            track = item["track"]
            titulo = track["name"]
            streams = int(track.get("playcount", 0))
            canciones[titulo] = streams

        resultado_hoy[nombre_album] = {
            "url": URL_OPEN + "album/" + album_id,
            "tracks": canciones
        }
        print(f"Extraído: {nombre_album} ({len(canciones)} canciones)")
        time.sleep(1.2)
    except Exception as e:
        print(f"Error con {album_id}: {e}")

historial[fecha_hoy] = resultado_hoy

with open("streams.json", "w", encoding="utf-8") as f:
    json.dump(historial, f, indent=2, ensure_ascii=False)
