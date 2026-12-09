# Guide de mise en ligne (0 €, environ 20 minutes)

## Ce que fait le site tout seul
Chaque jour à 6 h (UTC), GitHub reconstruit le site. Un article apparaît automatiquement le jour de sa date de publication. Les 5 articles fournis sortent le 9, 12, 15, 18 et 21 décembre 2026.

## Étape 1 : créer le dépôt
1. Crée un compte gratuit sur github.com.
2. Clique sur **New repository**. Nom : `bureau-malin`. Choisis **Public**. Valide.
3. Dézippe le dossier, puis clique sur **uploading an existing file** et glisse tout le contenu du dossier (y compris les dossiers `articles` et `.github`).
4. Si le dossier `.github` n'est pas pris en compte (les dossiers cachés posent parfois problème) : **Add file > Create new file**, tape `.github/workflows/deploy.yml` comme nom, colle le contenu du fichier `deploy.yml`, puis valide.

## Étape 2 : activer le site
1. Dans le dépôt : **Settings > Pages**.
2. Dans **Source**, choisis **GitHub Actions**.
3. Va dans l'onglet **Actions**, ouvre « Publier le site » et clique sur **Run workflow**.
4. Après 1 à 2 minutes, l'adresse du site apparaît dans Settings > Pages (de la forme `https://ton-pseudo.github.io/bureau-malin/`).

## Étape 3 : personnaliser (fichier `config.json`)
- `site_name` : le nom de ton site.
- `site_url` : l'adresse obtenue à l'étape 2 (utile pour Google).
- `amazon_tag` : ton identifiant de partenaire (étape 4).

Pour modifier un fichier : ouvre-le sur GitHub, clique sur le crayon, modifie, puis **Commit changes**.

## Étape 4 : l'affiliation
1. Inscris-toi au Programme Partenaires d'Amazon (amazon.fr), avec l'adresse de ton site.
2. Lis les conditions du programme directement sur leur page : elles évoluent, notamment le nombre de ventes demandé au début.
3. Colle ton identifiant dans `amazon_tag` (il ressemble à `monsite-21`). Tous les liens des articles se mettent à jour d'un coup.

## Étape 5 : se faire connaître par Google
1. Crée un compte sur Google Search Console (gratuit).
2. Ajoute ton site et envoie `sitemap.xml` (il existe une fois `site_url` rempli).
3. Les premières visites arrivent généralement après plusieurs semaines.

## Ajouter un article (une fois par mois suffit)
Dans le dossier `articles`, crée un fichier `mon-sujet.md` :

```
---
title: Le titre de l'article
description: Une phrase qui résume l'article
date: 2027-01-15
---

Le texte ici. Un lien d'achat : [souris sans fil]({{amazon:souris sans fil}})
```

Tu peux en ajouter plusieurs d'un coup avec des dates futures différentes : ils sortiront un par un.

## Attention : ne pas laisser le site dormir
GitHub désactive les tâches planifiées d'un dépôt public s'il n'y a aucune activité pendant environ 60 jours. Ajouter un article (ou n'importe quelle modification) tous les mois ou deux remet le compteur à zéro. Si le site s'arrête de publier, va dans l'onglet **Actions** et réactive le workflow.

## Ta routine de 10 minutes par semaine
- Vérifier que le site s'ouvre et que l'onglet **Actions** n'affiche pas d'erreur rouge.
- Regarder tes clics et commissions dans l'espace Partenaires.
- Une fois par mois : ajouter 3 à 5 articles à venir.

## À savoir
- Les premiers mois rapportent peu, c'est normal : Google met du temps à faire confiance à un nouveau site.
- Écris des articles honnêtes et utiles, et garde la mention d'affiliation visible : c'est une obligation de transparence.
- Pour de meilleurs résultats, cible des sujets précis (« souris ergonomique pour petite main ») plutôt que très larges.
