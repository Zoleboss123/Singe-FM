# Singe FM — Hybrid v1

Site statique noir/orange + régie Windows Python/FFmpeg + diffusion Caster.fm (Icecast).

## Architecture

- GitHub : code, `playlist.json` et fichiers MP3.
- Render Static Site : héberge uniquement le site web.
- PC Windows : télécharge les MP3 du dépôt et envoie un flux continu à Caster.fm.
- Caster.fm : distribue le même flux live à tous les auditeurs.

Le PC doit rester allumé et connecté à Internet pendant la diffusion. Cette version ne fournit pas d'AutoDJ cloud autonome.

## 1. Préparer les MP3

1. Place tes fichiers MP3 dans `music/`.
2. Modifie `playlist.json` : chaque entrée doit avoir un titre, un artiste et un chemin de fichier valide.
3. N'ajoute pas de fichier dépassant 100 Mo au dépôt GitHub. Pour une bibliothèque importante, utilise Git LFS ou un stockage audio dédié.
4. Ne diffuse que des morceaux dont tu détiens les droits ou dont la licence autorise explicitement la diffusion radio publique. Vérifie les obligations applicables en France avec un adulte responsable.

Exemple :

```json
{
  "station": "Singe FM",
  "bitrate_kbps": 96,
  "tracks": [
    {"title":"Mon morceau", "artist":"Mon groupe", "file":"music/mon-morceau.mp3"}
  ]
}
```

Les chemins sont relatifs au dépôt GitHub. Les noms de fichiers doivent correspondre exactement (majuscules/minuscules comprises).

## 2. Déployer le site sur GitHub et Render

1. Crée un dépôt GitHub nommé `Singe-FM` et envoie le contenu de ce dossier.
2. Dans Render, crée un **Static Site** relié à ce dépôt.
3. Build Command : laisse vide.
4. Publish Directory : `.`
5. Déploie.
6. Dans `config.js`, remplace `streamUrl` par le lien public HTTPS du flux Caster.fm, puis pousse la modification sur GitHub.

Le site ne télécharge pas les MP3 : le navigateur lit le flux commun de Caster.fm.

## 3. Préparer Caster.fm

Crée ta station sur Caster.fm et ouvre son tableau de bord. Dans les informations du serveur de diffusion, récupère exactement :

- serveur / host ;
- port de diffusion ;
- mount-point ;
- mot de passe de diffusion (source/broadcast) ;
- URL publique d'écoute HTTPS.

Le nom d'utilisateur Icecast est généralement `source`, mais utilise les valeurs affichées dans ton tableau de bord. Le mount-point commence par `/`.

Le forfait Free Cloud annonce jusqu'à 96 Kbps. Le forfait gratuit ne fournit pas l'AutoDJ : une source logicielle doit envoyer le son au serveur.

## 4. Préparer la régie Windows sans droits administrateur

1. Python 3 doit être disponible dans ton compte Windows (`py -3 --version`). Aucune bibliothèque Python externe n'est nécessaire.
2. Télécharge une archive Windows portable de FFmpeg depuis le site officiel FFmpeg ou un distributeur reconnu, extrais-la sans lancer d'installateur, puis place `ffmpeg.exe` dans `broadcaster/`.
3. Copie `broadcaster/config.example.json` vers `broadcaster/config.json`.
4. Renseigne le lien raw GitHub de `playlist.json` et les identifiants de diffusion Caster.fm. Ne publie jamais `config.json`.
5. Double-clique sur `broadcaster/start-radio.bat`.

Exemple d'URL raw de playlist :
`https://raw.githubusercontent.com/TON-COMPTE/Singe-FM/main/playlist.json`

## 5. Limites de cette première version

- Le flux est commun et synchronisé au niveau du serveur : tous les auditeurs écoutent la même émission en direct, avec un décalage réseau normal.
- La liste est lue en boucle dans l'ordre. Pour modifier la playlist, modifie GitHub puis relance la régie afin de re-télécharger les fichiers.
- Le titre du morceau en cours n'est pas encore envoyé dynamiquement au lecteur du site ; le lecteur affiche « Flux radio en direct ».
- Si le PC s'éteint, perd Internet ou ferme la fenêtre, la diffusion s'arrête.
- Le code ne stocke aucun mot de passe dans le dépôt ; les identifiants Caster.fm restent dans `broadcaster/config.json`.

## Dépannage

- `FFmpeg introuvable` : vérifie que `ffmpeg.exe` est dans le dossier `broadcaster`.
- `401 Unauthorized` : vérifie le mot de passe source, l'hôte, le port et le mount-point.
- Le site ne joue rien : vérifie que l'URL de flux publique dans `config.js` est une URL HTTPS d'écoute, et non l'adresse de connexion source.
- Morceau introuvable : vérifie le chemin dans `playlist.json` et que le fichier est bien poussé sur GitHub.
