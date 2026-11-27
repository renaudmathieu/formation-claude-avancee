---
paths:
  - "escale/llm.py"
  - "escale/agent.py"
  - "escale/chat.py"
---

# Appels à la Messages API (à vérifier, pas à deviner)

- L'API ne garde aucun état : chaque appel renvoie tout l'historique.
- On ajoute `response.content` entier à l'historique, blocs de thinking compris.
- `stop_reason` pilote la boucle : `tool_use`, `pause_turn`, `end_turn`, `max_tokens`, `refusal`.
- Claude ne connaît pas la date : elle est donnée dans le prompt système.
- Tous les `tool_result` d'une réponse repartent dans un seul message utilisateur.
- On lit le texte avec `text_of`, jamais avec `content[0].text`.
