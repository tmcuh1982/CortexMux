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
