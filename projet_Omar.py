"""Recherche les titres correspondant aux mots-clés dans une arborescence de PDF
et rassemble les textes validés par l'utilisateur dans un fichier résultat.
"""

import os
import re
import sys

# PyMuPDF est nécessaire à l'extraction du texte des PDF.
try:
    import pymupdf
except ImportError:
    print("Erreur : PyMuPDF n'est pas installé.")
    print("Installe-le avec : python3 -m pip install pymupdf")
    sys.exit(1)


# Repérage des titres numérotés de chapitres et de paragraphes.
MOTIF_TITRE = re.compile(
    r"^\s*(\d+(?:\.\d+)?)(?!\.\d)\s*[:.]?\s+(.+?)\s*$"
)


def chercher_pdfs(dossier):
    """Recherche les fichiers PDF dans un dossier et ses sous-dossiers."""
    pdfs = []

    try:
        elements = os.listdir(dossier)
    except OSError as erreur:
        print(f"Impossible de lire le dossier {dossier} : {erreur}")
        return pdfs

    for nom in elements:
        chemin = os.path.join(dossier, nom)

        if os.path.isdir(chemin):
            pdfs.extend(chercher_pdfs(chemin))
        elif os.path.isfile(chemin) and nom.lower().endswith(".pdf"):
            pdfs.append(chemin)

    return pdfs


def lire_pdf(chemin_pdf):
    """Récupère le contenu textuel d'un fichier PDF."""
    morceaux = []

    with pymupdf.open(chemin_pdf) as document:
        for page in document:
            morceaux.append(page.get_text(sort=True))

    return "\n".join(morceaux)


def extraire_sections(texte_pdf):
    """Identifie les titres numérotés et leurs textes associés."""
    sections = []
    section_courante = None
    lignes_texte = []

    for ligne in texte_pdf.splitlines():
        resultat = MOTIF_TITRE.match(ligne)

        if resultat:
            if section_courante is not None:
                section_courante[2] = "\n".join(lignes_texte).strip()
                sections.append(section_courante)

            numero = resultat.group(1)
            titre = resultat.group(2).strip()
            section_courante = [numero, titre, ""]
            lignes_texte = []

        elif section_courante is not None:
            lignes_texte.append(ligne.strip())

    if section_courante is not None:
        section_courante[2] = "\n".join(lignes_texte).strip()
        sections.append(section_courante)

    return sections


def construire_dictionnaire(dossier_racine):
    """Classe les sections extraites en fonction de leur fichier PDF."""
    donnees = {}

    for chemin_pdf in chercher_pdfs(dossier_racine):
        try:
            texte = lire_pdf(chemin_pdf)
            donnees[chemin_pdf] = extraire_sections(texte)
        except Exception as erreur:
            print(f"Impossible de traiter {chemin_pdf} : {erreur}")

    return donnees


def rechercher_sections(donnees, mots_cles):
    """Retient les sections dont le titre contient au moins un mot-clé."""
    mots_cles = [mot.strip().lower() for mot in mots_cles if mot.strip()]
    resultats = []

    for chemin_pdf, sections in donnees.items():
        for section in sections:
            numero, titre, texte = section

            if any(mot in titre.lower() for mot in mots_cles):
                resultats.append((chemin_pdf, section))

    return resultats


def demander_validation(resultats):
    """Présente les sections trouvées et recueille les choix de l'utilisateur."""
    sections_validees = []

    for chemin_pdf, section in resultats:
        numero, titre, texte = section

        print("\n" + "-" * 70)
        print(f"Fichier : {chemin_pdf}")
        print(f"Titre : {numero} — {titre}")
        print("Texte associé :")
        print(texte if texte else "(aucun texte associé)")

        reponse = input("Ajouter cette section au résultat ? (o/n) ")
        if reponse.strip().lower() in ("o", "oui"):
            sections_validees.append((chemin_pdf, section))

    return sections_validees


def ecrire_resultat(sections_validees, nom_fichier="resultat.txt"):
    """Rassemble les sections validées dans le fichier résultat."""
    with open(nom_fichier, "w", encoding="utf-8") as fichier:
        for chemin_pdf, section in sections_validees:
            numero, titre, texte = section

            fichier.write(f"Source : {chemin_pdf}\n")
            fichier.write(f"{titre}\n")
            if texte:
                fichier.write(texte + "\n")
            fichier.write("\n")


def main():
    # Vérification du dossier de recherche et des mots-clés fournis.
    if len(sys.argv) < 3:
        print("Utilisation : python3 projet_Omar.py dossier mot-clef1 [mot-clef2 ...]")
        return

    dossier_racine = sys.argv[1]
    mots_cles = sys.argv[2:]

    if not os.path.isdir(dossier_racine):
        print(f"Erreur : le dossier '{dossier_racine}' n'existe pas.")
        return

    # Extraction et classement des sections trouvées dans les PDF.
    donnees = construire_dictionnaire(dossier_racine)

    if not donnees:
        print("Aucun PDF n'a pu être lu dans ce dossier.")
        return

    # Recherche des sections qui correspondent aux mots-clés.
    resultats = rechercher_sections(donnees, mots_cles)

    if not resultats:
        print("Aucun titre ne contient les mots-clés indiqués.")
        return

    # Sélection des passages par l'utilisateur et création du fichier résultat.
    sections_validees = demander_validation(resultats)
    ecrire_resultat(sections_validees)

    print("\nLe fichier resultat.txt a été créé.")


if __name__ == "__main__":
    main()
