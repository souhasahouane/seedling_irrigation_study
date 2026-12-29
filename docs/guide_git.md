# Guide Git et GitHub

1. Sur github.com, créer un dépôt **public** vide : `seedling-irrigation-study`.
2. Dans le dossier du projet (remplacer USER) :

```
git init
git add .
git commit -m "Structure du projet et protocole"
git branch -M main
git remote add origin https://github.com/USER/seedling-irrigation-study.git
git push -u origin main
```

3. Branche de développement :

```
git checkout -b dev
# ajouter des mesures
git add data/
git commit -m "Mesures du jour 0"
git push -u origin dev
```

4. Sur GitHub : **Compare & pull request** (dev vers main), puis **Merge**.
5. Revenir à jour :

```
git checkout main
git pull
```
