<!--
 Copyright 2026 Simone Coniglio

 This work is licensed under the Creative Commons Attribution-ShareAlike 4.0
 International License. To view a copy of this license, visit
 http://creativecommons.org/licenses/by-sa/4.0/ or send a letter to Creative
 Commons, PO Box 1866, Mountain View, CA 94042, USA.
-->

# À faire

État au 2 janvier 2027. « Code » désigne le dépôt
`gemseo-box-subdivision`. Le papier présente maintenant l'approximation
extérieure à coupes ajustées ; le surrogate est une méthode comparée.

## 1. Papier : décisions de l'auteur

- [ ] Valider le nouveau titre (« outer approximation with cuts fitted to values
      and gradients ») et les mots-clés.
- [ ] Relire la déclaration sur l'usage de l'IA et celle des contributions : elles
      affirment que l'auteur a vérifié les résultats et le texte.
- [ ] Ouvrir ou non une PR de `rewrite/box-subdivision` vers `main`, et décider du
      sort de la PR #2 (`review/author-remarks-2`), antérieure à la réécriture.
- [x] `response_to_review*.md` et `review_round3.md` supprimés (obsolètes après
      la réécriture).
- [x] Compilation avec `sn-jnl.cls` (version déc. 2024) et `sn-basic.bst`
      contrôlée (0 erreur, 0 avertissement BibTeX, 0 Overfull `\hbox`).

## 2. Résultats qui manquent

- [ ] Coupes ajustées sur un problème d'optimisation topologique (cantilever) :
      le papier dit qu'elles n'y ont pas été essayées.
- [x] Autres nombres d'intervalles que dix, et part du gain due à l'information et à
      la forme des coupes : faits le 1er janvier 2027 (`PROTOCOL4.md` du code),
      section « Origin of the gain and number of intervals » du papier.
- [ ] Confirmer sur des problèmes neufs que sept intervalles font mieux que dix.
- [ ] SMT et Casmopolitan sur les 32 problèmes : écartés pour leur durée. Un test
      antérieur les compare en 9 ou 10 variables (`PILOTS.md` du code).
- [x] Test des coupes orientées sur des problèmes neufs : fait (`PROTOCOL3.md` de la
      branche `feat/oriented-cuts`), hors du papier, où elles restent une perspective.
- [ ] Dimensions supérieures à 20 variables : seul le coût des ajustements est mesuré
      (`scripts/spline_cost.py`), ni la qualité ni la durée du problème maître.
- [ ] Ajustement des splines variable par variable dans le package, plus rapide en
      grande dimension.

## 3. Code

- [ ] Créer la version `2.0.0` (sans « v ») : le papier la cite, mais l'étiquette
      n'existe pas encore (branche `release/2.0.0`). Idéalement, DOI Zenodo.
- [ ] Mettre la branche `feat/integrated-cuts` (problèmes, protocoles, runs) à un
      endroit durable, ou l'intégrer à la version : le papier y renvoie par son nom.
- [x] `REPLICATION.md` mis à jour pour la version `2.0.0` et le manuscrit réécrit
      (branche `release/2.0.0`).
- [ ] Corriger dans GGP le gradient de la contrainte mécanique, faux dans la
      partie vide du domaine (corrigé seulement dans `screen_stress.py`).
- [ ] Décider du sort de la PR #53 (ablations).

## 4. Présentation et vidéo

- [ ] Les diapositives, la page de synthèse et la vidéo décrivent l'ancienne
      version : les mettre à jour avec les coupes ajustées et leurs limites.
