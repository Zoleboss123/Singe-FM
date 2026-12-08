#!/usr/bin/env python3
"""Télécharge la playlist GitHub et envoie un flux continu vers Caster.fm via FFmpeg."""
import json
import os
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path
from urllib.parse import urlparse

HERE = Path(__file__).resolve().parent
CONFIG_PATH = HERE / "config.json"


def fail(message):
    print(f"\nERREUR : {message}")
    input("Appuie sur Entrée pour fermer…")
    raise SystemExit(1)


def read_json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        fail(f"Impossible de lire {path.name} : {exc}")


def download(url, destination):
    destination.parent.mkdir(parents=True, exist_ok=True)
    request = urllib.request.Request(url, headers={"User-Agent": "SingeFM-Broadcaster/1.0"})
    try:
        with urllib.request.urlopen(request, timeout=45) as response, destination.open("wb") as out:
            shutil.copyfileobj(response, out)
    except Exception as exc:
        fail(f"Téléchargement impossible : {url}\n{exc}")


def main():
    if not CONFIG_PATH.exists():
        fail("Fichier config.json absent. Copie config.example.json en config.json puis renseigne tes identifiants Caster.fm.")
    cfg = read_json(CONFIG_PATH)
    required = ["github_playlist_url", "caster_host", "caster_port", "caster_mount", "caster_password"]
    missing = [key for key in required if not cfg.get(key) or "FOURNI" in str(cfg.get(key)) or "TON-COMPTE" in str(cfg.get(key))]
    if missing:
        fail("Champs à configurer : " + ", ".join(missing))

    ffmpeg = str(cfg.get("ffmpeg_path", "ffmpeg.exe"))
    if not Path(ffmpeg).exists() and shutil.which(ffmpeg) is None:
        fail("FFmpeg introuvable. Télécharge une version Windows portable, extrais ffmpeg.exe et place-le dans le dossier broadcaster, ou indique son chemin dans config.json.")

    cache = HERE / cfg.get("cache_directory", "cache")
    playlist_path = cache / "playlist.json"
    print("Récupération de la playlist GitHub…")
    download(cfg["github_playlist_url"], playlist_path)
    playlist = read_json(playlist_path)
    tracks = playlist.get("tracks", [])
    if not tracks:
        fail("La playlist ne contient aucun morceau.")

    concat_path = cache / "ffmpeg-list.txt"
    concat_lines = []
    for index, track in enumerate(tracks, 1):
        rel = track.get("file", "")
        if not rel:
            fail(f"Le morceau {index} n'a pas de champ 'file'.")
        if rel.startswith(("http://", "https://")):
            url = rel
            filename = Path(urlparse(url).path).name or f"track-{index}.mp3"
        else:
            base = cfg["github_playlist_url"].rsplit("/", 1)[0]
            url = base + "/" + rel.lstrip("/")
            filename = Path(rel).name
        local = cache / f"{index:03d}-{filename}"
        print(f"[{index}/{len(tracks)}] {track.get('title', filename)}")
        download(url, local)
        escaped = str(local.resolve()).replace("\\", "/").replace("'", "'\\''")
        concat_lines.append(f"file '{escaped}'")
    concat_path.write_text("\n".join(concat_lines) + "\n", encoding="utf-8")

    host = str(cfg["caster_host"]).strip()
    port = int(cfg["caster_port"])
    mount = "/" + str(cfg["caster_mount"]).strip().lstrip("/")
    username = str(cfg.get("caster_username", "source"))
    password = str(cfg["caster_password"])
    # Encode credentials for URL safety without exposing them in the printed command.
    from urllib.parse import quote
    output_url = f"icecast://{quote(username, safe='')}:{quote(password, safe='')}@{host}:{port}{mount}"
    bitrate = int(cfg.get("bitrate_kbps", 96))
    if bitrate > 96:
        fail("Le plan Caster.fm gratuit est limité à 96 Kbps. Mets bitrate_kbps à 96 ou moins.")

    command = [ffmpeg, "-hide_banner", "-loglevel", "warning", "-re", "-stream_loop", "-1", "-f", "concat", "-safe", "0", "-i", str(concat_path), "-vn", "-c:a", "libmp3lame", "-b:a", f"{bitrate}k", "-ar", "44100", "-content_type", "audio/mpeg", "-ice_name", "Singe FM", "-f", "mp3", output_url]
    print("\nConnexion à Caster.fm…")
    print("La fenêtre doit rester ouverte pendant la diffusion. Ctrl+C pour arrêter.\n")
    try:
        subprocess.run(command, check=False)
    except KeyboardInterrupt:
        print("\nDiffusion arrêtée.")
    except FileNotFoundError:
        fail("FFmpeg est introuvable. Vérifie ffmpeg_path dans config.json.")


if __name__ == "__main__":
    main()
