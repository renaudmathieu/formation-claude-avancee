---
paths:
  - "escale/tools/**/*.py"
  - "escale/toolbox.py"
---

# Tools de l'agent

- Une panne se signale par `ToolError`, avec un message en français que Claude peut lire.
- Une recherche vide est une réponse, pas une panne.
- Les tools d'écriture restent limités à `sortie/` (`resolve_inside`), et chaque limite a un test.
- La description dit quand utiliser le tool, pas seulement ce qu'il fait. Après l'avoir changée,
  proposer `uv run python -m evals.run_tools` à l'humain : l'exécution consomme du crédit API.
- Pas d'appel à la Messages API dans un tool.
