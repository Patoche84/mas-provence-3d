# Mas Provence — Vue 3D du rez-de-chaussée (planche n° 132)

Reconstruction 3D du plan de rez-de-chaussée « Mas Provence » (LACOMBE, Pernes-les-Fontaines),
à partir des tracés vectoriels du PDF (échelle 1/75, planche 132 - Plan de Rez-de-Chaussée).

## Contenu

- `index.html` — **vue 3D interactive autonome** (Three.js chargé depuis CDN, connexion internet requise) :
  murs extrudés (HSP 2,60 m), ouvertures (portes, fenêtres, porte-fenêtres), sols colorés par pièce
  avec étiquettes et surfaces, terrasse 53,1 m², porche, garage, haies, toiture tuile canal
  affichable/masquable, vues prédéfinies (perspective, aérienne, intérieur).
  Ouvrir le fichier dans un navigateur (double-clic suffit).
- `apercu_perspective.png` — aperçu perspective (toiture retirée)
- `apercu_aerienne.png` — aperçu aérienne (toiture visible)
- `geometry.py`, `build_data.py`, `render.py`, `build.sh` — chaîne de génération
  (extraction vectorielle → `plan_data.json` → HTML + rendus PNG)

## Surfaces (plan d'origine)

RdC habitable 115,60 m² : salon 23,7 · repas 18,9 · bureau 18,5 · cuisine 17,7 · chambre 1 13,3 ·
salle d'eau 5,4 · buanderie 5,4 · dressing 4,7 · hall 3,5 · vestiaire 2,8 · WC 1,7 · porche 5,0 ·
garage 46,2 · terrasse 53,1. Total dossier 202,20 m².

## Export Microsoft Visio

- `mas-provence-rdc.vsdx` — plan du rez-de-chaussée en fichier Visio **éditable** (page A3 paysage,
  échelle 1:75) : chaque pièce, mur, fenêtre et la terrasse sont des formes indépendantes que l'on
  peut déplacer, redimensionner et annoter ; les étiquettes portent les surfaces du plan d'origine.
- `generate_visio.py` — régénère le .vsdx depuis `plan_data.json` (`python3 generate_visio.py`).

## Limites

Reconstruction manuelle des cloisons d'après les tracés et cotations du plan : position des portes
intérieures et quelques rattachements de cloisons sont approximatifs ; les surfaces officielles du
plan sont affichées sur les étiquettes.
