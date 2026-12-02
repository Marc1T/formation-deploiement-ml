# Auto-évaluation de la séance 1 · Réponses

1. **`pyproject.toml` et `uv.lock`.** `pyproject.toml` déclare ce que vous demandez, avec des bornes (`pandas>=2.2`). `uv.lock` fige la version exacte et l'empreinte de chaque paquet, dépendances des dépendances comprises. C'est `uv.lock`, commité et installé par `uv sync`, qui garantit les mêmes versions chez un collègue.

2. **Pourquoi pas `.venv` dans Git.** Il est lourd (des centaines de Mo), propre à votre système d'exploitation et à votre chemin d'installation, et entièrement régénérable par `uv sync` à partir de `uv.lock`. Versionner la recette suffit.

3. **`ModuleNotFoundError` malgré `uv add`.** `python` lance l'interpréteur du système, pas celui de l'environnement du projet. `uv add` a installé pandas dans `.venv` ; il faut `uv run python train.py`.

4. **Le fichier `.dvc`.** Un pointeur de quelques lignes : l'empreinte md5 du contenu, sa taille et son nom. Le contenu réel est dans le cache local de DVC (`.dvc/cache`) et dans le remote (`../dvc-remote` au lab 2) ; le fichier de travail est exclu de Git par `data/raw/.gitignore`.

5. **`dvc repro` après un changement de `max_depth`.** Seule l'étape `train` se relance, car elle seule déclare la section `train` de `params.yaml` dans `params`. DVC compare les empreintes des dépendances et des paramètres à celles enregistrées dans `dvc.lock` : `prepare` n'a rien de modifié, il est sauté.

6. **`cache: false` sur les métriques.** Le fichier de métriques est petit et lisible : on veut qu'il soit dans Git, visible dans les diffs et les pull requests, et comparable entre commits avec `dvc metrics diff`. Avec le cache, DVC le rangerait dans son stockage et Git ne verrait qu'une empreinte.

7. **0,734 contre 0,740.** Non. L'écart vaut 0,0065, soit une seule patiente sur 154 classée différemment : c'est dans le bruit d'un seul découpage train/test. Il faudrait une validation croisée, plusieurs graines, ou une métrique plus adaptée au problème (rappel, AUC) avant de conclure. À performance égale, on garde le modèle le plus simple.

8. **Le registre et `model.joblib`.** Le fichier est un artefact anonyme, écrasé à chaque entraînement. Le registre donne un nom et une version stables (`diabete-risque` v1), relie la version au run qui l'a produite (paramètres, métriques, code), et permet de désigner explicitement celle qui part en production. C'est ce nom qu'un service de déploiement charge.
