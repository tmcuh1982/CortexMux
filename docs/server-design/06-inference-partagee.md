# Inférence partagée entre applications et intégration de Paseo

[Étude](README.md) · [Feuille de route](05-roadmap.md) · Relevé du 24 décembre 2026, heure du Studio

**Suivi de qualification et planification.** Les 124 décisions incluent le démarrage local de CM03 selon [D124](01-decisions.md#d124). Les versions, tickets et priorités ci-dessous sont proposés pour le cadrage. Aucun déploiement, accès supplémentaire ou développement n’est autorisé par cette note.

## Bilan de qualification

**Décision du 24 décembre 2026 à 14 h 34 CET — conserver 1.4.2rc1 en observation.** Fenêtre du 23 à 14 h 34 min 46 s au 24 à la même heure. Lecture des événements SQLite par identifiant de file, puis rapprochement avec les compteurs CM09. Les premières mesures précèdent la bascule. Les bornes des événements ne prouvent pas une disponibilité continue.

| Mesure | Ancienne file | CM02 en mode `wait` |
|---|---:|---:|
| Premier et dernier événements observés | 23 à 16 h 58 – 24 à 08 h 58 | 24 à 09 h 08 – 14 h 33 |
| Identifiants distincts | 162 | 146 |
| Dernier événement de fin d’inférence | 149 | 145 |
| Dernier événement d’échec | 6 | 0 |
| Annulations | 6 | 1 |
| Bail récupéré | 1 | 0 |
| Signaux de pression mémoire | 6 | 0 |
| Reprises programmées | 4 | 0 |

Deux demandes anciennes ont chacune subi trois refus mémoire. Les quatre reprises expliquent l’écart entre dix événements d’échec et six identifiants terminant en échec. Sous CM02, 145 admissions, 145 démarrages et 145 fins ont été enregistrés, sans démarrage multiple par identifiant. Sur les seules demandes admises, le 95e centile du délai entrée–admission vaut 34 ms et le maximum 130 ms. Ces chiffres excluent la demande annulée.

**Attente à examiner.** De 10 h 28 min 07 s à 10 h 31 min 07 s, une demande Qwen a attendu 180 s avant annulation. Les 171 sondes ont signalé une activité externe. Aucune admission ni transmission enregistrée pour cette demande. Aucun reçu associé ne permet de déterminer le client ou la cause de l’annulation. La prochaine fin observée date de 10 h 41 min 21 s. Ces éléments ne prouvent ni un interblocage ni la disponibilité continue du moteur.

**Couverture API partielle.** Les compteurs commencent à 09 h 20. Les 43 appels attribués correspondent tous à des identifiants de file. Leurs 41 succès et deux troncatures ne se généralisent pas aux 24 heures. Une fin moteur peut produire une erreur API.

| Usage anonymisé | Résultat observé |
|---|---|
| Traitement structuré | 32 succès, deux agents identifiés |
| Client chat et recherche vectorielle | Un chat et un appel embeddings réussis |
| Pont ACP local | Sept succès sur cinq modèles |
| Pont ACP distant | Deux sorties limitées à 1 024 tokens, Nano puis Qwen |

Le premier incident a été confirmé après coup. À 14 h 33, le second a produit `output_truncated`. Le serveur renvoie HTTP 422 pour une troncature chat vérifiée. Le pont local demande 4 096 tokens et termine le tour ACP avec `max_tokens` sans conserver le texte incomplet ni rejouer la demande. Le plafond distant de 4 096 reste à vérifier. CM09 affiche le motif et le plafond, les routes, les agents déclarés et les volumes par API. Les intervalles du graphique sont alignés sur l’horloge avec infobulles et repères horaires.

### Avant publication

1. Observer 24 h sur un candidat stable. Le premier événement CM02 date du 24 à 09 h 08 min 57 s et le dernier correctif serveur a été activé vers 14 h 27. Pour inclure ce correctif, refaire le bilan le 25 après 14 h 30 CET au plus tôt, en vérifiant la continuité des données.
2. Examiner l’attente externe de 180 s. Reproduire hors production l’attente, l’annulation et la reprise sans double transmission. Vérifier la concurrence entre plusieurs clients et la pression mémoire.
3. Vérifier les cinq modèles sur le poste distant, le plafond effectif, les reçus et la gestion des troncatures. Ne pas rejouer les appels historiques.
4. Réconcilier les sources et la documentation, figer la version, exécuter les contrôles du paquet, vérifier les deux distributions et la restauration avant de publier. Les 870 tests réussis et 10 ignorés du dernier passage local ne couvrent pas les scénarios réels ci-dessus.

## Incident du 23 décembre

Le journal oMLX du Studio montre deux changements de modèle en moins d’une minute.

| Heure locale | Observation |
|---|---|
| 23 h 39 min 03 s à 07 s | oMLX évince Nano et termine le chargement d’Inkling. |
| 23 h 39 min 26 s | Refus de charger Nano. Les 18,52 GB occupés et les 45,61 GB estimés font 64,13 GB, soit 11,00 GB au-dessus du plafond dynamique de 53,13 GB. Unités du journal. |
| 23 h 39 min 28 s à 29 s | oMLX évince puis décharge Inkling. |
| 23 h 39 min 37 s | Nano est chargé. Onze secondes séparent le refus du chargement réussi. |

Le journal prouve la concurrence mémoire et la possibilité d’un chargement ultérieur. Il ne prouve ni l’identité du client ni le succès de la génération initiale. La file centrale ne contient aucun événement dans la fenêtre locale 23 h 38 min 50 s à 23 h 39 min 50 s. Cela ne permet pas d’exclure un travail commencé plus tôt. Les identifiants disponibles ne permettent pas de relier formellement les deux journaux.

Au relevé initial, deux chemins coexistaient. Le client distant de traitement structuré cible le relais CortexMux sur le port 18787. Le fournisseur oMLX d’OpenCode sur le Mini cible le port 18081 du Studio, dont le relais transmet directement au port 8081. Ce chemin contourne la file SQLite. Il reste à déterminer quels agents et sessions l’utilisent. Le relais CortexMux installé est actuellement limité à Ethernet, contrairement à l’outil à deux liaisons du dépôt. Ce constat est distinct du refus mémoire.

**Priorité opérationnelle** — Inventorier tous les chemins et rendre les admissions observables avant d’ajuster les délais. Une priorité attribuée par CortexMux ne régule pas un client qui le contourne.

## État initial avant consolidation

Relevé en lecture seule sur le Mini et le Studio. Aucune inférence de test. Comparaison avec le dépôt au tag v1.4.1 et les modifications locales en cours.

| Domaine | Disponible et limites | Référence et suite |
|---|---|---|
| Serveur | Santé OK, contrat 2, version affichée 1.4.0, 64 requêtes HTTP simultanées au maximum, attente incluse. Le code de la file et du client MLX correspond octet pour octet au dépôt local. Le serveur installé diffère du fichier de travail. | [API actuelle](../server.md), CM01. Ne pas réinstaller aveuglément le wheel 1.4.1. |
| Catalogue | Sept alias observés dont nano, qwen, inkling, gemma, gemma-uncensored, embedding et qwen-image-2.1. Nano déclare chat, complétion et structuré, Think explicite limité à false. Inkling déclare aussi la vision. Le fichier server_contracts.py installé correspond à la copie locale modifiée pour 0.8.7. | D61–D77, CM01 et CM07. Le tag 1.4.1 ne contient pas ce profil Nano. |
| File | SQLite, groupe studio, un travail actif par groupe. Priorités interactive, normale et arrière-plan, vieillissement toutes les 30 s, affinité à rang égal, limites de lot de 8 ou 60 s. Délai de file 300 s, total 600 s par défaut. Surveillance externe désactivée, aucun budget de sonde configuré. | [File actuelle](../inference-queue.md), D05, D17–D18, D78–D93. CM02 à CM05. Les 64 places HTTP ne sont pas 64 inférences. |
| Historique | 5 000 événements retenus du 18 au 24 décembre, tous de rang 1. Dix événements de pression mémoire, huit reports et huit reprises planifiées, un événement incertain. Fenêtre tronquée, plusieurs événements par travail. | CM02 et CM09. Impossible d’en déduire un taux d’échec par client ou des paires appel/reprise. |
| Reprise | Deux attentes par défaut de 15 puis 60 s avec variation de 20 % pour certains refus explicites. Le client reconnaît le message de plafond dynamique. Les flux et outils excluent cette reprise. Les interruptions ambiguës peuvent bloquer le groupe en attente de vérification. | D88–D93 décrivent une cible plus complète. Distinguer refus avant génération, abandon en cours et limite statique. CM04. |
| Durabilité | SQLite conserve coordination, baux et événements. Le corps reste dans le processus. Historique de 1 024 identifiants en mémoire. Le Studio et le client de traitement structuré contiennent déjà la récupération facultative des réponses structurées terminées, hors captures privées, au plus 64 réponses de 256 Kio pendant 5 min. | CM01 et CM05. Ce cache ne survit pas à un redémarrage. La récupération exige la clé originale et une entrée d’audit encore présente. |
| Identité et exploitation | Jeton partagé, reçus et commandes locales de file. Il manque l’isolation par application et session, les quotas attribuables, l’annulation par propriétaire et le tableau de bord multi-client. | D13–D21, D39–D60, phases 8 à 13. CM03, CM05, CM09. |

Points de contrôle dans le dépôt — [file](../../src/cortexmux/queue.py), [transport MLX](../../src/cortexmux/providers/mlx/client.py), [API](../../src/cortexmux/server.py), [catalogue](../../src/cortexmux/server_contracts.py). Les différences locales doivent être revues et figées avant toute migration.

## Interfaces au relevé initial

**oMLX 0.8.7** — Version confirmée dans le runtime du Studio. Le [correctif amont Nano](https://github.com/jundot/omlx/releases/tag/v0.8.7) concerne notamment les longs prompts. Il ne garantit pas la coexistence de deux modèles. Le code installé de GET /v1/models/status expose final_ceiling, current_model_memory et des états par modèle (chargé, chargement, épinglage, estimations, taille observée). La lecture sans authentification a répondu 401. Qualifier avec un accès minimal la fraîcheur, les unités, la portée et les écarts entre estimation et occupation. Les statistiques administratives agrègent aussi des requêtes actives. Aucun de ces compteurs ne prouve à lui seul l’admission d’une requête précise. Cache KV, contexte, consommation externe et réserves exigent une marge qualifiée. Une mesure absente ou périmée ne vaut jamais zéro.

Le code oMLX expose des commandes de chargement et déchargement ainsi que Responses. Une commande manuelle peut affecter des flux actifs. Conserver D88, laisser oMLX décider des évictions, préserver les modèles épinglés et les plafonds. Toute capacité de pilotage actif exige une décision distincte. Ne pas transmettre les droits d’administration du moteur aux applications.

**Contrat HTTP** — Le [contrat v2](../server.md#http-api) fournit models, chat/completions, completions, embeddings et des routes propres pour structuré, vision et images. Le chat accepte l’historique texte system/user/assistant fourni par le client. Le schéma strict refuse les paramètres inconnus et le streaming. Le catalogue ne promet aucun outil. Responses, SSE, résultats d’outils, contenus multimodaux au format OpenAI, erreurs et annulation compatibles restent à qualifier ou à développer. La présence d’une route côté moteur ne la rend pas disponible à travers CortexMux.

**Paseo** — CLI et serveur installés en 0.19.3, SDK ACP du serveur 0.17.1, protocole v1. Le schéma installé accepte un fournisseur personnalisé avec extends acp, label et command sous forme de tableau, conformément à la [documentation Paseo](https://paseo.sh/docs/providers/custom). Le fournisseur CortexMux était absent au relevé initial. Le pont ACP local est désormais actif. Les versions relevées sont celles des paquets locaux, sans garantie sur les autres postes.

1. **Voie A recommandée pour le pilote** — [Paseo avec OpenCode](https://paseo.sh/docs/providers/opencode), puis [fournisseur compatible OpenAI](https://opencode.ai/docs/providers/) vers la passerelle. OpenCode 1.19.6 utilise ici des identifiants physiques et un adaptateur compatible OpenAI. Capturer sur serveur factice les routes, noms de modèles, paramètres, enchaînements d’outils, délais et reprises réels avant de changer l’URL. Les agents existants gardent la gestion locale du projet.
2. **Voie B facultative** — Un client local cortexmux acp constituerait un agent complet. Le [protocole ACP](https://agentclientprotocol.com/protocol/overview) et le [cycle de conversation](https://agentclientprotocol.com/protocol/prompt-turn) couvrent initialisation, capacités, sessions, mises à jour, permissions et interruption. Prévoir JSON-RPC sur stdio, sorties protocole seules sur stdout, reprise et choix des modèles selon capacités négociées. Le processus doit résider sur la machine du projet. Les outils, fichiers et tests restent dans le périmètre autorisé, avec validation locale des chemins, liens symboliques et commandes. Seuls les extraits autorisés entrent dans le contexte. Évaluer cette voie après le pilote A, sans dépendance de la bibliothèque à Paseo.

## Lots proposés et critères de sortie

Identifiants de travail uniquement. Les phases de l’étude restent celles de la [feuille de route](05-roadmap.md). Les versions indiquent un ordre possible après autorisation. Les priorités de livraison sont distinctes des niveaux de priorité des requêtes.

| Ticket et version indicative | Module, dépendances et portée | Acceptation |
|---|---|---|
| CM01 · 1.4.2 · critique | Distribution et contrat v2. Inventorier les écarts Studio, Nano, récupération et clients directs. | Reconstituer en environnement isolé les sept alias, comparer les identités et empreintes, vérifier une récupération sans deuxième POST, mauvaise clé, expiration et redémarrage. |
| CM02 · 1.4.2 · critique | Observations oMLX en lecture seule, après CM01. Mesurer activité, plafond, modèles, KV si disponible et historique des chargements. | Comparer relevés autorisés et journaux. Simuler 401, mesures périmées, moteur occupé et absence de signal. Aucune mutation du moteur. |
| CM03 · 1.5 · critique | [Identités, politiques et mémoire facultative](07-cm03-identites.md) selon D13–D38, articulation avec D39–D60. Prérequis des pilotes multi-clients. | Deux applications et deux sessions isolées. Refuser accès croisé, usurpation de priorité et jeton révoqué. Vérifier les quotas, le masquage et le périmètre local du jeton historique. |
| CM04 · 1.5 · critique | Admission centralisée par ressource physique, après CM02–03. Réutiliser la file et l’affinité. Appliquer D78–D123. | Tests E78–E123, horloge simulée et scénarios 1 à 5 et 9 ci-dessous. Vérifier l’attente estimée, l’absence de famine sous charge admissible et de préemption. |
| CM05 · 1.5 · critique | Durabilité et annulation après CM03, conception commune avec CM04. Identité stable par client et demande, empreinte du contenu, reçus persistants, expiration, reprise et réservation atomique. | Même clé et même demande donnent un seul départ, contenu divergent refusé. Annulation en file sans départ. Après envoi, distinguer interruption confirmée et résultat inconnu. Scénarios 6, 7, 11 et 12. |
| CM06 · 1.5 puis 1.6 · haute | SSE de chat qualifié en environnement isolé. Intégrer les contrôles CM03–05 avant généralisation. Conserver v2. Compléter les outils, messages multitours, JSON, vision, paramètres, usage, erreurs et annulation. Traiter Responses selon le trafic requis. | Tests de contrat par route, fragments d’arguments, terminaison SSE, erreur après premier octet, historique, annulation et refus explicite des fonctions indisponibles. Aucun rejeu après transmission incertaine. |
| CM07 · 1.6 · haute | Catalogue et routage D61–D77 après CM01–03. Alias physiques et fonctionnels, profils mesurés, confidentialité et provenance du choix. | Modèle explicite respecté ou erreur motivée. Indisponibilité, alias obsolète, capacité manquante et interdiction de sortie cloud testés. Aucun changement silencieux. |
| CM08 · 1.6 · haute | Pilote A après CM06–07 et supervision minimale CM09. Configurer un client de test puis une application à la fois. | Conversation et développement multi-outils sur dépôt synthétique. Chaque appel corrélé à une seule admission. Zéro accès direct au moteur pendant le pilote. |
| CM09 · 1.5 puis 1.6 · haute | Supervision après CM02–03, enrichie par CM04–05. Vues par session, application, agent et modèle, file, activité, mémoire, changements, délais, tokens, erreurs, reprises et quotas. | Rapprocher compteurs et reçus. Tester pause, priorité, annulation et droits administratifs. Aucun secret ni contenu privé par défaut. |
| CM10 · 1.7 éventuelle · optionnelle | Agent ACP local après bilan CM08. Réutiliser SDK et API. | Scénario 10 avec autorisation et refus, interruption, restauration de session et test d’évasion du répertoire. Aucun droit fichier ou terminal implicite sur le Studio. |
| CM11 · ultérieur | Adaptateurs MLX, Ollama et autres moteurs après CM04–07. Regrouper ceux qui partagent la mémoire du Studio. | Deux moteurs concurrents sur une même machine respectent le même budget. Un moteur sans télémétrie reste en mode prudent. Extension à plusieurs hôtes soumise à D06 et D73. |
| CM11 · dernière intégration envisagée · optionnelle | [Jucee](08-jucee.md) sur le Studio, génération de texte et chat sans flux. | Valider le contrat réel, le modèle servi, les erreurs, les reçus et le budget partagé avant activation. Plusieurs Mac restent hors périmètre selon D73. |

## Matrice de qualification

D’abord sur simulateurs et données synthétiques, puis sur Studio isolé après accord. Pour chaque scénario, relever identité, décision, état de file, chronologie et nombre de tentatives physiques par demande. Comparer les temps d’attente médians et au 95e percentile, changements de modèle, refus mémoire et expirations à charge identique.

| Cas | Résultat attendu |
|---|---|
| 1. Inkling actif, Nano interactif | Attendre sans interrompre Inkling. Reproduire 64,13 contre 53,13 puis libérer la capacité. Une seule génération Nano. |
| 2. Nano actif, Qwen planifié | Conserver priorité et échéance de Qwen. Départ après disponibilité ou expiration motivée. |
| 3. Même modèle, plusieurs applications | Réutilisation du modèle dans les limites de lot, aucun mélange de résultats et aucune famine. |
| 4. Modèles incompatibles | Admissions successives sans forcer une éviction, y compris si un modèle est épinglé. |
| 5. Conversation pendant un benchmark | Laisser finir le travail actif, admettre l’interactif avant les travaux différés admissibles, puis vérifier leur progression. |
| 6. Déconnexion en génération | Rechercher le reçu, distinguer résultat disponible et état incertain. Aucun renvoi automatique. |
| 7. Redémarrage en attente | Restaurer uniquement les demandes non envoyées, encore valides et récupérables selon la politique de stockage. Isoler les envois incertains. |
| 8. Modèle indisponible | Attente bornée ou erreur explicite selon la politique. Aucun remplacement non autorisé. |
| 9. Baisse de mémoire | Réévaluer avant départ. Distinguer refus avant exécution et interruption en cours. Aucun relèvement du plafond. |
| 10. Plusieurs outils successifs | Lire, proposer une modification, demander autorisation et tester localement. Un refus empêche l’action et les doublons sont détectés. |
| 11. Réponse perdue après envoi | Couper avant puis après production du résultat. Récupérer si possible, sinon conserver l’incertitude sans deuxième exécution. |
| 12. Accès inter-applications | Interdire lecture, récupération, annulation et modification d’une demande étrangère, même avec son identifiant connu. |

## Arbitrages à préparer

- **Preuve de démarrage.** Appliquer [D94](01-decisions.md#d94) et vérifier [E94](03-requirements.md#e94) avant toute admission anticipée. Appliquer [D96](01-decisions.md#d96) aux anciens libellés.
- **Équité.** Appliquer les cinq rangs de [D95](01-decisions.md#d95) et vérifier [E95](03-requirements.md#e95). Configurer les trois délais de [D97](01-decisions.md#d97) et tester [E97](03-requirements.md#e97). Tester la protection [D98](01-decisions.md#d98) sous charge continue selon [E98](03-requirements.md#e98). Mesurer les attentes avant de fixer les seuils de vieillissement, les quotas et les limites de lot.
- **Persistance.** Arbitrer entre contenu chiffré à durée limitée et conservation côté client avec référence durable. La seconde option dépend du retour du client. Ne jamais supposer qu’une absence de reçu autorise un renvoi. Fixer la rétention des résultats et les conditions de réconciliation.
- **Compatibilité.** Déterminer le sous-ensemble OpenAI nécessaire au premier client, les besoins de Responses et la valeur ajoutée d’un agent ACP. Qualifier les alias proposés auto, coding, reasoning, translation, vision, fast et quality avant exposition.
- **Exploitation.** Décider du calendrier de retrait des accès directs et du sort des outils d’administration. Tout déchargement explicite nécessiterait de réexaminer D88. Aucun changement de plafond, de modèle ou de fournisseur sans autorisation.

## Migration et retour arrière proposés

1. **Avant intervention**, recenser applications, machines, tunnels, routes directes, politiques de reprise, versions et correctifs réellement installés. Conserver les distributions exactes, empreintes, configurations, services et références de secrets dans une sauvegarde privée. Prévoir une copie SQLite cohérente par sauvegarde native, restauration testée hors ligne. Ne jamais remplacer la base active ni son verrou.
2. **Hors production**, reproduire le contrat v2, conserver les identifiants de modèles et contrôler les changements de binding. Simuler les décisions avec des métadonnées anonymisées sans dupliquer les inférences. Mesurer les délais cumulés du client, du relais, de la file et du moteur.
3. **Après accord**, activer une seule application pilote avec identité dédiée. Vérifier les douze cas et la supervision avant chaque extension. Migrer ensuite par client. Ne retirer les anciennes routes qu’après validation des usages et d’un retour arrière. Conserver les opérations administratives hors de l’API d’inférence.
4. **En cas de doublon, accès croisé, dérive de modèle, panne ou régression au-delà des seuils convenus**, suspendre les nouvelles admissions concernées, laisser finir les travaux en cours et rapprocher les reçus. Revenir aux versions et routes sauvegardées pour les nouvelles demandes. En cas de migration incompatible, restaurer hors ligne dans une base distincte après rapprochement des travaux depuis la sauvegarde. Isoler toute demande incertaine. Recontrôler santé, catalogue, isolation et une requête synthétique autorisée avant réouverture.

## Relevé oMLX du 25 décembre 2026

Lecture seule vers 20 h 07 CET sur le Studio de 64 Gio. Le service actif passe de `launch-085.sh` à `launch-087.sh` et utilise `runtime-087`. Le lancement et `state/settings.json` indiquent `max_concurrent_requests = 1`. Le mode modèle unique est désactivé. La présence de plusieurs modèles en mémoire ne démontre pas des inférences simultanées.

Le dernier démarrage confirme la protection mémoire `balanced`. Dans `state/settings.json`, la protection du préremplissage est active, les seuils souple et dur valent 85 % et 95 %, et le plafond personnalisé vaut 0 (inactif). Dans `process_memory_enforcer.py`, le profil réserve 8 % de la RAM entre 3 et 8 Gio, soit environ 5,12 Gio ici. Le plafond dynamique dépend aussi des autres applications. Ces 5,12 Gio ne mesurent ni la mémoire libre ni le plafond instantané. Aucune inférence lancée, aucun réglage modifié.
