"""Recherche des chapitres et paragraphes dans une arborescence de PDF.

Le programme suit quatre grandes étapes :
1. trouver les PDF dans le dossier et ses sous-dossiers ;
2. extraire le texte et repérer les titres numérotés ;
3. rechercher les titres qui contiennent les mots-clés donnés ;
4. demander à l'utilisateur quels passages conserver et écrire le résultat.
"""

# os sert à parcourir les dossiers et à construire les chemins des fichiers.
import os
# re permet de reconnaître les titres grâce à une expression régulière.
import re
# sys permet de lire les arguments passés à la commande de lancement.
import sys

# PyMuPDF est la bibliothèque utilisée pour ouvrir les PDF et en extraire le texte.
# Si elle n'est pas installée, on affiche une commande d'installation compréhensible.
try:
    import pymupdf
except ImportError:
    print("Erreur : PyMuPDF n'est pas installé.")
    print("Installe-le avec : python3 -m pip install pymupdf")
    sys.exit(1)


# Cette expression régulière reconnaît une ligne qui commence par un numéro de titre.
# Groupe 1 : le numéro du chapitre ou du paragraphe, par exemple "1" ou "1.1".
# Groupe 2 : le texte du titre qui suit le numéro.
# Le motif accepte un point ou un deux-points après le numéro.
# Il rejette les chiffres romains et les numéros à trois niveaux comme "1.1.1".
MOTIF_TITRE = re.compile(
    r"^\s*(\d+(?:\.\d+)?)(?!\.\d)\s*[:.]?\s+(.+?)\s*$"
)


def chercher_pdfs(dossier):
    """Parcourt récursivement un dossier et renvoie les chemins des PDF."""
    # Cette liste accumule tous les fichiers PDF rencontrés.
    pdfs = []

    try:
        # os.listdir donne les noms des fichiers et dossiers contenus dans le dossier.
        elements = os.listdir(dossier)
    except OSError as erreur:
        # Si un dossier ne peut pas être lu, on signale le problème et on continue.
        print(f"Impossible de lire le dossier {dossier} : {erreur}")
        return pdfs

    for nom in elements:
        # On construit le chemin complet de l'élément examiné.
        chemin = os.path.join(dossier, nom)

        if os.path.isdir(chemin):
            # Appel récursif : on relance cette fonction sur le sous-dossier.
            # extend ajoute à pdfs les PDF trouvés plus profondément dans l'arborescence.
            pdfs.extend(chercher_pdfs(chemin))
        elif os.path.isfile(chemin) and nom.lower().endswith(".pdf"):
            # Si l'élément est un fichier PDF, on mémorise son chemin.
            # lower permet de reconnaître aussi une extension écrite en majuscules (.PDF).
            pdfs.append(chemin)

    # La liste complète des chemins PDF remonte vers l'appelant.
    return pdfs


def lire_pdf(chemin_pdf):
    """Extrait le texte de toutes les pages d'un PDF."""
    # Chaque page donne un morceau de texte ; on les réunira à la fin.
    morceaux = []

    # with ferme automatiquement le document PDF à la fin du bloc.
    with pymupdf.open(chemin_pdf) as document:
        # On parcourt les pages une par une.
        for page in document:
            # get_text extrait le texte de la page ; sort=True demande un ordre de lecture.
            morceaux.append(page.get_text(sort=True))

    # On sépare les pages par un retour à la ligne et on renvoie le texte complet.
    return "\n".join(morceaux)


def extraire_sections(texte_pdf):
    """Renvoie les sections au format [numéro, titre, texte associé]."""
    # Chaque section extraite sera stockée sous la forme [numéro, titre, texte].
    sections = []
    # section_courante représente le titre dont on collecte actuellement le texte.
    section_courante = None
    # Cette liste reçoit les lignes de texte placées après le titre courant.
    lignes_texte = []

    # splitlines découpe le texte complet en lignes pour les analyser une par une.
    for ligne in texte_pdf.splitlines():
        # On vérifie si la ligne commence par un titre numéroté.
        resultat = MOTIF_TITRE.match(ligne)

        if resultat:
            # Un nouveau titre a été trouvé : la section précédente est terminée.
            if section_courante is not None:
                # Les lignes accumulées deviennent le texte associé au titre précédent.
                section_courante[2] = "\n".join(lignes_texte).strip()
                sections.append(section_courante)

            # Les groupes de l'expression régulière fournissent le numéro et le titre.
            numero = resultat.group(1)
            titre = resultat.group(2).strip()
            # On démarre une nouvelle section ; son texte sera rempli ensuite.
            section_courante = [numero, titre, ""]
            lignes_texte = []

        elif section_courante is not None:
            # La ligne n'est pas un titre : elle appartient au texte de la section courante.
            lignes_texte.append(ligne.strip())

    # Après la boucle, il faut aussi enregistrer la dernière section du PDF.
    if section_courante is not None:
        section_courante[2] = "\n".join(lignes_texte).strip()
        sections.append(section_courante)

    return sections


def construire_dictionnaire(dossier_racine):
    """Construit le dictionnaire chemin du PDF -> liste de ses sections."""
    # La clé est le chemin d'un PDF ; la valeur est la liste de ses sections.
    donnees = {}

    # On traite chacun des PDF trouvés par le parcours récursif.
    for chemin_pdf in chercher_pdfs(dossier_racine):
        try:
            texte = lire_pdf(chemin_pdf)
            # On associe au chemin du fichier les sections extraites de son texte.
            donnees[chemin_pdf] = extraire_sections(texte)
        except Exception as erreur:
            # Un PDF illisible ne doit pas empêcher le traitement des autres fichiers.
            print(f"Impossible de traiter {chemin_pdf} : {erreur}")

    return donnees


def rechercher_sections(donnees, mots_cles):
    """Trouve les sections dont le titre contient au moins un mot-clé."""
    # On enlève les espaces superflus et on met les mots-clés en minuscules.
    # Cela rend la recherche insensible aux majuscules et minuscules.
    mots_cles = [mot.strip().lower() for mot in mots_cles if mot.strip()]
    resultats = []

    # On parcourt chaque PDF, puis chacune des sections qu'il contient.
    for chemin_pdf, sections in donnees.items():
        for section in sections:
            numero, titre, texte = section

            # Une section est retenue si au moins un mot-clé se trouve dans son titre.
            if any(mot in titre.lower() for mot in mots_cles):
                # On garde le chemin source avec la section pour pouvoir l'afficher.
                resultats.append((chemin_pdf, section))

    return resultats


def demander_validation(resultats):
    """Présente les sections trouvées et garde celles acceptées."""
    # Cette liste ne contiendra que les sections acceptées par l'utilisateur.
    sections_validees = []

    # Chaque résultat est présenté séparément afin que l'utilisateur puisse choisir.
    for chemin_pdf, section in resultats:
        numero, titre, texte = section

        print("\n" + "-" * 70)
        print(f"Fichier : {chemin_pdf}")
        print(f"Titre : {numero} — {titre}")
        print("Texte associé :")
        print(texte if texte else "(aucun texte associé)")

        # La réponse "o" ou "oui" conserve cette section ; toute autre réponse la rejette.
        reponse = input("Ajouter cette section au résultat ? (o/n) ")
        if reponse.strip().lower() in ("o", "oui"):
            sections_validees.append((chemin_pdf, section))

    return sections_validees


def ecrire_resultat(sections_validees, nom_fichier="resultat.txt"):
    """Écrit les sections validées dans un fichier texte UTF-8."""
    # Le mode "w" crée le fichier ou remplace son contenu s'il existe déjà.
    # UTF-8 permet de conserver correctement les accents.
    with open(nom_fichier, "w", encoding="utf-8") as fichier:
        for chemin_pdf, section in sections_validees:
            numero, titre, texte = section

            # On écrit la source, le titre puis le texte associé.
            fichier.write(f"Source : {chemin_pdf}\n")
            fichier.write(f"{titre}\n")
            if texte:
                fichier.write(texte + "\n")
            fichier.write("\n")


def main():
    # sys.argv contient les éléments de la commande :
    # sys.argv[0] = nom du script ; sys.argv[1] = dossier ; le reste = mots-clés.
    if len(sys.argv) < 3:
        print("Utilisation : python3 projet_Omar.py dossier mot-clef1 [mot-clef2 ...]")
        return

    dossier_racine = sys.argv[1]
    mots_cles = sys.argv[2:]

    # On arrête le programme si le dossier indiqué n'existe pas.
    if not os.path.isdir(dossier_racine):
        print(f"Erreur : le dossier '{dossier_racine}' n'existe pas.")
        return

    # Étape 1 et 2 : lire tous les PDF et construire le dictionnaire de sections.
    donnees = construire_dictionnaire(dossier_racine)

    if not donnees:
        print("Aucun PDF n'a pu être lu dans ce dossier.")
        return

    # Étape 3 : chercher dans les titres ceux qui contiennent les mots-clés.
    resultats = rechercher_sections(donnees, mots_cles)

    if not resultats:
        print("Aucun titre ne contient les mots-clés indiqués.")
        return

    # Étape 4 : demander les choix de l'utilisateur puis créer le fichier résultat.
    sections_validees = demander_validation(resultats)
    ecrire_resultat(sections_validees)

    print("\nLe fichier resultat.txt a été créé.")


# Ce test évite d'exécuter main() si le fichier est importé comme module dans un autre script.
# Quand on lance directement ce fichier avec Python, main() démarre le programme.
if __name__ == "__main__":
    main()
