# NTIC Solution · L'univers du digital

Ressources de l'entreprise NTIC Solution (Banfora, Burkina Faso · +226 05 58 58 68 · nticsolution.org).

## Contenu

| Dossier | Contenu |
|---|---|
| `dossier/` | Dossier de connaissance de l'entreprise : le PDF d'origine et sa version texte `DOSSIER.md` (à donner à un assistant IA ou à un collaborateur). |
| `video/` | Vidéo de présentation animée `NTIC-Solution-Presentation-16x9.mp4` (1 min 13, 1920×1080, 30 i/s, effets sonores sans voix off ni musique). |
| `video/src/` | Code source de la vidéo : animation (HTML + GSAP), effets sonores synthétisés (Python), scripts de rendu. |

## La vidéo

Huit scènes en motion design : ouverture avec le logo · Qui sommes-nous · Nos services · Développement web et réalisations · Communication digitale · KIBAA · Nos formations · Fin avec les contacts.

Le son est fait uniquement d'effets synthétisés sur mesure (whoosh, impacts, riser, pops, clics, pings, scintillements), calés automatiquement sur les animations.

### Refaire le rendu

Prérequis : Node.js, Playwright avec Chromium, Python 3 avec `numpy` et `scipy`, et `ffmpeg`.

```bash
cd ntic-solution/video/src
npm install                                   # installe GSAP
node render.js "$PWD" "$PWD/silent.mp4" 30    # images -> vidéo muette + cues.json
python3 sfx.py cues.json sfx.wav 73           # fabrique et mixe les effets sonores
ffmpeg -i silent.mp4 -i sfx.wav -c:v copy -c:a aac -b:a 256k -shortest ../NTIC-Solution-Presentation-16x9.mp4
```

Pour modifier un texte ou une scène, éditer `index.html` (chaque scène est une `<section>`). Chaque appel `sfx('nom', temps)` place un effet sonore, donc le son suit automatiquement les changements de timing.
