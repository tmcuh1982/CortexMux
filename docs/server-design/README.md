# Étude de CortexMux Server

**124 décisions validées · Développement 1.5 en cours** · 25 décembre 2026
Phase 7 sur 15 en cours · [Bilan CM03](bilan-1.5.md) · [Objectif de reprise](goal-1.5.md)

Cette étude décrit la cible envisagée. Le point de départ est CortexMux 1.4.0, contrat serveur v2, dépôt au commit `3972d3f`. La validation des orientations ne déclenche aucune implémentation, migration, installation ou utilisation de clé fournisseur.

## Point d’étape du 17 décembre 2026

La version 1.4.1 conserve le [contrat v2](../server.md), le jeton partagé et la file SQLite. Le relais du Mac mini peut changer de liaison pour une nouvelle connexion. Une fois la transmission commencée, une coupure laisse le résultat incertain. Le client doit alors consulter le reçu avant toute décision de reprise.

Cette distinction borne la question Q89, tranchée le 18 décembre par [D89](01-decisions.md#d89). Elle concerne uniquement un refus mémoire explicite **avant exécution**. Les intervalles progressifs sont configurables dans l’administration. Un signal fiable d’oMLX peut avancer le contrôle. Les essais du relais ne valident ni cette politique ni le démarrage du serveur du Studio sans session.

La gestion multi-utilisateur, le coffre de clés et les politiques par projet relèvent de l’[architecture cible](02-architecture.md). La version de livraison de la plateforme reste ouverte.

## Principe de conception

Privilégier un fonctionnement simple dès le départ. Permettre ensuite un paramétrage précis et progressif sans obliger les petits projets à configurer les options avancées. Appliquer ce principe aux prochaines décisions de l’étude conformément à [D43](01-decisions.md#d43).

Limiter le nombre de réglages et permettre de comprendre immédiatement quelle règle s’applique et d’où elle vient, conformément à [D65](01-decisions.md#d65).

**Origine de la valeur** — Dans toute l’interface de configuration, afficher la source à côté de la valeur effective. Distinguer les choix du projet, les valeurs héritées et les contraintes imposées dès la vue principale ([D66](01-decisions.md#d66)).

**Afficher la configuration complète, enregistrer seulement les exceptions** — Les fiches projet et tâche présentent directement les valeurs effectives. La simulation du routage est accessible depuis l’interface, la CLI et l’API ([D67](01-decisions.md#d67)).

**Périmètre actuel** — Un seul Mac Studio, avec délestage facultatif vers un fournisseur autorisé. Aucun déploiement de nœuds supplémentaires prévu ([D73](01-decisions.md#d73)).

## Inférence partagée et Paseo · 24 décembre 2026

Le [planning consolidé](06-inference-partagee.md) rapproche les incidents de production, le code installé et les décisions D01 à D124. Il distingue les livraisons partielles des onze lots et des douze scénarios cibles. Le [bilan de qualification](06-inference-partagee.md#bilan-de-qualification) explique le report de la 1.4.2. Les prochains arbitrages suivront les besoins des lots.

## CM03 · Plateforme 1.5

Le [réexamen des 26 décisions D13 à D38](07-cm03-identites.md) précise les contrôles réutilisables de CortexIdentity et CortexPolicy et le caractère facultatif de CortexMemory. Le [bilan local CM03](bilan-1.5.md) décrit le premier adaptateur hôte testé. Voir le [plan 1.5](05-roadmap.md#plan-de-travail-15) et la [décision D124](01-decisions.md#d124).

## Lire le dossier

- [Registre des décisions](01-decisions.md) — questions et options résumées, réponses originales, conséquences et liens entre choix.
- [Architecture cible](02-architecture.md) — périmètres, parcours des demandes et limites de confiance.
- [Exigences](03-requirements.md) — critères vérifiables dérivés des décisions.
- [Questions ouvertes](04-open-questions.md) — prochaine question et points à arbitrer.
- [Feuille de route](05-roadmap.md) — progression de l’étude et conditions de passage au développement.

## Suivi de l’entretien

Après chaque réponse à l’étude, mettre à jour le registre avant de poser **une seule nouvelle question**. Conserver la réponse telle quelle, les réserves et la date connue. Une réponse partielle laisse les points restants ouverts. Actualiser les exigences, l’architecture, les questions et la feuille de route selon les impacts, puis reporter ici le décompte et la prochaine question. Ne pas déduire une validation des exemples, des valeurs proposées ou du silence.

En cas de révision, conserver la décision initiale, ajouter une entrée datée avec le motif et les liens de remplacement, puis revoir les décisions liées. Les références croisées signalent une relation fonctionnelle et ne prescrivent pas un ordre de développement.

## Historique

- 2026-12-24 — Réexamen de D13 à D38 pour CM03. Les réponses d’origine restent inchangées. Reprise à Q94 sans préjuger du choix.

- 2026-12-14 — Reprise des réponses Q01 à Q21, validation de D22 et ouverture du suivi documentaire à la demande de l’utilisateur. Les dates individuelles des réponses antérieures ne sont pas établies. La date de consignation ne leur est pas attribuée rétroactivement.
- 2026-12-14 — Validation de [D23](01-decisions.md#d23) et ouverture de Q24.
- 2026-12-14 — Validation de [D24](01-decisions.md#d24) et ouverture de Q25.
- 2026-12-14 — Validation de [D25](01-decisions.md#d25) et ouverture de Q26.
- 2026-12-14 — Validation de [D26](01-decisions.md#d26) et ouverture de Q27.
- 2026-12-14 — Validation de [D27](01-decisions.md#d27) avec personnalisation progressive et ouverture de Q28.
- 2026-12-14 — Validation de [D28](01-decisions.md#d28) et ouverture de Q29.
- 2026-12-14 — Validation de [D29](01-decisions.md#d29) et ouverture de Q30.
- 2026-12-14 — Validation de [D30](01-decisions.md#d30) avec gestion autonome des paramètres du projet et ouverture de Q31.
- 2026-12-14 — Validation de [D31](01-decisions.md#d31) sur les permissions accordées à la clé projet et ouverture de Q32.
- 2026-12-14 — Validation de [D32](01-decisions.md#d32) sur les clés supplémentaires facultatives et ouverture de Q33.
- 2026-12-14 — Validation de [D33](01-decisions.md#d33) sur la révocation selon le motif et ouverture de Q34.
- 2026-12-14 — Validation de [D34](01-decisions.md#d34) sur la délégation de la récupération et ouverture de Q35.
- 2026-12-14 — Validation de [D35](01-decisions.md#d35) sur les profils de permissions et ouverture de Q36.
- 2026-12-14 — Validation de [D36](01-decisions.md#d36) sur les modifications de profils et ouverture de Q37.
- 2026-12-14 — Validation de [D37](01-decisions.md#d37) sur la provenance des autorisations et ouverture de Q38.
- 2026-12-14 — Validation de [D38](01-decisions.md#d38) et ouverture de la phase 4 avec Q39.
- 2026-12-14 — Validation de [D39](01-decisions.md#d39) sur la propriété des clés fournisseurs et ouverture de Q40.
- 2026-12-14 — Validation de [D40](01-decisions.md#d40) sur la sélection de la clé fournisseur et ouverture de Q41.
- 2026-12-14 — Validation de [D41](01-decisions.md#d41) sur la référence conservée en file et ouverture de Q42.
- 2026-12-14 — Validation de [D42](01-decisions.md#d42) sur le renouvellement des secrets et ouverture de Q43.
- 2026-12-14 — Validation de [D43](01-decisions.md#d43), généralisation du principe de simplicité et ouverture de Q44.
- 2026-12-14 — Validation de [D44](01-decisions.md#d44) sur la conservation des anciens secrets et ouverture de Q45.
- 2026-12-14 — Validation de [D45](01-decisions.md#d45) sur la révocation chez le fournisseur et ouverture de Q46.
- 2026-12-14 — Validation de [D46](01-decisions.md#d46) sur la compromission d’une clé fournisseur partagée et ouverture de Q47.
- 2026-12-14 — Validation de [D47](01-decisions.md#d47) sur la reprise par projet et ouverture de Q48.
- 2026-12-14 — Validation de [D48](01-decisions.md#d48) sur les appels au résultat incertain et ouverture de Q49.
- 2026-12-14 — Validation de [D49](01-decisions.md#d49) sur les réserves pour facturation incertaine et ouverture de Q50.
- 2026-12-14 — Validation de [D50](01-decisions.md#d50) et ouverture de la phase 5 avec Q51.
- 2026-12-14 — Validation de [D51](01-decisions.md#d51) sur le coffre local évolutif et ouverture de Q52.
- 2026-12-14 — Validation de [D52](01-decisions.md#d52) et ouverture de Q53 pour préciser le relais planifié entre clés.
- 2026-12-14 — Validation de [D53](01-decisions.md#d53) sur le relais planifié et ouverture de Q54.
- 2026-12-14 — Validation de [D54](01-decisions.md#d54) sur le déverrouillage au démarrage et ouverture de Q55.
- 2026-12-14 — Validation de [D55](01-decisions.md#d55) sur la récupération du coffre et ouverture de Q56.
- 2026-12-14 — Validation de [D56](01-decisions.md#d56) sur la réactivation des accès après restauration et ouverture de Q57.
- 2026-12-14 — Validation de [D57](01-decisions.md#d57) sur le journal de sécurité indépendant et ouverture de Q58.
- 2026-12-14 — Validation de [D58](01-decisions.md#d58) sur les interruptions de synchronisation et ouverture de Q59.
- 2026-12-14 — Validation de [D59](01-decisions.md#d59) sur la reprise après resynchronisation et ouverture de Q60.
- 2026-12-14 — Validation de [D60](01-decisions.md#d60) sur la durée de validité des modifications différées et ouverture de la phase 6 avec Q61.
- 2026-12-14 — Validation de [D61](01-decisions.md#d61) sur le choix du modèle par le projet et ouverture de Q62.
- 2026-12-15 — Validation de [D62](01-decisions.md#d62) sur la priorité entre tâche et agent et ouverture de Q63.
- 2026-12-15 — Validation de [D63](01-decisions.md#d63) sur le remplacement sans modification de l’agent et ouverture de Q64.
- 2026-12-15 — Validation de [D64](01-decisions.md#d64) avec redirections aux niveaux serveur et projet et ouverture de Q65.
- 2026-12-15 — Validation de [D65](01-decisions.md#d65) sur la simplicité de l’héritage et ouverture de Q66.
- 2026-12-15 — Validation de [D66](01-decisions.md#d66) sur la visibilité de l’origine de la valeur et ouverture de Q67.
- 2026-12-15 — Validation de [D67](01-decisions.md#d67) sur la simulation et les exceptions sans réplication et ouverture de Q68.
- 2026-12-15 — Validation de [D68](01-decisions.md#d68) sur la conservation des exceptions jusqu’à « Rétablir » et ouverture de Q69.
- 2026-12-15 — Validation de [D69](01-decisions.md#d69) sur les verrouillages par agent ou tâche et les voyants du tableau de bord. Ouverture de Q70.
- 2026-12-15 — Ajout du besoin d’identifiants uniques et lisibles pour les clés de projet, d’agent et de job. Q70 reste ouverte.
- 2026-12-15 — Validation de [D71](01-decisions.md#d71) sur le GUID et le nom lisible du tunnel. Reprise de Q70.
- 2026-12-15 — Validation de [D70](01-decisions.md#d70) sur l’acquittement des alertes et ouverture de Q72.
- 2026-12-15 — Validation de [D72](01-decisions.md#d72) sur les indisponibilités temporaires et ouverture de Q73.
- 2026-12-15 — Validation de [D73](01-decisions.md#d73) sur le délestage sans nœuds supplémentaires et ouverture de Q74.
- 2026-12-15 — Validation de [D74](01-decisions.md#d74) sur la clé du délestage cloud et ouverture de Q75.
- 2026-12-15 — Validation de [D75](01-decisions.md#d75) sur les réservations concurrentes et ouverture de Q76.
- 2026-12-15 — Validation de [D76](01-decisions.md#d76) sur la sélection selon le budget disponible et ouverture de Q77.
- 2026-12-15 — Validation de [D77](01-decisions.md#d77) sur le motif de routage et ouverture de la phase 7 avec Q78.
- 2026-12-15 — Validation de [D78](01-decisions.md#d78) sur l’estimation dynamique du temps d’attente et ouverture de Q79.
- 2026-12-15 — Validation de [D79](01-decisions.md#d79) sur les exécutions simultanées et ouverture de Q80.
- 2026-12-15 — Validation de [D80](01-decisions.md#d80) sur le test de compatibilité des modèles et ouverture de Q81.
- 2026-12-15 — Validation de [D81](01-decisions.md#d81) sur la requalification ciblée et ouverture de Q82.
- 2026-12-15 — Validation de [D82](01-decisions.md#d82) sur les versions des moteurs et le redémarrage réservé aux administrateurs. Ouverture de Q83.
- 2026-12-15 — Validation de [D83](01-decisions.md#d83) sur le redémarrage progressif et ouverture de Q84.
- 2026-12-15 — Validation de [D84](01-decisions.md#d84) sur la récupération après échec du redémarrage et ouverture de Q85.
- 2026-12-15 — Validation de [D85](01-decisions.md#d85) sur le contrôle de l’activité réelle avant maintenance et ouverture de Q86.
- 2026-12-15 — Validation de [D86](01-decisions.md#d86) sur la reprise automatique après activité externe et ouverture de Q87.
- 2026-12-15 — Validation de [D87](01-decisions.md#d87) sur la double confirmation de l’inactivité et ouverture de Q88.
- 2026-12-16 — Validation de [D88](01-decisions.md#d88) sur la gestion mémoire par oMLX et ouverture de Q89.
- 2026-12-18 — Validation de [D89](01-decisions.md#d89) sur les intervalles progressifs et les signaux oMLX, puis ouverture de [Q90](01-decisions.md#d90).
- 2026-12-18 — Validation de [D90](01-decisions.md#d90) sur le passage au palier suivant après un nouveau refus anticipé et ouverture de [Q91](01-decisions.md#d91).
- 2026-12-18 — Validation de [D91](01-decisions.md#d91) sur le maintien du dernier intervalle jusqu’à l’échéance et ouverture de [Q92](01-decisions.md#d92).
- 2026-12-18 — Validation de [D92](01-decisions.md#d92) sur le regroupement des signaux par demande et ouverture de [Q93](01-decisions.md#d93).
- 2026-12-18 — Validation de [D93](01-decisions.md#d93) sur les admissions successives par priorité et ouverture de [Q94](04-open-questions.md#q94).

- 2026-12-24 — Validation de [D94](01-decisions.md#d94), option B, et ouverture de [Q95](04-open-questions.md#q95) sur les niveaux de priorité.
- 2026-12-24 — Validation de [D95](01-decisions.md#d95), option B, et ouverture de [Q96](04-open-questions.md#q96) sur la compatibilité des priorités.
- 2026-12-24 — Validation de [D96](01-decisions.md#d96), option B, et ouverture de [Q97](04-open-questions.md#q97) sur le vieillissement des demandes.
- 2026-12-24 — Validation de [D97](01-decisions.md#d97), option B, et ouverture de [Q98](04-open-questions.md#q98) sur l’attente au plafond.
- 2026-12-24 — Validation de [D98](01-decisions.md#d98), option B, et ouverture de [Q99](04-open-questions.md#q99) sur le décompte de l’attente mémoire.
- 2026-12-24 — Validation de [D99](01-decisions.md#d99), option A, et ouverture de [Q100](04-open-questions.md#q100) sur l’équité entre projets.
- 2026-12-24 — Validation de [D100](01-decisions.md#d100), option B, et ouverture de [Q101](04-open-questions.md#q101) sur la période de mesure du temps moteur.
- 2026-12-24 — Validation de [D101](01-decisions.md#d101), option B, et ouverture de [Q102](04-open-questions.md#q102) sur le partage du temps moteur en parallèle.
- 2026-12-24 — Validation de [D102](01-decisions.md#d102), option B, et ouverture de [Q103](04-open-questions.md#q103) sur la préférence pour un modèle chargé.
- 2026-12-24 — Validation de [D103](01-decisions.md#d103), option B, et ouverture de [Q104](04-open-questions.md#q104) sur le calcul de la marge.
- 2026-12-25 — Validation de [D104](01-decisions.md#d104), option B, et ouverture de [Q105](04-open-questions.md#q105) sur les réglages initiaux.
- 2026-12-25 — Validation de [D105](01-decisions.md#d105), option B, et ouverture de [Q106](04-open-questions.md#q106) sur la portée des réglages.
- 2026-12-25 — Validation de [D106](01-decisions.md#d106), option B, et ouverture de [Q107](04-open-questions.md#q107) sur le contenu des dérogations.
- 2026-12-25 — Validation de [D107](01-decisions.md#d107), option B, et ouverture de [Q108](04-open-questions.md#q108) sur la prise d’effet des réglages.
- 2026-12-25 — Validation de [D108](01-decisions.md#d108), option B, et ouverture de [Q109](04-open-questions.md#q109) sur les limites des lots.
- 2026-12-25 — Validation de [D109](01-decisions.md#d109), option B, et ouverture de [Q110](04-open-questions.md#q110) sur les seuils initiaux des lots.
- 2026-12-25 — Validation de [D110](01-decisions.md#d110), option B, et ouverture de [Q111](04-open-questions.md#q111) sur la reprise de la préférence après un lot.
- 2026-12-25 — Validation de [D111](01-decisions.md#d111), option B, et ouverture de [Q112](04-open-questions.md#q112) sur l’identification des demandes écartées.
- 2026-12-25 — Validation de [D112](01-decisions.md#d112), option A, et ouverture de [Q113](04-open-questions.md#q113) sur les reports répétés d’une même demande.
- 2026-12-25 — Validation de [D113](01-decisions.md#d113), option B, et ouverture de [Q114](04-open-questions.md#q114) sur le plafond initial de reports.
- 2026-12-25 — Validation de [D114](01-decisions.md#d114), option B, et ouverture de [Q115](04-open-questions.md#q115) sur la portée des trois limites de lot.
- 2026-12-25 — Validation de [D115](01-decisions.md#d115), option B, et ouverture de [Q116](04-open-questions.md#q116) sur la modification des limites en cours de lot.
- 2026-12-25 — Validation de [D116](01-decisions.md#d116), option B, et ouverture de [Q117](04-open-questions.md#q117) sur la réserve de mémoire du Mac Studio.
- 2026-12-25 — Validation de [D117](01-decisions.md#d117), option B, et ouverture de [Q118](04-open-questions.md#q118) sur le calcul de la réserve de mémoire.
- 2026-12-25 — Validation de [D118](01-decisions.md#d118), option C, et ouverture de [Q119](04-open-questions.md#q119) sur les réglages initiaux de la réserve de mémoire.
- 2026-12-25 — Validation de [D119](01-decisions.md#d119), option B, et ouverture de [Q120](04-open-questions.md#q120) sur la coordination avec oMLX.
- 2026-12-25 — Validation de [D120](01-decisions.md#d120), option B, et ouverture de [Q121](04-open-questions.md#q121) sur l’actualisation des mesures mémoire d’oMLX.
- 2026-12-25 — Validation de [D121](01-decisions.md#d121), option B, et ouverture de [Q122](04-open-questions.md#q122) sur la durée de validité des mesures mémoire.
- 2026-12-25 — Validation de [D122](01-decisions.md#d122), option B, et ouverture de [Q123](04-open-questions.md#q123) sur le déclenchement des lectures mémoire.
- 2026-12-25 — Validation de [D123](01-decisions.md#d123), option A, et ouverture de [Q124](04-open-questions.md#q124) sur le prochain travail de développement.
- 2026-12-25 — Validation de [D124](01-decisions.md#d124), option A. Début de CM03 en environnement isolé.
