# TP 8 — Gestion de contexte avancée

- `ressources.py` illustre `__enter__`, `__exit__`, `contextmanager`, `ExitStack` et les connexions simulées.
- `batch_processor.py` lit un CSV, traite ses lignes et journalise le début et la fin, y compris les erreurs.
- `operations.csv` fournit les données de démonstration.
- `test_contexte.py` vérifie les fermetures et la propagation des exceptions.

## VS Code

```powershell
python demo.py
python -m unittest -v
```

Les modules utilisés appartiennent à la bibliothèque standard Python. Le traitement de démonstration est simulé.
