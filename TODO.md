<!--
 Copyright 2026 Simone Coniglio

 This work is licensed under the Creative Commons Attribution-ShareAlike 4.0
 International License. To view a copy of this license, visit
 http://creativecommons.org/licenses/by-sa/4.0/ or send a letter to Creative
 Commons, PO Box 1866, Mountain View, CA 94042, USA.
-->

# À faire

État au 29 décembre 2026, 18 h 45 CET. « Code » désigne le dépôt
`gemseo-box-subdivision`.

## 1. Problème de structure multimodal

Les six runs du cantilever avec 4 propositions sont finis et écrits dans le
papier : médiane 82,11 contre 81,94 au hasard, différence non significative (Wilcoxon apparié, p = 0,63).

- [ ] Décider des problèmes à comparer. Dépistage : branche du code
      `runs/multimodal-structure`, `benchmarks/structure/PROTOCOL.md`. Candidats
      retenus : cantilever avec barres de départ au hasard, poutre en vibration.
- [ ] Écrire le protocole, puis comparer les méthodes avec les mêmes départs et
      le même budget.
- [ ] Corriger dans GGP le gradient de la contrainte mécanique, faux dans la
      partie vide du domaine (corrigé seulement dans `screen_stress.py`).

## 2. Papier

- [x] Ajouter le test des premières boîtes (`covers-report.txt` : $p = 0{,}16$ en
      10D, $p = 0{,}38$ en 20D) en section 4.4.
- [x] `README.md` : titre et description mis à jour autour de la subdivision en
      boîtes et de la comparaison des maîtres.
- [x] Appliquer les correctifs de la seconde revue *SMO* dans `main.tex`,
      `abstract.tex` et `references.bib` (priors/bornes/jitter GP et formule de
      Kronecker en §3.2, notation $n_c$, standardisation/arrêt MILP, test apparié
      cantilever $p = 0{,}1875$ + facteur confondant 9 probes, coûts/temps du
      surrogate en Annexe F, étiquetage explicite OA en Annexes E–G, Proposition 1,
      résumé raccourci sous 250 mots, correctifs ligne par ligne).
- [ ] Ouvrir une PR de `rewrite/box-subdivision` vers `main` et décider du sort de
      la PR #2 (`review/author-remarks-2`), antérieure à la réécriture.

## 3. Code : version 2.0.0

- [ ] PR #57 : tous les tests passent. Reste à fusionner.
- [ ] Ouvrir et fusionner les PR des branches `runs/density-q3`,
      `feat/surrogate-trust-region` (qui contient la précédente) et
      `runs/cantilever-repeats` **avant** de créer le tag `2.0.0`.
- [ ] `REPLICATION.md` : noms de tableaux dépassés ; ajouter les commandes du
      surrogate pour les densités, les profils, les répétitions du cantilever et la
      région de confiance.
- [ ] Aligner `benchmarks/surrogate_master.py` sur `_surrogate_master.py` :
      répartition linéaire des poids $\kappa$ au-delà de 4 propositions, tri
      déterministe `sorted(excluded)` (corrige les 24 écarts d'historique Q3),
      et même désactivation des critères d'arrêt stagnation/répétition en Q3.
- [ ] Décider s'il faut intégrer le polish local final (L-BFGS-B / MMA) en option
      directement dans `BoxSubdivisionScenario` (actuellement documenté en §3.4
      comme exécuté par le script de benchmark).
- [ ] Créer la version `2.0.0` (sans « v ») sur GitHub **après** toutes ces
      fusions (et idéalement archiver un DOI Zenodo pour *SMO*).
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
