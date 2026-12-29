<!--
 Copyright 2026 Simone Coniglio

 This work is licensed under the Creative Commons Attribution-ShareAlike 4.0
 International License. To view a copy of this license, visit
 http://creativecommons.org/licenses/by-sa/4.0/ or send a letter to Creative
 Commons, PO Box 1866, Mountain View, CA 94042, USA.
-->

# À faire

État au 29 décembre 2026, 18 h 40 CET. « Code » désigne le dépôt
`gemseo-box-subdivision`.

## 1. Problème de structure multimodal

Les six runs du cantilever avec 4 propositions sont finis et écrits dans le
papier : médiane 82,11 contre 81,94 au hasard, différence non significative.

- [ ] Décider des problèmes à comparer. Dépistage : branche du code
      `runs/multimodal-structure`, `benchmarks/structure/PROTOCOL.md`. Candidats
      retenus : cantilever avec barres de départ au hasard, poutre en vibration.
- [ ] Écrire le protocole, puis comparer les méthodes avec les mêmes départs et
      le même budget.
- [ ] Corriger dans GGP le gradient de la contrainte mécanique, faux dans la
      partie vide du domaine (corrigé seulement dans `screen_stress.py`).

## 2. Papier

- [ ] Ajouter le test des premières boîtes (règle d'origine contre tirage au
      hasard : pas d'effet visible en 10 et 20 variables ; code,
      `covers-report.txt`), s'il est jugé utile.
- [ ] `README.md` : le titre et la description parlent encore de l'outer
      approximation.
- [ ] Ouvrir une PR de `rewrite/box-subdivision` vers `main` et décider du sort de
      la PR #2 (`review/author-remarks-2`), antérieure à la réécriture.

## 3. Code : version 2.0.0

- [ ] PR #57 : tous les tests passent. Reste à fusionner.
- [ ] Créer la version `2.0.0` (sans « v ») sur GitHub après la fusion.
- [ ] Ouvrir les PR des branches `runs/density-q3`, `feat/surrogate-trust-region`
      (qui contient la précédente) et `runs/cantilever-repeats`.
- [ ] `REPLICATION.md` : noms de tableaux dépassés ; ajouter les commandes du
      surrogate pour les densités, les profils, les répétitions du cantilever et la
      région de confiance.
- [ ] Le script de benchmark et le package ne répartissent pas les poids
      d'exploration de la même façon au-delà de 4 propositions (0, 1, 2, 3, 3, …
      contre 0 à 3 régulièrement) : aligner le script, sans refaire les runs à 4
      propositions, qui ne changent pas.
- [ ] Décider du sort de la PR #53 (ablations).

## 4. Présentation et vidéo

- [ ] Les diapositives, la page de synthèse et la vidéo décrivent encore l'outer
      approximation comme méthode principale : les mettre à jour avec le surrogate.

## 5. Pistes, non décidées

- [ ] Comparaison sur les fonctions analytiques en 50 variables, avec et sans
      région de confiance.
- [ ] Dix runs du cantilever avec des designs de départ tirés au hasard et la règle
      d'origine pour les premières boîtes.
- [ ] Budget doublé sur le cantilever : écarté pour l'instant, trop de calcul.
- [ ] Banc d'essai BBOB et second problème de structure.
- [ ] Extension aux points infaisables, et usage des sensibilités post-optimales
      dans le surrogate.
