# Comparateur de builds PoE 2

Compare deux builds Path of Exile 2 importés depuis poe.ninja : stats, équipement, gemmes, arbre de passifs, vrai calcul de DPS et choix des catalysts.

## Télécharger

[**ComparateurPoE2.zip**](https://github.com/HuHoudas/comparateur-poe2/raw/main/telecharger/ComparateurPoE2.zip) (Windows, 8 Mo). Dézippe puis double-clique, rien à installer.

L'exe n'est pas signé : si Windows affiche « Windows a protégé votre ordinateur », clique sur « Informations complémentaires », puis « Exécuter quand même ».

## Utiliser

1. Ouvre un perso sur [poe.ninja](https://poe.ninja/poe2/builds) et clique sur « Copy PoB code ».
2. Dans le comparateur, clique sur « Changer de build » et colle le code.

Tes builds restent sur ton PC.

## Images de fond

Mets une image dans `images/<ascendance>` à côté de l'exe, par exemple `images/Shaman` : elle s'affiche pour chaque build de cette ascendance et reste sur ton PC. Le dossier [images](images) de ce dépôt marche pareil, mais pour tout le monde.

## Mises à jour

À chaque lancement, l'app cherche une nouvelle version dans ce dépôt et la télécharge. Sans internet, elle garde la dernière version connue. Seules la page et les données sont remplacées, jamais l'exe.

## Pour modifier

- `app/` : le programme Windows (Go) et la page compressée dans `app/www`.
- `outils/publier.py` : prépare une mise à jour à partir du dossier de la page.
- `outils/moteur`, `outils/catalysts`, `outils/comparateur` : scripts qui fabriquent la page et le moteur. Les chemins y sont ceux de la machine d'origine.

## Crédits

Calculs et données : [Path of Building Community (PoE 2)](https://github.com/PathOfBuildingCommunity/PathOfBuilding-PoE2). Voir [LICENCES.md](LICENCES.md). Outil non officiel, sans lien avec Grinding Gear Games ni poe.ninja.
