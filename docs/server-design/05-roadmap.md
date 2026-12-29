# Feuille de route de l’étude

[Accueil](README.md) · 25 décembre 2026

| Phase | Domaine | Progression |
|---|---|---|
| 1 | Vision et architecture générale | Orientations D01 à D12 validées |
| 2 | Utilisateurs, profils et authentification | Orientations D13 à D21 validées |
| 3 | Projets, environnements et agents | D22 à D38 validées, arbitrages complémentaires recensés |
| 4 | Gestion et partage des clés API | D39 à D50 validées |
| 5 | Chiffrement et sécurité du coffre | D51 à D60 validées |
| 6 | Fournisseurs, modèles et routage | D61 à D77 validées |
| 7 | Files et ressources matérielles | Mac Studio seul selon D73. D78 à D123 validées, développement progressif selon [D124](01-decisions.md#d124) |
| 8 | Audit et traçabilité | Approfondir D16 et D19 à D21 |
| 9 | Consommations, quotas et budgets | Approfondir D17, D20 à D21 et D49 à D50 |
| 10 | Persistance et migrations de données | Appliquer D67 sans réplication des valeurs héritées |
| 11 | API, SDK et CLI | Approfondir D09 à D12 |
| 12 | Administration | Préciser les services pilotables et le redémarrage administratif selon D82 |
| 13 | Sauvegardes et récupération | À instruire |
| 14 | Migration et compatibilité | À instruire |
| 15 | Qualification et déploiement | À instruire |

## Complément du 24 décembre 2026 · Inférence partagée

Le [planning consolidé et les critères de sortie](06-inference-partagee.md) rattachent la demande Paseo aux phases existantes. Le tableau des phases décrit la conception. Les livraisons partielles et les critères de sortie sont suivis séparément ci-dessous.

| Phases | Travaux associés |
|---|---|
| 1 à 7 | CM01–04, CM07 et CM11 · État installé, isolation, capacité, admission et routage |
| 8 à 10 | CM03, CM05 et CM09 · Identités, audit, quotas, persistance et annulation |
| 11 et 12 | CM06, CM08–10 · Compatibilité HTTP, pilote Paseo, supervision et option ACP |
| 13 à 15 | Sauvegarde, retour arrière et douze scénarios de qualification transversaux |

## Point de livraison du 24 décembre 2026

**1.4.2rc1 en observation. Publication différée.** Le [bilan de qualification](06-inference-partagee.md#bilan-de-qualification) couvre deux files successives. La nouvelle politique ne couvre pas encore une journée complète.

| Lot | Déjà réalisé | Reste à qualifier ou développer |
|---|---|---|
| CM01 | Consolidation du code installé, contrat v2, profil Nano et récupération facultative | Réconcilier les branches, figer le candidat, tester les distributions et le retour arrière |
| CM02 | Lecture de la télémétrie oMLX et attente en mode `wait` | Examiner l’annulation de 180 s, observer un cycle complet, qualifier la pression mémoire |
| CM03 | Jetons dédiés, passerelle HTTPS et [réexamen D13–D38](07-cm03-identites.md) | Adaptateurs Identity et Policy, isolation, révocation, délégation et mémoire facultative |
| CM04 | File partagée, priorités, vieillissement et affinité | Implémenter la preuve D94, appliquer les cinq rangs D95, appliquer la conversion D96, implémenter les délais D97, protéger les départs D98, compter l’attente mémoire D99, mesurer le temps moteur D100, appliquer la fenêtre D101, partager les durées D102, appliquer la marge plafonnée D103–D104, tester 15 % avec un plafond de 30 s (D105), appliquer les dérogations par ressource (D106), gérer l’héritage indépendant (D107), appliquer les réglages dès la prochaine admission (D108), limiter les lots en nombre et en temps moteur (D109), tester 5 demandes ou 120 s (D110), appliquer la règle de reprise (D111), identifier la demande écartée à chaque admission (D112), plafonner les reports par demande et par lot (D113), tester deux reports (D114), gérer les dérogations indépendantes aux trois limites (D115), appliquer les nouvelles limites dès la prochaine admission (D116) et vérifier la réserve de mémoire avant tout départ en parallèle (D117). Appliquer le pourcentage et le plancher configurables (D118). Tester 10 % avec un plancher de 8 Gio (D119). Vérifier aussi le plafond effectif d’oMLX (D120). Invalider les mesures selon D121. Tester une validité de 1 s (D122). Lire les mesures à la demande (D123). Préciser les budgets par ressource |
| CM05 | Coordination SQLite et récupération temporaire de certaines réponses | Reçus durables, réconciliation après panne et annulation par propriétaire |
| CM06 | JSON et embeddings en 1.4.2, SSE texte testé sur Nano, Qwen et HTTPS en 1.5 isolée | Révocation par session, coupures réelles, outils et compatibilité étendue |
| CM07 | Alias et sélection explicite du modèle | Routage par profil et justification des choix |
| CM08 | Pont Paseo ACP local, cinq modèles, plafond demandé de 4 096 tokens | Valider le poste distant et les usages avec outils |
| CM09 | Monitor en direct, historique, filtres, graphiques et statistiques API | Couvrir les abandons avant admission, approfondir mémoire, alertes et administration |
| CM10–11 | Périmètre étudié | Agent autonome facultatif et coordination entre moteurs |

## Plan de travail 1.5

**26 décembre · [Agents et mémoire](qualification-cm01-cm02.md#agents-universrobot-et-pics-mémoire).** Les 122 transports se répartissent entre Blaise (63), la publication de Tommy (28), le tri média (16), Vision (10) et l’analyse de Tommy (5). Pic physique du processus de 50,22 Gio depuis son démarrage. Pics KV et décodage individuels encore inconnus. Priorité au test isolé de la route Blaise et à la mesure par requête avant CM04. Aucun changement sur le Studio.

**25 décembre 2026** — [CM01 et CM02, comparaison des distributions](qualification-cm01-cm02.md). Les 24 contrôles hors ligne passent sur la copie 1.5. Le lecteur historique de 1.4.2rc1 reste à corriger. Le [contrôle passif du Studio](qualification-cm01-cm02.md#observation-du-mac-studio) confirme les sept liaisons. Le [rapprochement du 26 décembre](qualification-cm01-cm02.md#attribution-du-26-décembre-2026) attribue les 122 fins restantes à UniversRobot. Avant CM04, qualifier la coordination des deux files, TLS, la fraîcheur et les pics mémoire.

**25 décembre 2026** — [Premier parcours CM03 vérifié hors ligne](bilan-1.5.md). Le tableau de livraison du 24 décembre reste un relevé historique. Les scénarios de référence CM02 et CM04 restent séparés de la file active.

Le candidat 1.4.2 reste distinct. La branche 1.5.0.dev0 inclut les plafonds de 16 384 tokens pour Nano et Qwen dans sa configuration exemple et les délais de 120, 360 et 550 secondes. La production conserve ses plafonds de 8 192. La qualification SSE technique ne valide pas les droits individuels.

| Ordre proposé | Livraison | Critère de passage |
|---|---|---|
| 1 · CM03 | Contrats pour clients techniques et sessions humaines, adaptateurs CortexIdentity et CortexPolicy côté hôte, règles d’accès aux modèles côté plateforme | Scénarios A à C, compatibilité sans les modules facultatifs, refus si un contrôle requis manque |
| 2 · CM03 et CM04 | Résolution du projet, de l’environnement et de la délégation avant transmission. Traiter [D94](01-decisions.md#d94) séparément de l’autorisation. | Scénarios D et F, contrôle après attente et E93–E94 sans libération prématurée du bail |
| 3 · CM03, CM05 et CM06 | Reçus isolés, révocation pendant le SSE, annulation et traitement des états incertains | Scénarios B et D, isolation avec jeton partagé et absence de rejeu |
| 4 · CM03 et CM09 | Audit pseudonymisé, filtrage des vues et des compteurs. Parcours CortexMemory facultatif côté hôte. | Scénarios B, C et E. Tester avec et sans mémoire, sans afficher de contenu métier |
| 5 · Qualification | Vérifier les distributions et le manifeste de l’hôte avant tout pilote Identity. Tester interruption HTTPS et restauration. | Scénario G pour la livraison intégrée. Ne pas conditionner la livraison autonome à l’installation de CortexMemory |

Les [scénarios A à G](07-cm03-identites.md#critères-de-sortie-cm03) servent de critères de sortie. La 1.6 poursuit les interfaces étendues, le routage et les pilotes. Les lots ultérieurs restent optionnels.

## Jalons de la plateforme complète

1. **Cadrage** — Terminer les arbitrages, lever les contradictions, faire valider le cahier des charges et obtenir l’accord d’implémentation.
2. **Isolation** — Prouver la séparation des organisations, projets et environnements avec comptes et fournisseurs fictifs. Le jeton historique reste limité au local.
3. **Coffre et audit** — Valider la rotation, la révocation, la restauration, l’absence de fuite, la persistance des reçus et la séparation des actions administratives.
4. **Simulation** — Vérifier budgets concurrents, ordonnancement, non-rejeu des résultats incertains et compatibilité des clients existants.
5. **Pilote réel** — Uniquement sur autorisation distincte après validation des jalons précédents. Définir les données et le budget autorisés. Aucune publication sociale.
6. **Migration** — Valider le retour arrière et les contrôles de disponibilité avant une mise en service progressive.

### CM04 · 27 décembre 2026

Première sélection commune à la simulation et au mode séquentiel avec SQLite privé dans la copie 1.5. [Procédure et limites](../../outputs/studio-sync/sse-1.5/docs/studio-qualification.md#cm04-simulation-and-sequential-execution). Reste à raccorder les entrées de confiance CM03, les temps moteur réels et les réglages administratifs, puis à comparer les décisions sur un trafic représentatif. La file de production reste inchangée. [Qualification Studio](qualification-cm01-cm02.md#contrôle-passif-du-studio-le-27-décembre-2026).

### CM03 et administration de CM04 · 27 décembre 2026

Raccordement réalisé pour le propriétaire séquentiel isolé. Les droits proviennent de HostSessions et le modèle physique du catalogue serveur. Les paramètres TOML sont relus à la sélection et après attente SQLite. [Procédure](../../outputs/studio-sync/sse-1.5/docs/studio-qualification.md#cm03-sessions-and-cm04-administration). Restent les routes HTTP et SSE, la mesure du temps moteur et la comparaison sur charge représentative. Aucun déploiement.

### CM04 · Passerelle et Monitor du 27 décembre 2026

[Parcours HTTP et SSE et interface opérateur](bilan-1.5.md#cm04--routes-et-administration-graphique-du-27-décembre-2026) disponibles sur activation explicite dans la copie 1.5. Prochaines validations sur charge représentative, observation de la présélection et rapprochement avec le temps moteur réel. CM02 reste ouvert sur le Studio.

### CM04 · 28 décembre 2026

[Comparaison et statistiques de présélection](bilan-1.5.md#présélection-et-comparaison-cm04-du-28-décembre-2026). Prochaine qualification sur les coûts de transition, les délais de file effectifs et les intervalles moteur corrélés. Maintenir le séquentiel. Aucun changement de production.

### CM04 · Transitions et expirations du 28 décembre 2026

[Simulation calibrée](bilan-1.5.md#cm04-avec-coûts-de-transition-et-expirations--28-décembre-2026) et [rapprochement passif de 761 tentatives](qualification-cm01-cm02.md#coût-des-transitions-et-attente-du-27-décembre-2026). Reste à expliquer le temps hors chat et chargement et à qualifier les évictions d’inactivité avant de modifier les délais ou les priorités. Aucune activation en production.

### CM04 · Contention soutenue du 28 décembre 2026

[Résultats de simulation](bilan-1.5.md#cm04-sous-contention-soutenue--28-décembre-2026). Mesurer l’effet d’une protection avant échéance sur les expirations par projet avant tout changement de politique. [Corrélation veille et durées](qualification-cm01-cm02.md#origine-du-résidu-et-inactivité-du-27-décembre-2026). Ne pas corriger le temps facturé à partir du seul journal de veille. Maintien du mode séquentiel sans déploiement.

### CM04 · Évaluation des trois protections

[Comparaison et validation séparée](bilan-1.5.md#cm04--comparaison-des-protections-sous-forte-contention). Les trois protections initiales ne réduisent pas les expirations en moyenne. Garder la variante de départage C2 en simulation, tester d’autres répartitions de charge et mesurer les écarts par projet et modèle. Aucune activation dans la passerelle. Suite de 1 042 réussites et 19 tests ignorés.

### CM04 · Admission expérimentale

[Comparaison sur quatre répartitions](bilan-1.5.md#cm04--répartition-de-charge-et-régulation-en-entrée). Sur 960 simulations, C2 présente un faible gain moyen sous contention, variable selon la répartition. La régulation à 100 % du délai réduit la file mais aussi le nombre de demandes servies dans les quatre répartitions sous contention. Garder CM04 inchangé. Prochaine simulation avec seuils variables et relances temporisées, en contrôlant le service par projet et par modèle.

### CM04 · Résultat des relances temporisées

[Seuils et équité](bilan-1.5.md#cm04--seuils-et-relances-de-c2). Le meilleur réglage régulé testé (150 %, 45 s) perd 5,01 demandes servies sur 1 370 face à C2 seul sous contention. Garder CM04 inchangé. Avant toute activation, vérifier la robustesse sur d’autres profils historiques et réduire les pertes par couple projet et modèle.

### CM04 · Comparaison des mécanismes adaptatifs

[Bilan des 1 080 simulations](bilan-1.5.md#cm04--régulation-adaptative-et-protections-croisées). La régulation adaptative avec relances progressives gagne 3,7 demandes servies sur 1 370 en moyenne mais impose 1 331 tentatives supplémentaires et pénalise certains petits projets. Conserver CM04 inchangé. Tester un plafond de relances et contrôler le service des couples minoritaires sur plusieurs journées.

### CM04 · Validation sur quatre profils historiques

[Plafond et protection par service obtenu](bilan-1.5.md#cm04--plafond-de-relances-et-service-obtenu-sur-quatre-journées). Les 1 440 simulations confirment la réduction des relances mais aucune variante régulée ne dépasse C2 seul en moyenne sur chaque journée. Maintenir CM04 inchangé. La validation sur les véritables arrivées par projet reste ouverte.

### CM04 · Comparaison directe et observation passive

[Résultats et protocole](bilan-1.5.md#cm04--comparaison-directe-avec-c2-et-observation-du-studio). C2 gagne 0,085 point sur les trois profils de validation sous contention simulée. Aucun départage observable sur 3 064 premières admissions archivées. Garder CM04 comme référence, sans activation de C2. Reprendre sur une fenêtre de contention naturelle avec état de sélection exploitable.

### CM04 · Observateur parallèle

[Qualification à état identique](bilan-1.5.md#cm04--observation-parallèle-à-état-identique). Comparateur facultatif disponible dans la copie 1.5, 75 divergences sur 25 658 décisions simulées, aucune entre projets ou rangs différents. Source SQLite aval insuffisante sur le Studio. Mesurer le coût de capture dans la passerelle isolée avant toute observation réelle en amont. Maintien désactivé.

### CM04 · Coût de l’observateur

[Banc HTTP et SSE](bilan-1.5.md#cm04--coût-de-lobservation-et-raccordement-studio). 512 comparaisons sur 512 demandes instrumentées en passerelle isolée. Surcoût P95 moyen de 0,56 ms en série et 2,35 ms en rafales de huit. Raccordement facultatif prêt pour une passerelle 1.5, absent du Studio 1.4.2rc1. Qualification matérielle et résidence multimodèle à poursuivre avant activation.

### CM04 · Mesures sur le Mac Studio

[Passerelle isolée et résultats](bilan-1.5.md#cm04--passerelle-isolée-sur-mac-studio). 1 152 captures comparées sur 1 152 attendues. À 1 024 intervalles et huit demandes concurrentes, +84,07 ms au P95. Le calcul du temps moteur domine le profilage du comparateur. Optimiser les intervalles séquentiels et vérifier les décisions avant toute activation. Le laboratoire reste installé et arrêté.

### CM04 · Calcul séquentiel optimisé

[Validation du calcul et nouveau banc Studio](bilan-1.5.md#cm04--optimisation-du-temps-moteur-et-validation-sur-le-studio). 531 191 décisions inchangées en relecture. Sur les 2 304 requêtes du nouveau banc, le surcoût P95 moyen à 1 024 intervalles par rafales de huit passe de 84,07 à 10,53 ms. Vérifier la dispersion avant activation. Production inchangée.

### CM04 · Stabilité et surcharge

[20 paires par profil et surcharge prolongée](bilan-1.5.md#cm04--stabilité-du-p95-et-surcharge-prolongée). Surcoût médian du P95 en rafales de 2,72 ms, maximum de 25,74 ms. Le consommateur reprend après blocage mais la capture cesse au-delà de 4 096 intervalles bruts. Corriger ce seuil sur l’historique utile, reproduire la charge avec témoin et rechercher les pointes de deux secondes avant activation.

### CM04 · Plafond utile et diagnostic système

[Contrôle des fenêtres et surcharge avec témoin](bilan-1.5.md#cm04--historique-utile-et-diagnostic-des-pauses). Les intervalles expirés ne bloquent plus la comparaison. Retour automatique après réduction de fenêtre confirmé sur le Studio. Les cinq pointes proches de deux secondes coïncident avec la veille macOS, y compris sans observation. Aucun ajustement automatique du temps moteur. L’observation reste désactivée en production.

### CM04 · Préparation de la bascule

[Plan et répétition sur le Studio](cm04-migration-studio.md). Sauvegarde et retour applicatif vérifiés en laboratoire. Conserver la production en 1.4.2rc1. Préparer le raccordement passif en amont, la coexistence des clients historiques et CM03 et la preuve d’identité des décisions avant tout changement réel.

### CM04 · Observation du frontal

[Présélection passive vérifiée sur le Studio](cm04-migration-studio.md#présélection-passive-du-frontal-historique), désactivée par défaut. Prochaine étape en laboratoire, vérifier les associations clients et projets, la fraîcheur de la résidence et la visibilité de la file avant bail. Production maintenue en 1.4.

### CM04 · Capture avant bail

[Qualification isolée sur le Studio](cm04-migration-studio.md#cm04-avant-attribution-du-moteur). 94 tests réussis. Capture complète du groupe SQLite jusqu’à 256 lignes, ordre préservé sur douze demandes concurrentes. Associations de projet et résidence testées avec des données synthétiques. Reste à relier les sources fiables et l’historique moteur aux décisions successives, puis à mesurer le coût sous verrou avant toute activation.

### CM04 · Historique et contention

[Mesures sur le Studio isolé](cm04-migration-studio.md#cm04-sous-contention-avec-historique). Sessions vérifiées, résidence horodatée simulée et temps fournisseur raccordés dans le banc. 256 comparaisons sur 256 attendues. À 24 concurrents et 256 demandes, surcoût médian SQL de 0,59 ms et préparation après transaction de 1,95 ms. Optimiser ces deux étapes avant tout pilote réel.

### CM04 · Optimisation de la capture mixte

[18 432 tentatives sur le Studio isolé](cm04-migration-studio.md#cm04-sous-charge-mixte-après-optimisation). Médianes SQL et préparation réduites de 31,7 % et 31,9 %. La médiane du gagnant avec attente augmente de 1,89 ms. Décomposer les temps de verrouillage avant le pilote.

### CM04 · Diagnostic de l’attente

[Décomposition sur le Studio](cm04-migration-studio.md#cm04--origine-du-délai-supplémentaire). Écart médian reproduit à +1,88 ms. La hausse se concentre dans les reprises du verrou POSIX. Le contrôle à ordre fixe montre un coût de lecture des lignes différées chez les non-gagnants. Tester leur récupération par le gagnant seul avant de toucher aux délais de reprise.

### CM04 · Lecture en deux temps

[Comparatif sur le Studio](cm04-migration-studio.md#cm04--lecture-sql-en-deux-temps). Seul le gagnant complète les lignes différées. Sur la série complète de 12 288 tentatives, médiane gagnante de 36,33 à 33,40 ms. Deux séries interrompues sur contrôle de capture, dont une avec tendance inverse. Confirmer la stabilité et diagnostiquer les captures incomplètes avant tout pilote.

### CM04 · Stabilité et fraîcheur

[48 blocs sur le Studio](cm04-migration-studio.md#cm04--stabilité-sur-48-blocs). 1 535 comparaisons sur 1 536. Un rejet pour télémétrie périmée après divergence des horloges. Reprise avec un échantillon frais vérifiée. Gain médian regroupé de 4,8 %, gain P95 incertain. Distinguer veille et ajustement horaire avant toute décision de déploiement.

### CM04 · Veille et stabilité du P95

[Trois horloges sur 64 blocs](cm04-migration-studio.md#cm04--trois-horloges-et-p95-sur-64-blocs). Les cinq rejets de fraîcheur observés coïncident avec la veille. P95 gagnant de 81,87 à 80,75 ms, gain non établi. Maintenir la limite de 5 s et qualifier séparément l’expiration du verrou survenue pendant la première exécution du bloc 39.

### CM04 · Reprise après réveil

[Qualification du verrou et de la reprise](cm04-migration-studio.md#cm04--verrou-et-reprise-automatique-après-réveil). Trois reprises automatiques sur trois veilles naturelles, 1 023 comparaisons sur 1 024 attributions. Les 48 demandes maintenues au-delà du délai ont expiré sans bail. Conserver les seuils de 2 s et 5 s. Si le retrait expire également, une ligne sans jeton peut subsister jusqu’à expiration du bail d’attente. Qualifier un nettoyage anticipé sûr avant le pilote.

### CM04 · Retrait anticipé

[Qualification du nettoyage sur le Studio](cm04-migration-studio.md#cm04--nettoyage-anticipé-des-demandes-abandonnées). Trois retraits en 3,50 à 9,69 ms après libération du verrou. Ordre et équité préservés sur le témoin de 24 demandes. Repli sur expiration naturelle lorsque la preuve ou le verrou manque. Activation limitée au laboratoire.

### CM04 · P95 sous forte contention

[72 blocs sur le Studio](cm04-migration-studio.md#cm04--nettoyage-sous-forte-contention). 4 608 retraits, 864 demandes légitimes servies une fois en FIFO avec nettoyage. P95 d’attente de 1 554 ms contre 1 575 ms à expiration naturelle, écart incertain. Couverture de l’observateur insuffisante en arrivée simultanée. Qualifier les échéances individuelles et les lignes en cours de retrait avant le pilote.

### CM04 · Échéances individuelles et abandons confirmés

[Qualification isolée du Studio](cm04-migration-studio.md#cm04--échéances-individuelles-et-abandons-confirmés). 1 677 comparaisons sur 1 680 admissions analysées, dont 288/288 en arrivée simultanée avec nettoyage. P95 d’attente de 1 584 ms. Trois suspensions de comparaison après veille et deux blocs témoins incomplets. Avant pilote, expliquer les échecs des témoins et mesurer le surcoût par alternance des versions.

### CM04 · Alternance et diagnostic des témoins

[60 blocs terminés au Studio](cm04-migration-studio.md#cm04--alternance-et-diagnostic-des-témoins). Les deux symptômes sont reproductibles par expiration du verrou, sans preuve historique définitive. Hors veille, P95 d’attente supérieur de 130 ms face à la capture désactivée et de 39 ms face à la version précédente, ce dernier écart restant incertain. Mesurer les reprises et le délai entre deux services avant pilote.

### CM04 · Relances et passage de relais

[48 blocs isolés sur le Studio](cm04-migration-studio.md#cm04--relances-et-passage-de-relais). Hors veille, écart de P95 de +65 ms en relance naturelle et +50 ms avec tirages communs. Les temporisations représentent environ 88 % du délai de relais. La cause exacte des 130 ms historiques reste indéterminée. Tester un réveil FIFO ciblé avec repli temporisé et suivre les coûts de libération et d’admission avant pilote.

### CM04 · Réveil ciblé FIFO

[48 blocs isolés sur le Studio](cm04-migration-studio.md#cm04--réveil-ciblé-fifo). P95 naturel de 1 638 à 626 ms, FIFO respecté sur 1 152 services et secours vérifié sans notification. Prototype limité à un processus. Qualifier les annulations en tête, le partage interprocessus et les charges déséquilibrées avant pilote.

### CM04 · Réveil entre processus

[46 blocs privés au Studio](cm04-migration-studio.md#cm04--réveil-entre-processus-et-annulations-en-tête). 22 annulations sans démarrage, 1 082 services en ordre FIFO. Hors veille, P95 de 1 519 à 386 ms sous charge 18/4/2. Les trois projets progressent. Qualifier la perte d’un processus et la charge continue avant raccordement HTTP/SSE.

### CM04 · Résilience et passerelle ciblée

[Studio isolé, HTTP et SSE](cm04-migration-studio.md#cm04--résilience-et-passerelle-ciblée). 11 reprises sur 12 après arrêt brutal, une expiration du survivant pendant une veille avec bail de 1 s. Les poids moteur sont respectés sur 14 090 services simulés. Réveil ciblé raccordé à la passerelle ASGI privée. Avant pilote, qualifier la veille avec les paramètres de déploiement et la charge prolongée sur les routes.

### CM04 · Reprise et endurance HTTP/SSE

[Studio isolé, paramètres de déploiement](cm04-migration-studio.md#cm04--reprise-et-endurance-httpsse). Deux veilles naturelles franchies sur 90 cycles. Réconciliation requise à expiration du bail actif de 60 s. 2 535 réponses valides sur 120 s actives, P95 JSON de 448 ms et SSE complet de 414 ms. Examiner les pics jusqu’à 4,81 s, dont un SSE de 2,96 s sans anomalie d’horloge détectée.
