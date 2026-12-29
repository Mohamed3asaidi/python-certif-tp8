import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from ressources import TempFileWriter, temp_file, traiter_connexion
from batch_processor import BatchProcessor


class TestContexte(unittest.TestCase):
    def test_temporaire(self):
        for gestionnaire in (TempFileWriter(), temp_file()):
            with self.assertRaises(RuntimeError):
                with gestionnaire as fichier:
                    chemin = Path(fichier.name)
                    fichier.write('test')
                    raise RuntimeError('test')
            self.assertTrue(fichier.closed)
            self.assertFalse(chemin.exists())

    def test_connexions(self):
        with TemporaryDirectory() as dossier:
            with self.assertRaises(RuntimeError):
                traiter_connexion(['X', 'Y'], Path(dossier) / 'log.txt', True)

    def test_batch(self):
        with TemporaryDirectory() as dossier:
            entree, journal = Path(dossier) / 'in.csv', Path(dossier) / 'journal.log'
            entree.write_text('ajout,1\najout,2\n', encoding='utf-8')
            batch = BatchProcessor(entree, journal)
            lignes = []
            with batch:
                batch.traiter(lignes.append)
            self.assertEqual(len(lignes), 2)
            self.assertTrue(batch.entree.closed and batch.log.closed)
            self.assertIn('Fin du traitement', journal.read_text(encoding='utf-8'))

    def test_erreur_traitement(self):
        with TemporaryDirectory() as dossier:
            entree, journal = Path(dossier) / 'in.csv', Path(dossier) / 'journal.log'
            entree.write_text('test\n', encoding='utf-8')
            batch = BatchProcessor(entree, journal)
            def echouer(ligne):
                raise RuntimeError('test')
            with self.assertRaises(RuntimeError):
                with batch:
                    batch.traiter(echouer)
            self.assertTrue(batch.entree.closed and batch.log.closed)
            self.assertIn('Échec', journal.read_text(encoding='utf-8'))

    def test_fichier_absent(self):
        with TemporaryDirectory() as dossier:
            batch = BatchProcessor(Path(dossier) / 'absent.csv', Path(dossier) / 'log')
            with self.assertRaises(OSError):
                with batch:
                    pass
            self.assertTrue(batch.log.closed)


if __name__ == '__main__':
    unittest.main()
