from contextlib import ExitStack
from datetime import datetime
import csv


class BatchProcessor:
    def __init__(self, chemin_csv, chemin_log='journal.log'):
        self.chemin_csv = chemin_csv
        self.chemin_log = chemin_log
        self._stack = None

    def _journaliser(self, message):
        try:
            self.log.write(f'[{datetime.now()}] {message}\n')
            self.log.flush()
        except OSError as erreur:
            raise OSError('Écriture du journal impossible.') from erreur

    def __enter__(self):
        if self._stack is not None:
            raise RuntimeError('Traitement déjà ouvert.')
        stack = ExitStack()
        try:
            try:
                self.log = stack.enter_context(open(self.chemin_log, 'a', encoding='utf-8'))
            except OSError as erreur:
                raise OSError('Ouverture du journal impossible.') from erreur
            self._journaliser('Début du traitement')
            try:
                self.entree = stack.enter_context(open(self.chemin_csv, encoding='utf-8', newline=''))
            except OSError as erreur:
                raise OSError('Ouverture du CSV impossible.') from erreur
            self.lecteur = csv.reader(self.entree, strict=True)
        except BaseException as erreur:
            try:
                if hasattr(self, 'log') and not self.log.closed:
                    self._journaliser(f'Échec à l’ouverture : {erreur}')
            finally:
                stack.close()
            raise
        self._stack = stack
        return self

    def traiter(self, fonction=None):
        if self._stack is None:
            raise RuntimeError('Utiliser BatchProcessor dans un bloc with.')
        if fonction is None:
            fonction = lambda ligne: print('Opération :', ' '.join(ligne))
        try:
            for ligne in self.lecteur:
                if ligne:
                    fonction(ligne)
        except (OSError, UnicodeError, csv.Error) as erreur:
            raise RuntimeError('Erreur de lecture ou de traitement du CSV.') from erreur

    def __exit__(self, exc_type, exc_val, exc_tb):
        try:
            self._journaliser('Fin du traitement' if exc_type is None else f'Échec du traitement : {exc_val}')
        finally:
            try:
                self._stack.close()
            finally:
                self._stack = None
        return False
