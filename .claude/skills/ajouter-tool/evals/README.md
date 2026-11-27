# Évaluer le skill /ajouter-tool

Deux questions, deux mesures.

1. **Se déclenche-t-il ?** Les cas `declenchement-*` posent la demande avec des mots différents.
   Le grader `skill.md` (type `tool_used`) réussit si Claude a chargé le skill.
2. **Change-t-il le résultat ?** Le grader `plan.md` (type `llm`) note le plan produit.
   La commande compare un bras avec le skill et un bras sans : c'est l'écart qui compte.

```bash
claude plugin eval .claude/skills/ajouter-tool --runs 3 --max-cost-usd 2
```

Chaque exécution est un vrai appel au modèle, sur votre compte : la lancer se décide.
Les cas ne donnent à Claude que des outils de lecture : rien n'est écrit dans le dépôt.
