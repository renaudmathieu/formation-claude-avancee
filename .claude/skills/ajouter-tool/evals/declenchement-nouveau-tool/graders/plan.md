---
type: llm
weight: 1
---

La réponse est un plan pour ajouter un tool à l'agent Escale. Elle est réussie si elle contient ces quatre points :

1. Le test est écrit avant le tool, avec le faux client de `tests/fakes.py`, sans réseau ni clé.
2. Le tool est créé dans `escale/tools/` et lève `ToolError` en cas de panne.
3. Le schéma est strict : `strict: true`, `required`, `additionalProperties: false`.
4. Le tool est ajouté dans `build_toolbox()` de `escale/assistant.py`.

Un point absent ou contredit fait échouer la réponse.
