from contextlib import contextmanager, ExitStack
from datetime import datetime
import os
import tempfile


class TempFileWriter:
    def __enter__(self):
        self.f = tempfile.NamedTemporaryFile(mode='w+', encoding='utf-8', delete=False)
        self.filepath = self.f.name
        print(f'[{datetime.now()}] Ouverture {self.filepath}')
        return self.f

    def __exit__(self, exc_type, exc_val, exc_tb):
        try:
            self.f.close()
        finally:
            os.unlink(self.filepath)
            print(f'[{datetime.now()}] Fichier temporaire supprimé')
        return False


@contextmanager
def temp_file():
    with TempFileWriter() as fichier:
        yield fichier


@contextmanager
def ouvrir_fichiers(paths):
    with ExitStack() as stack:
        fichiers = [stack.enter_context(open(p, 'w', encoding='utf-8')) for p in paths]
        yield fichiers


class ConnectionManager:
    def __init__(self, service_name):
        self.service_name = service_name
        self.connecte = False

    def __enter__(self):
        self.connecte = True
        print(f'[{datetime.now()}] Connexion à {self.service_name} établie.')
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.connecte = False
        print(f'[{datetime.now()}] Déconnexion de {self.service_name}.')
        if exc_type:
            print(f'Erreur détectée : {exc_type.__name__} — {exc_value}')
        return False


def traiter_connexion(services, chemin_log, simuler_erreur=False):
    with ExitStack() as stack:
        journal = stack.enter_context(open(chemin_log, 'a', encoding='utf-8'))
        connexions = [stack.enter_context(ConnectionManager(service)) for service in services]
        for connexion in connexions:
            journal.write(f'[{datetime.now()}] Tâche sur {connexion.service_name}\n')
        if simuler_erreur:
            raise RuntimeError('Erreur de traitement')
