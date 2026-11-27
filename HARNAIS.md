# La carte du harnais d'Escale

Agent = modèle + harnais. Le modèle est le même pour tout le monde : cette carte dit ce qui l'entoure dans ce dépôt, et où le trouver. Elle se lit de gauche à droite : ce que le modèle lit avant d'agir, ce qui l'arrête pendant, ce qui prouve après.

Elle se met à jour avec `/carte-harnais`. `tests/test_harnais.py` échoue si un chemin cité n'existe plus, ou si un hook, une rule, un skill ou une évaluation du dépôt n'y figure pas.

Nature : `code` quand le contrôle est exact et rejouable, `jugement` quand il passe par un modèle ou un humain.

## Guides : ils orientent, avant l'action

| Pièce | Où | Nature | Section |
| --- | --- | --- | --- |
| Prompt d'extraction, versionné | `prompts/extraction.v2.md` | jugement | 3 |
| Sortie structurée de l'extraction | `escale/extraction.py` | code | 3 |
| Prompt système de l'agent | `escale/assistant.py` | jugement | 4 |
| Descriptions et schémas des tools | `escale/tools/` | jugement | 4 |
| Ce que Claude Code ne peut pas deviner | `CLAUDE.md` | jugement | 5 |
| Rule : appels à l'API | `.claude/rules/api.md` | jugement | 5 |
| Rule : tools de l'agent | `.claude/rules/outils.md` | jugement | 5 |
| Rule : tests | `.claude/rules/tests.md` | jugement | 5 |
| Rule : pages de la politique | `.claude/rules/politique.md` | jugement | 5 |
| Skill `/ajouter-tool` | `.claude/skills/ajouter-tool/SKILL.md` | jugement | 5 |
| Skill `/carte-harnais` | `.claude/skills/carte-harnais/SKILL.md` | jugement | 5 |
| Consignes et descriptions du serveur MCP | `escale/mcp_server.py` | jugement | 6 |
| Contenu des tools balisé `contenu_externe` : une donnée, jamais un ordre | `escale/agent.py` | jugement | 8 |
| Consigne de citation et de refus hors corpus | `escale/rag.py` | jugement | 9 |
| Prompt système de l'agent, versionné et journalisé | `prompts/assistant.v1.md` | jugement | 10 |

## Barrières : elles empêchent, pendant l'action

| Pièce | Où | Nature | Section |
| --- | --- | --- | --- |
| Borne de tours de la boucle | `escale/agent.py` | code | 4 |
| Écriture limitée à `sortie/` | `escale/tools/files.py` | code | 4 |
| Règles deny (secrets, push, reset) | `.claude/settings.json` | code | 5 |
| Hook PreToolUse : commandes destructrices | `.claude/hooks/garde_bash.py` | code | 5 |
| Relecture du plan avant d'agir (mode plan) | le geste, pas un fichier | jugement | 5 |
| Réservation refusée à Claude Code (deny sur le tool MCP `book_hotel`) | `.claude/settings.json` | code | 6 |
| Entrées de `book_hotel` validées par le serveur | `escale/tools/booking.py` | code | 6 |
| Garde du mod sur `book_hotel` : la question, ou le refus s'il n'y a personne | `outils/compteur-escale/hooks/register.tsx` | code | 7 |
| Budget de la tâche en dollars | `escale/agent.py` | code | 8 |
| Confirmation humaine avant un tool marqué `needs_confirmation`, refus par défaut | `escale/toolbox.py` | jugement | 8 |
| Même garde avec l'Agent SDK : hook PreToolUse, `max_turns`, `max_budget_usd` | `escale/agent_sdk.py` | code | 8 |
| Quota par utilisateur | `escale/quota.py` | code | 10 |
| Disjoncteur et message dégradé quand l'API échoue en boucle | `escale/resilience.py` | code | 10 |
| Bornes du mode headless : lecture seule, tours, dollars | `.github/workflows/revue-escale.yml` | code | 10 |

## Capteurs : ils prouvent, après l'action

| Pièce | Où | Nature | Section |
| --- | --- | --- | --- |
| Tests hors ligne, avec un faux client | `tests/` | code | 2 |
| Évaluation du prompt d'extraction | `evals/run.py` | code | 3 |
| Évaluation du choix de tool | `evals/run_tools.py` | code | 4 |
| Hook PostToolUse : ruff sur chaque fichier écrit | `.claude/hooks/lint_apres_edition.py` | code | 5 |
| Hook Stop : pas de conclusion sur des tests rouges | `.claude/hooks/tests-verts.sh` | code | 5 |
| Contrôle de forme des définitions de tools | `.claude/skills/ajouter-tool/scripts/verifier.py` | code | 5 |
| Évaluation du skill `/ajouter-tool` | `.claude/skills/ajouter-tool/evals/` | jugement | 5 |
| Test de cette carte | `tests/test_harnais.py` | code | 5 |
| Coût en contexte des définitions MCP, mesuré | `docs/contexte-mcp.md` | code | 6 |
| Page piégée, pour rejouer l'injection | `docs/page-piegee.md` | jugement | 6 |
| Compteur de tokens et de cache par tour, panneau `/cout` | `outils/compteur-escale/` | code | 7 |
| Tests du mod | `outils/compteur-escale/tests/compteur.test.tsx` | code | 7 |
| Journal des événements de l'agent (tool, arguments, durée, coût) | `tests/test_agent_guards.py` | code | 8 |
| Taux de récupération (recall@k) sur vingt-quatre questions | `evals/run_rag.py` | code | 9 |
| Citations vérifiées contre les passages retrouvés | `tests/test_rag.py` | code | 9 |
| Journal JSON par appel, avec le coût et la version du prompt | `escale/trace.py` | code | 10 |
| Coût par question, agrégé depuis le journal | `scripts/cout_par_question.py` | code | 10 |
| Revue headless de chaque pull request contre CLAUDE.md | `.github/workflows/revue-escale.yml` | jugement | 10 |

## Boucle : une erreur vue deux fois devient une règle

| Où ça s'écrit | Ce qu'on y note | Section |
| --- | --- | --- |
| `NOTES.md` | La règle de routage des modèles, et ce qu'on a mesuré | 1 |
| `CHANGELOG.md` | Chaque version de prompt et son taux de réussite | 3 |
| `HARNAIS.md` | Chaque pièce ajoutée, et pourquoi elle est à cet étage | 5 |
