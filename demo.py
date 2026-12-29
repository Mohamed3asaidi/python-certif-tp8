from ressources import TempFileWriter, temp_file, ouvrir_fichiers, traiter_connexion
from batch_processor import BatchProcessor
from tempfile import TemporaryDirectory
from os.path import join

if __name__ == '__main__':
    with TemporaryDirectory() as dossier:
        with TempFileWriter() as fichier:
            fichier.write('Contenu temporaire\n')
        with temp_file() as fichier:
            fichier.write('Autre test\n')
        with ouvrir_fichiers([join(dossier, nom) for nom in ['a.txt', 'b.txt', 'c.txt']]) as fichiers:
            for fichier in fichiers:
                fichier.write('test\n')
        traiter_connexion(['Serveur X', 'Base Y'], join(dossier, 'connexion.log'))
        try:
            traiter_connexion(['Base Y'], join(dossier, 'connexion.log'), True)
        except RuntimeError as erreur:
            print(erreur)
        with BatchProcessor('operations.csv', join(dossier, 'journal.log')) as batch:
            batch.traiter()
