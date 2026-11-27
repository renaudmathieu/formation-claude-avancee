---
description: Met à jour HARNAIS.md, la carte du harnais d'Escale (guides, barrières, capteurs, boucle). Utiliser en fin de section, après avoir ajouté un hook, une règle deny, une rule, un skill, un test ou une évaluation, ou quand on demande où en est le harnais.
allowed-tools: Read Edit Bash(uv run python .claude/skills/carte-harnais/scripts/inventaire.py *) Bash(uv run pytest -q tests/test_harnais.py)
---

## Inventaire du dépôt, à l'instant

!`uv run --quiet python .claude/skills/carte-harnais/scripts/inventaire.py`

## Procédure
1. Lire `HARNAIS.md`.
2. Pour chaque pièce « absente de la carte », lire le fichier, puis l'ajouter dans la bonne table :
   - **Guide** : un texte ou un schéma que le modèle lit avant d'agir (prompt, CLAUDE.md, rule, skill, description de tool).
   - **Barrière** : ce qui refuse pendant l'action, quoi que pense le modèle (deny, hook PreToolUse, borne, confirmation).
   - **Capteur** : ce qui observe après l'action et renvoie un signal (test, évaluation, hook PostToolUse ou Stop, journal).
3. Remplir la colonne Nature : `code` si le contrôle est exact et rejouable, `jugement` s'il passe par un modèle ou un humain.
4. Pour chaque chemin « cité mais introuvable », corriger le chemin ou retirer la ligne.
5. Lancer `uv run pytest -q tests/test_harnais.py` et rapporter le résultat exact.
6. Dire en une phrase quelle table est la plus mince, et ce qui la renforcerait.

## Règles
- Un texte lu par le modèle n'est jamais une barrière, même écrit en majuscules.
- Une ligne par pièce, avec la section où elle a été posée. Ne pas réécrire les lignes existantes.
- La boucle n'est pas une pièce : c'est ce qui ajoute des lignes. Y noter les fichiers où l'on écrit ce qu'on a appris.
