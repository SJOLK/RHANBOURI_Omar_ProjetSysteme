"""Recherche des chapitres et paragraphes dans une arborescence de PDF."""

import os
import re
import sys

try:
    import pymupdf
except ImportError:
    print("Erreur : PyMuPDF n'est pas installé.")
    print("Installe-le avec : python3 -m pip install pymupdf")
    sys.exit(1)


# Reconnaît des titres commençant par 1, 1. ou 1: ou par 1.1, 1.1. ou 1.1 :
# Les numéros romains et les numéros à trois niveaux ne sont pas acceptés.
MOTIF_TITRE = re.compile(
    r"^\s*(\d+(?:\.\d+)?)(?!\.\d)\s*[:.]?\s+(.+?)\s*$"
)


def chercher_pdfs(dossier):
    """Parcourt récursivement un dossier et renvoie les chemins des PDF."""
    pdfs = []

    try:
        elements = os.listdir(dossier)
    except OSError as erreur:
        print(f"Impossible de lire le dossier {dossier} : {erreur}")
        return pdfs

    for nom in elements:
        chemin = os.path.join(dossier, nom)

        if os.path.isdir(chemin):
            # La fonction se rappelle elle-même pour chaque sous-dossier.
            pdfs.extend(chercher_pdfs(chemin))
        elif os.path.isfile(chemin) and nom.lower().endswith(".pdf"):
            pdfs.append(chemin)

    return pdfs


def lire_pdf(chemin_pdf):
    """Extrait le texte de toutes les pages d'un PDF."""
    morceaux = []

    with pymupdf.open(chemin_pdf) as document:
        for page in document:
            morceaux.append(page.get_text(sort=True))

    return "\n".join(morceaux)


def extraire_sections(texte_pdf):
    """Renvoie les sections au format [numéro, titre, texte associé]."""
    sections = []
    section_courante = None
    lignes_texte = []

    for ligne in texte_pdf.splitlines():
        resultat = MOTIF_TITRE.match(ligne)

        if resultat:
            # Le nouveau titre marque la fin du texte de la section précédente.
            if section_courante is not None:
                section_courante[2] = "\n".join(lignes_texte).strip()
                sections.append(section_courante)

            numero = resultat.group(1)
            titre = resultat.group(2).strip()
            section_courante = [numero, titre, ""]
            lignes_texte = []

        elif section_courante is not None:
            lignes_texte.append(ligne.strip())

    # Après la boucle, il reste à enregistrer la dernière section.
    if section_courante is not None:
        section_courante[2] = "\n".join(lignes_texte).strip()
        sections.append(section_courante)

    return sections


def construire_dictionnaire(dossier_racine):
    """Construit le dictionnaire chemin du PDF -> liste de ses sections."""
    donnees = {}

    for chemin_pdf in chercher_pdfs(dossier_racine):
        try:
            texte = lire_pdf(chemin_pdf)
            donnees[chemin_pdf] = extraire_sections(texte)
        except Exception as erreur:
            # Un PDF illisible ne doit pas empêcher le traitement des autres.
            print(f"Impossible de traiter {chemin_pdf} : {erreur}")

    return donnees


def rechercher_sections(donnees, mots_cles):
    """Trouve les sections dont le titre contient au moins un mot-clé."""
    mots_cles = [mot.strip().lower() for mot in mots_cles if mot.strip()]
    resultats = []

    for chemin_pdf, sections in donnees.items():
        for section in sections:
            numero, titre, texte = section

            if any(mot in titre.lower() for mot in mots_cles):
                resultats.append((chemin_pdf, section))

    return resultats


def demander_validation(resultats):
    """Présente les sections trouvées et garde celles acceptées."""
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
    """Écrit les sections validées dans un fichier texte UTF-8."""
    with open(nom_fichier, "w", encoding="utf-8") as fichier:
        for chemin_pdf, section in sections_validees:
            numero, titre, texte = section

            fichier.write(f"Source : {chemin_pdf}\n")
            fichier.write(f"{titre}\n")
            if texte:
                fichier.write(texte + "\n")
            fichier.write("\n")


def main():
    if len(sys.argv) < 3:
        print("Utilisation : python3 projet_Omar.py dossier mot-clef1 [mot-clef2 ...]")
        return

    dossier_racine = sys.argv[1]
    mots_cles = sys.argv[2:]

    if not os.path.isdir(dossier_racine):
        print(f"Erreur : le dossier '{dossier_racine}' n'existe pas.")
        return

    donnees = construire_dictionnaire(dossier_racine)

    if not donnees:
        print("Aucun PDF n'a pu être lu dans ce dossier.")
        return

    resultats = rechercher_sections(donnees, mots_cles)

    if not resultats:
        print("Aucun titre ne contient les mots-clés indiqués.")
        return

    sections_validees = demander_validation(resultats)
    ecrire_resultat(sections_validees)

    print("\nLe fichier resultat.txt a été créé.")


if __name__ == "__main__":
    main()
