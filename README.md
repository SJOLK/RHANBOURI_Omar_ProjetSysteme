# Projet Système — Recherche dans des fichiers PDF

## Description

Ce projet est un script Python qui parcourt une arborescence de dossiers afin de rechercher des fichiers PDF et d’en extraire les informations textuelles utiles.

Le programme repère les titres numérotés de chapitres et de paragraphes, associe à chaque titre le texte qui le suit, puis recherche les titres correspondant aux mots-clés fournis par l’utilisateur. Celui-ci peut valider individuellement les passages à ajouter au fichier résultat.

## Fonctionnalités

- Parcours récursif des dossiers et sous-dossiers pour trouver les fichiers PDF.
- Extraction du texte des PDF avec PyMuPDF.
- Repérage des titres commençant par une numérotation arabe, par exemple `1.` ou `1.1 :`.
- Association de chaque titre à son texte jusqu’au titre numéroté suivant.
- Stockage des données dans un dictionnaire indexé par le chemin du fichier PDF.
- Recherche de titres à partir d’un ou plusieurs mots-clés, sans distinction entre majuscules et minuscules.
- Présentation des résultats et validation de chaque section par l’utilisateur.
- Écriture des sections validées dans `resultat.txt`, avec le chemin du PDF source.

## Prérequis

- Python 3
- La bibliothèque PyMuPDF

## Installation de PyMuPDF

Depuis un terminal, à la racine du projet, exécuter :

```bash
python -m pip install pymupdf
```

Sous Linux, si la commande `python` n’est pas disponible, utiliser :

```bash
python3 -m pip install pymupdf
```

## Utilisation

La commande attend d’abord le dossier racine à parcourir, puis un ou plusieurs mots-clés :

```text
python3 projet_Omar.py <dossier_racine> <mot-clef1> [mot-clef2 ...]
```

### Exemple sous Windows PowerShell

```powershell
python .\projet_Omar.py .\documents_test bolet recette
```

### Exemple sous Linux

```bash
python3 projet_Omar.py ./documents_test bolet recette
```

Pour chaque titre trouvé, le programme affiche le fichier source, le titre et son texte associé. Il demande ensuite s’il faut ajouter cette section au résultat (`o` pour oui, `n` pour non).

Le fichier `resultat.txt` est créé dans le dossier depuis lequel le script est lancé. S’il existe déjà, son contenu est remplacé par le résultat de la nouvelle exécution.

## Arborescence de test

```text
projet_systeme/
├── projet_Omar.py
├── README.md
├── .gitignore
└── documents_test/
    ├── mycologie/
    │   └── La bible du mycologue.pdf
    └── recettes/
        └── boletus/
            └── Le genre boletus.pdf
```

Les PDF de `documents_test` servent à vérifier l’extraction et le parcours récursif. D’autres PDF peuvent être ajoutés dans le dossier ou ses sous-dossiers.

## Fichier résultat

`resultat.txt` contient uniquement les sections validées par l’utilisateur. Le chemin du PDF source est ajouté avant chaque section pour indiquer son origine.

Le fichier résultat est généré automatiquement et est ignoré par Git conformément au `.gitignore`.
