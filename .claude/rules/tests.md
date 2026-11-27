---
paths:
  - "tests/**/*.py"
---

# Tests

- Les tests utilisent `tests/fakes.py` : jamais d'appel réseau ni de clé dans un test.
- Le nom d'un test dit le comportement attendu, en anglais : `test_wrong_amount_is_a_failure`.
- Chaque règle métier et chaque limite (chemin refusé, borne de tours) a son test.
