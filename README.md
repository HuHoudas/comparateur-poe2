# Comparateur de builds PoE 2

Compare deux builds Path of Exile 2 importés depuis poe.ninja : stats, équipement, gemmes, arbre de passifs, vrai calcul de DPS et choix des catalysts.

## Télécharger

[**ComparateurPoE2.zip**](https://github.com/HuHoudas/comparateur-poe2/raw/main/telecharger/ComparateurPoE2.zip) (Windows, 8 Mo). Dézippe puis double-clique, rien à installer.

L'exe n'est pas signé : si Windows affiche « Windows a protégé votre ordinateur », clique sur « Informations complémentaires », puis « Exécuter quand même ».

## Utiliser

1. Ouvre un perso sur [poe.ninja](https://poe.ninja/poe2/builds) et clique sur « Copy PoB code ». Dans l’app, tu peux aussi coller directement le lien de la page du perso : le bouton aux deux flèches vérifie ensuite s’il a changé.
2. Dans le comparateur, clique sur « Changer de build » et colle le code.

Tes builds restent sur ton PC.

## Images de fond

Clique sur « Mettre mon image » et colle ou choisis une image : elle est rangée dans le dossier de l'ascendance du build et s'affiche pour tous ses builds. Tu peux aussi déposer des images dans `images/<ascendance>` à côté de l'exe, il les range au lancement.

Elles sont gardées dans `%LOCALAPPDATA%\ComparateurPoE2\images`. Les mises à jour et les nouveaux téléchargements n'y touchent pas, et rien n'est envoyé. Les dossiers de ce dépôt restent vides.

## Mises à jour

La page et ses données se mettent à jour toutes seules au lancement. Pour vérifier à la main, clique sur l'engrenage en haut à gauche, puis « Vérifier les mises à jour ». Si l'app elle-même a une nouvelle version, elle te propose de la remplacer : rien à retélécharger ici. Tes builds et tes images sont gardés.

## Pour modifier

- `app/` : le programme Windows (Go) et la page compressée dans `app/www`.
- `outils/publier.py` : prépare une mise à jour à partir du dossier de la page.
- `outils/construire.py` : reconstruit l'exe et le zip.
- `outils/moteur`, `outils/catalysts`, `outils/comparateur` : scripts qui fabriquent la page et le moteur. Les chemins y sont ceux de la machine d'origine.

## Crédits

Calculs et données : [Path of Building Community (PoE 2)](https://github.com/PathOfBuildingCommunity/PathOfBuilding-PoE2). Voir [LICENCES.md](LICENCES.md). Outil non officiel, sans lien avec Grinding Gear Games ni poe.ninja.
