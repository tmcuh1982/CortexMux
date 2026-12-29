# CM01 et CM02 · Qualification du 25 décembre 2026

**Décision de travail** — Conserver la file séquentielle. La copie locale 1.5 réussit les 24 contrôles supplémentaires. La copie 1.4.2rc1 échoue sur neuf contrôles de date du lecteur historique. La [vérification passive du Studio](#observation-du-mac-studio) confirme le catalogue. La qualification mémoire reste ouverte.

## CM01 · Catalogue et récupération

Les deux distributions locales proviennent des copies de travail `baseline` et `sse-1.5` sous `outputs/studio-sync`, toutes deux à la révision `0f7ee0a` avec des modifications locales. La référence historique `4d33b76:src/cortexmux` correspond bien à l’arbre Git `cb537967ec7e2bf0fdc4135983e4c0091446f7c9`. Cette référence historique ne décrit pas nécessairement le service actuellement installé.

| Essai hors dépôt, processus Python distincts | CM01 | CM02 |
|---|---:|---:|
| Roue locale 1.4.2rc1 | 5/5 | 10/19 |
| Roue locale 1.5.0.dev0 | 5/5 | 19/19 |
| Retour à la roue locale 1.4.2rc1 | 5/5 | 10/19 |
| Copie temporaire de 1.4.2rc1 avec le seul fichier de télémétrie corrigé | 5/5 | 19/19 |

Les roues et archives sources passent Twine. Le dernier essai vérifie la faisabilité du correctif sans modifier la branche de référence. Le retour arrière concerne uniquement les bibliothèques dans des processus isolés. Aucune restauration du service ni de sa base réelle.

**Empreintes SHA-256 des roues locales testées**

- 1.4.2rc1 — `c1c6ad8daca4fb97af867a98edb1dc9f2075a1f30d6322e6d060570541b76f18`
- 1.5.0.dev0 — `a0e128f5dc0976a2b53a075ddb97e8ef67f1d1fc4bdbe2e8858a1bbf935a580e`

Le [catalogue reconstruit](../../outputs/studio-sync/sse-1.5/tests/unit/cm01_bindings.json) compare sept identités physiques, sept identifiants de liaison, leurs opérations et les quatre empreintes de profils structurés. La [configuration commune](../../outputs/studio-sync/sse-1.5/tests/unit/cm01_8192.toml) fixe Nano et Qwen à 8 192 tokens. Le sélecteur de gemma-uncensored vient du banc local UniversRobot. Son association exacte à l’alias reste à confirmer sur le Studio. Le descripteur MFLUX est réel, son environnement d’exécution est simulé.

La configuration exemple 1.5 ne peut pas être reprise telle quelle par 1.4.2rc1, qui refuse `extended_timeout_seconds`. Conserver les configurations par version. Passer à 16 384 tokens modifie les identifiants de liaison de Nano et Qwen tout en conservant les empreintes des profils. Relire le catalogue après le changement.

Les [tests CM01](../../outputs/studio-sync/sse-1.5/tests/unit/test_cm01_contract.py) simulent la perte d’une réponse terminée. Un seul POST et un GET authentifié rendent le résultat attendu. Une mauvaise clé ne rend que l’audit. Le déclenchement simulé du rappel à 300 secondes retire la réponse. Une nouvelle instance sans historique renvoie 404. Aucun de ces cas ne provoque un deuxième POST.

## CM02 · Télémétrie, attente et pression mémoire

Le [lecteur corrigé](../../outputs/studio-sync/sse-1.5/src/cortexmux/providers/mlx/telemetry.py) vérifie la date HTTP fournie avant d’utiliser les statistiques plates ou imbriquées. Le lecteur dédié contrôlait déjà la date, mais le lecteur historique de `/admin/api/stats` pouvait accepter un signal périmé. Une date dupliquée, illisible, sans fuseau, vieille d’au moins cinq secondes ou en avance de plus d’une seconde rend le signal inconnu. La date de réponse ne prouve toujours pas la fraîcheur de la mesure interne à une seconde selon D122.

Les [tests de file SQLite](../../outputs/studio-sync/sse-1.5/tests/unit/test_cm02_wait.py) utilisent des transports simulés. Ils reproduisent les [observations antérieures](06-inference-partagee.md) sans rejouer les appels historiques.

- **180 secondes et 171 observations occupées.** L’annulation de la tâche produit `queue_cancelled` et la limite de file produit `queue_expired`. Aucun départ dans les deux cas. Un travail distinct est admis une seule fois après retour à l’inactivité. Le premier scénario correspond à la trace historique sans identifier le client ni la cause de l’annulation.
- **Chargement et activité.** Trois observations de chargement, une réservation avec compteurs à zéro puis une inférence bloquent tout départ jusqu’à l’inactivité. Les réponses 401, l’absence de signal et les dates non fiables ne déclenchent aucune transmission.
- **Deux clients et pression mémoire.** Les compteurs enregistrés donnent 8 247 143 302 octets de marge sur le processus. La projection d’Inkling dépasse le plafond de 9 442 724 720 octets avant libération. La simulation admet Nano déjà résident, puis Inkling après une nouvelle observation favorable. Deux départs, deux fins, aucun rejeu. Les coûts KV et de préremplissage sont fixés à zéro pour isoler le calcul. Ces valeurs ne dimensionnent pas la production.

## Observation du Mac Studio

Le 25 décembre 2026 à 21 h 50 CET, le Studio de 64 Gio répond à `/health` en version 1.4.2rc1, contrat 2, aucune demande en attente. Les 125 fichiers du paquet installé hors bytecode correspondent à la copie `baseline`. Consultation en lecture seule des journaux, bases et points de contrôle. Aucun POST, rejeu, redémarrage ou changement de configuration.

### CM01 · Catalogue conforme

Les sept alias, modèles, opérations et identifiants de liaison de `/v1/models` et les quatre empreintes structurées correspondent à [la référence](../../outputs/studio-sync/sse-1.5/tests/unit/cm01_bindings.json). Le plafond déclaré est de 8 192 tokens pour Nano et Qwen, 4 096 pour Inkling, les deux Gemma et l’embedding. Le modèle image n’annonce aucun plafond en tokens. La récupération après perte de réponse reste vérifiée en simulation uniquement.

### CM02 · File et moteur

Fenêtre du 24 décembre à 21 h 50 inclus au 25 à 21 h 50 exclu, heure CET. Une seule base de file, politique `wait`, concurrence oMLX limitée à un. Les 503 identifiants distincts de la file correspondent exactement aux 503 succès CM09. Pour chacun, une sonde terminée, une admission, un départ et une fin. Aucun échec, rejeu ou abandon observé. Trois demandes de changement de modèle. Activité de file dans 9 des 24 tranches horaires.

| Modèle | File | Fins oMLX | Sans correspondance |
|---|---:|---:|---:|
| Qwen | 470 | 470 | 0 |
| Nano | 32 | 112 | 80 |
| Inkling | 1 | 43 | 42 |
| Total | 503 | 625 | 122 |

Attente médiane de 22,9 ms, p95 de 38,3 ms et maximum de 62,5 ms. Inférence médiane de 1,67 s, p95 de 6,22 s et maximum de 32,02 s. L’incident de 180 s est hors fenêtre.

Chaque intervalle entre départ et fin contient exactement une fin de chat oMLX du même modèle. Les 122 autres fins (19,52 %) tombent hors de tout intervalle, même en ajoutant une seconde de tolérance pour le même modèle. En l’absence d’identifiant commun au moteur et à la file, ce rapprochement ne permet ni d’attribuer les appels au relais 18081 ni d’exclure des chevauchements pendant leur exécution.

### CM02 · Mesures et TLS

Deux lectures de `/admin/api/activity` à 21 h 51 min 19 s et 42 s retournent HTTP 200 avec le contexte TLS mutuel du service, autorité et nom vérifiés. Le contexte par défaut plus strict de Python 3.14 rejette la chaîne pour absence d’identifiant de clé d’autorité (AKI). Vérifier la chaîne avant migration en conservant la validation TLS. Le lecteur dédié contrôle la date HTTP fournie. Les neuf échecs hors ligne concernent le lecteur historique distinct.

Inkling résident, zéro actif et zéro en attente aux deux lectures. Le processus déclare 19 634 291 968 octets et un plafond variable de 56 846 037 126 puis 56 842 383 494 octets. À 21 h 51 min 42 s, `/v1/models/status` indique 18 428 593 726 octets de modèles et un plafond de 56 841 187 462 octets. Ces lectures successives ont des périmètres qui se recouvrent. Ne pas additionner les compteurs. Aucune date de mesure interne ni ventilation KV par demande. Aucun budget mémoire configuré pour la sonde.

## Attribution du 26 décembre 2026

**Les 122 fins restantes correspondent à la file locale d’UniversRobot sur le Mini.** La fenêtre reste celle du 24 au 25 décembre. Après rotation partielle des événements de la file centrale, les intervalles conservés dans le moniteur (`history.sqlite3`, étapes de début et fin d’inférence) ont permis de retrouver les 503 correspondances initiales avec CM09 et oMLX.

Dans `UniversRobot/var/cortexmux/inference.sqlite3`, 122 entrées, 122 admissions, 122 départs, 122 fins et 26 demandes de changement de modèle. Chaque fin oMLX restante tombe dans un seul intervalle local distinct, sans tolérance ajoutée. Les empreintes SHA-256 des noms physiques correspondent dans les 122 cas. La file locale enregistre la fin entre 4,4 ms et 1,39 s après le moteur.

| Origine | Qwen | Nano | Inkling | Total |
|---|---:|---:|---:|---:|
| Serveur CortexMux | 470 | 32 | 1 | 503 |
| UniversRobot, file locale | 0 | 80 | 42 | 122 |
| Total oMLX | 470 | 112 | 43 | 625 |

Le module `universrobot/omlx_queue.py` utilise le groupe local `mac-studio-omlx`. La configuration locale indique 18081 et le relais du Studio transmet à 8081. Le chemin direct est cohérent avec ces observations. Le relais ne journalise pas chaque succès et aucun identifiant commun au moteur ne prouve le trajet réseau ou l’agent individuel. Aucune fin inexpliquée sur cette fenêtre. L’ordonnancement central seul ne couvre donc pas les deux files.

### Mémoire sous charge naturelle

Relecture des journaux oMLX des 24 et 25 décembre sur la même fenêtre. Unités GB du journal. Le champ `actual` décrit le chargement, sans mesurer le pic de génération.

| Modèle | Chargements | Estimation locale | Plage actual | Estimation KV pour 64 tokens |
|---|---:|---:|---:|---:|
| Nano | 18 | 45,61 | 41,39 à 43,74 | 640 KB |
| Inkling | 20 | 17,16 | 8,11 à 16,89 | 2 MB |
| Qwen | 9 | 21,92 | 20,88 à 21,04 | 1,42 MB |

Le moteur a réduit la taille des blocs de préremplissage pour 69 requêtes Nano distinctes. Les rapprochements horaires donnent 65 dans la file UniversRobot et 4 dans la file centrale. Au moment des réductions, l’usage annoncé varie de 46,11 à 46,28 GB, la cible de dimensionnement de 48,58 à 50,07 GB et le plafond dynamique de 52,80 à 54,42 GB. La différence plafond moins usage calculée événement par événement va de 6,68 à 8,18 GB. Cette différence ne garantit pas la capacité nécessaire au bloc suivant.

Huit délais de stabilisation après déchargement ont été dépassés (sept Nano, un Qwen). Le moteur signale huit récupérations mémoire d’urgence réussies. Attendre une nouvelle mesure après libération avant de compter la mémoire comme disponible. Les estimations KV ne donnent ni l’occupation réelle par demande ni le pic du décodage. Aucun seuil d’admission déduit de ces seuls relevés.

## Agents UniversRobot et pics mémoire

Contrôle du 26 décembre, sur les mêmes 122 fins. Chaque fin oMLX précède de 41 à 1 451 ms un unique événement distinct `case_end` de type `llm:transport:1` dans `schedule_script_log` (tolérance de deux secondes). Le rapprochement porte sur le transport, pas sur la seule durée de la tâche parente. Le rôle SQL courant n’a pas accès à la table brute des requêtes. Les vues autorisées et les métadonnées de planification suffisent à identifier les tâches.

| Responsable ou fonction | Tâche UniversRobot | Nano | Inkling |
|---|---|---:|---:|
| Blaise | approved_content_extraction | 63 | 0 |
| Tommy, publication et revue des liens | tommy_recurring_publication | 12 | 16 |
| Tri des médias (media-role) | source_media_role_local | 0 | 16 |
| Vision (media-visual) | source_media_visual_local | 0 | 10 |
| Tommy, analyse des incidents | tommy_schedule_analysis | 5 | 0 |
| Total | | 80 | 42 |

Dans UniversRobot, `nano_routes.py` attribue l’extraction à Blaise. Les dix appels Vision ont aussi dix correspondances dans `vision_audit_status`. Le plan de publication est celui de Tommy (`recurring-profiles/1`). Douze exécutions enchaînent Inkling puis Nano et quatre ne présentent qu’Inkling. Cette séquence concorde avec `scripts/tommy_url_review.py`, `supplier_autonomy.py`, `supplier_batch.py` et `agent_activity.py`. Le premier avis appartient au rôle catalogue (Camille, Inkling), le second au rôle main (Éloi, Nano). Cette attribution des sous-rôles est déduite du code et du modèle, sans identité individuelle dans les événements de transport. Ne pas additionner ces rôles aux 28 appels de Tommy. Les résultats décrivent la fenêtre historique, sans présumer du routage actuel.

### Pic physique et projections

Deux lectures macOS de `proc_pid_rusage` (v4) le 26 à 08 h 40 min 35 s et 08 h 41 min 40 s CET donnent le même maximum physique de **53 923 846 712 octets (50,22 Gio)** depuis le lancement d’oMLX le 24 à 01 h 57 min 14 s. Empreinte aux deux lectures de 25 418 440 152 octets. Le maximum inclut des heures hors fenêtre, sans horodatage du pic, modèle ni phase. Ne pas le soustraire au plafond dynamique d’un autre instant.

Le code installé de `scheduler.py` divise les octets par 1024³ pour les messages de préremplissage libellés GB. Sur les 138 demandes de marge liées aux réductions de blocs, la charge transitoire estimée vaut 2,56 à 7,76 Gio. En additionnant usage courant et estimation sur chaque ligne, le pic projeté avant réduction va de 48,68 à 53,95 Gio, soit 0,10 à 5,07 Gio au-dessus de la cible. Ces projections ne mesurent pas la consommation après réduction. Aucun message explicite de mémoire épuisée trouvé dans les journaux examinés.

### Cache KV

Les 47 initialisations indiquent que le cache oMLX est désactivé et que le générateur par lots mlx-lm gère le KV en interne. Intervalle de matérialisation au décodage de 256 tokens. Les 23 heures civiles complètes du 24 à 22 h au 25 à 21 h donnent 520 requêtes (430 Qwen, 54 Nano et 36 Inkling) et zéro token réutilisé déclaré. Ce zéro ne mesure pas la mémoire KV.

À 4 096 tokens de contexte total, une projection linéaire de 64 blocs de 64 tokens à partir des estimations du moteur donne environ 40 Mio pour Nano, 91 Mio pour Qwen et 128 Mio pour Inkling. Hors allocations temporaires, autres caches et effets de l’architecture. Ces projections ne fixent aucun budget. La télémétrie examinée ne conserve pas le maximum KV par requête. Pour l’obtenir, instrumenter en isolation le générateur au préremplissage et au décodage, avec horodatage et identifiant de requête. Aucun changement de service effectué.

## Ce qui reste à qualifier avant CM04

1. Qualifier en isolation le passage des routes directes UniversRobot par la file centrale, y compris les opérations spécialisées et le pont distant sur les cinq modèles. Conserver les routes actuelles en production.
2. Confirmer la fraîcheur à la source à une seconde selon D122 et la compatibilité TLS. Mesurer le pic de décodage et le coût KV réel par demande si les compteurs le permettent.
3. Qualifier la récupération et la restauration en environnement isolé. Refaire le rapprochement sur le candidat 1.5 avant intégration. Les 24 heures étudiées couvrent la version en production.

[Procédure de reproduction hors ligne](../../outputs/studio-sync/sse-1.5/docs/studio-qualification.md#cm01-and-cm02-offline-checks--25-december-2026)

## Essais isolés du 26 décembre

Le client synchrone UniversRobot de la tâche `approved_content_extraction` utilise le mandat expérimental `blaise-analysis`. Le serveur 1.5 reçoit une extraction synthétique en mode structuré strict, Nano, Think désactivé et plafond de 4 096 tokens. L’identifiant du reçu rejoint l’admission, le départ et la fin dans SQLite. Quatre essais réussis, y compris récupération par GET après perte de réponse sans second POST, refus de liaison altérée et refus du mandat documentaire. Le transport HTTP reste en mémoire. L’audit SQL hôte et le fournisseur sont simulés. Le manifeste public, le planificateur métier, Goose et la réconciliation SQL restent à qualifier ensemble avant toute bascule.

Sur le Mini, un processus ARM temporaire indépendant utilise MLX 0.33.0 et mlx-lm 0.32.2 hors ligne. Attention causale réelle sur tenseurs FP16 synthétiques, huit couches KV denses, huit têtes KV, 24 têtes de requête et dimension 128. Aucun poids chargé. Les compteurs MLX sont synchronisés et le pic réinitialisé à chaque phase.

| Phase | Tokens cumulés | KV alloué | Pic MLX |
|---|---:|---:|---:|
| Préremplissage en 15 blocs | 3 840 | 120 Mio | 139,0 Mio |
| Décodage avec extension | 3 841 | 128 Mio | 144,4 Mio |
| Décodage sans extension | 3 842 | 128 Mio | 128,4 Mio |

Le pas d’allocation de 256 tokens réserve 8 Mio pour cette géométrie. Le pic pendant la croissance dépasse de 16,4 Mio le cache alloué en fin de phase. Ne pas additionner pic et cache. Cette expérience ne reproduit ni les caches hybrides de Nano et Qwen ni l’exécution intégrale d’Inkling. Elle ne modifie aucun seuil de production.

[Procédure et limites](../../outputs/studio-sync/sse-1.5/docs/studio-qualification.md#blaise-central-transport-and-isolated-kv-measurements-26-december)

## Réconciliation SQL et modèle témoin complet

Le 26 décembre, cinq scénarios Blaise ont utilisé le journal PostgreSQL réel dans cinq clusters temporaires distincts. Le serveur 1.5 et la file SQLite sont en processus. Le fournisseur est simulé. Le rôle client de recette peut lire le journal et exécuter les fonctions, sans droit de mise à jour directe. Les trois fonctions et les deux tables sont extraites du dépôt UniversRobot. La recette ne reproduit pas les déclencheurs, les rôles déployés ou le contexte complet de Schedule.

| Scénario | Observation |
|---|---|
| Réponse normale | Une admission, une inférence et concordance entre SQL, reçu serveur et file |
| Réponse perdue | Un POST, un GET de récupération puis un GET de réconciliation |
| Métadonnées SQL altérées | Remise refusée après une seule inférence |
| Reçu du serveur altéré | Remise refusée après une seule inférence |
| Droit de création du journal retiré | Aucun appel HTTP ni départ fournisseur |

Sur le Mini, les poids locaux complets de Qwen3 4B quantifiés sur 4 bits ont servi de témoin indépendant. MLX 0.33.0 et mlx-lm 0.32.2, 36 couches, huit têtes KV de dimension 128, entrées synthétiques, lots de préremplissage de 128 tokens au maximum. Chaque palier prolonge le même contexte. Deux pas de décodage suivent chaque palier. Le pic MLX inclut les allocations actives et le cache. Il ne couvre pas toute l’empreinte macOS.

| Tokens au palier | KV au palier → après extension (Mio) | Pic préremplissage (Mio) | Pic premier pas (Mio) | Pic deuxième pas (Mio) |
|---|---:|---:|---:|---:|
| 256 | 36 → 72 | 2 599,5 | 2 279,0 | 2 234,9 |
| 1 024 | 144 → 180 | 2 707,9 | 2 463,4 | 2 357,1 |
| 4 096 | 576 → 612 | 3 217,6 | 3 069,7 | 2 785,7 |

Le modèle chargé seul occupe 2 159,8 Mio selon MLX. La croissance observée correspond à 144 Kio par token, réservés par blocs de 256. À 4 096 tokens le pic le plus élevé est celui du préremplissage. Ces résultats ne remplacent pas une mesure de Nano, Inkling et Qwen4 sur une machine isolée disposant de leurs poids et du moteur oMLX correspondant. Aucun seuil modifié.

[Reproduction des essais](../../outputs/studio-sync/sse-1.5/docs/studio-qualification.md#blaise-sql-and-full-model-control-26-december)

## Observation passive du Studio le 26 décembre

### Charge naturelle des trois modèles

Du 25 décembre 2026 à 21 h 50 inclus au 26 à 10 h exclu (CET), les deux journaux oMLX couvrent 1 022 fins de chat et 85 chargements. Comptage des tokens d’entrée plus sortie pour chaque fin. Le p95 utilise le rang supérieur. Le plafond de sortie ne donne pas la longueur totale du contexte.

| Modèle | Fins | Chargements | Tokens p95 | Plus grand cumul (entrée + sortie) | Part linéaire KV estimée sur ce cumul |
|---|---:|---:|---:|---:|---:|
| Nano | 203 | 30 | 9 909 | 24 695 + 94 | 242,08 Mio |
| Qwen4 | 431 | 29 | 1 701 | 619 + 1 894 | 55,78 Mio |
| Inkling | 388 | 26 | 796 | 314 + 2 048 | 73,81 Mio |

Les trois facteurs sont issus des messages de MemoryMonitor, respectivement 10, 22,73 et 32 Kio par token. Ce calcul indicatif exclut états récurrents, tableaux de travail, arrondis d’allocation et particularités des fenêtres glissantes. Pour Qwen4, les 431 réservations de l’indexeur QSA correspondent dans l’ordre aux longueurs d’entrée (593 à 2 006 tokens). Cela confirme le nombre de tokens réservés, sans mesure directe des octets KV. Les 85 initialisations délèguent la gestion du KV à mlx-lm.

Nano compte 182 cumuls dépassant 8 192 tokens. Le moteur a réduit la taille de préremplissage pour 185 identifiants distincts après chargement de Nano. Parmi eux, 184 tombent dans un intervalle Nano reconstitué et un reste sans correspondance à 00 h 29 min 10 s. Lors des réductions, usage de 46,12 à 46,71 Gio, plafond de 52,76 à 54,35 Gio. Les 370 projections avant réduction atteignent 54,36 Gio. Six délais de stabilisation dépassés (trois Nano, deux Qwen4, un Inkling) et six récupérations d’urgence réussies.

### Empreinte physique échantillonnée

De 10 h 01 min 53 s à 10 h 03 min 58 s, 601 lectures macOS de l’empreinte physique du processus oMLX. Chaque intervalle est reconstruit en retranchant la durée arrondie du moteur à son heure de fin, avec retrait de 10 ms à chaque bord. Seuls les intervalles complets avec au moins une mesure sont retenus. Les maxima observés sont des bornes inférieures du pic du processus sur ces intervalles. Ils incluent les poids, caches et autres allocations du processus.

| Génération | Modèles résidents | Intervalles | Échantillons associés | Maximum observé |
|---|---|---:|---:|---:|
| Nano | Nano | 1 | 4 | 48,75 Gio |
| Qwen4 | Qwen4 | 4 | 49 | 24,80 Gio |
| Inkling | Inkling et Qwen4 | 1 | 48 | 40,25 Gio |

Le maximum de Nano correspond à une génération de 1 513 tokens d’entrée et 19 de sortie. Il ne couvre pas son contexte le plus long. Le maximum historique du processus reste de 50,22 Gio depuis le 24, sans attribution à une requête. En complément, 24 GET légers de l’activité à quatre secondes d’intervalle ont capté trois observations de décodage Qwen4 seul et trois Inkling avec Qwen4, aucune phase de préremplissage explicite. Les compteurs de l’enforcer et de macOS sont distincts. Aucune soustraction entre périodes ou périmètres différents.

De 10 h 04 min 28 s à 10 h 05 min 39 s, 451 lectures supplémentaires n’ont fourni aucun intervalle de chat complet exploitable. Aucun maximum attribué sur cette seconde période. Les deux observations sont terminées. Aucun prompt, changement de modèle, redémarrage, réglage ou déploiement. Pour poursuivre, rechercher en activité naturelle une période Inkling seul et des préremplissages longs de Nano. La mesure exacte du KV requiert des compteurs internes par requête sur un moteur isolé.

## Inkling seul et cache par requête du 26 décembre

Entre 10 h 05 min 40 s et 10 h 46 min 30 s CET, 29 fins de chat Inkling dans le journal du Studio. Le [tableau par requête](inkling-kv-20261226.csv) conserve les 26 intervalles où Inkling est seul sans transition pendant la génération. Deux fins avec Qwen4 et une au voisinage d’un chargement sont exclues. Rang chronologique sans identifiant de client. Seuls les nombres de tokens et durées proviennent des fins de chat. Les colonnes mémoire sont calculées.

**Correction de portée.** Les 32 Kio par token du moniteur couvrent les passages à attention globale. Le code installé dans `omlx/patches/inkling2/model.py` conserve un cache distinct à chaque passage. Sur les 24 couches, les couches 6 à 17 sont parcourues trois fois selon la configuration. Les 48 passages comprennent 8 à attention globale et 40 à fenêtre glissante. Avec deux tenseurs K et V de huit têtes de dimension 128 en BF16, chaque passage représente 4 Kio par position.

Pour les 26 contextes courts (298 à 717 tokens, entrée et sortie additionnées), la composante logique globale vaut 32 Kio par token, la glissante 160 Kio par token. Ce calcul prend le total déclaré comme approximation du nombre de positions conservées. Il ne faut pas prolonger cette pente au-delà de la fenêtre de 1 024 positions. Le dernier token émis peut ne pas avoir été réinjecté.

Dans un scénario sans remplissage artificiel, sans anticipation ni réutilisation, `inkling2/cache.py` réserve initialement 1 024 positions par passage glissant, soit 160 Mio. Les passages globaux par blocs de 256 positions dans `mlx_lm/models/cache.py` ajoutent 8 Mio par bloc. Le scénario donne 176 Mio pour 11 requêtes et 184 Mio pour 15. Il exclut les états de convolution, le modèle auxiliaire DSpark et les allocations temporaires. La vérification spéculative, le découpage des entrées ou une capacité conservée peuvent modifier ces volumes. Aucun de ces nombres n’est un relevé de l’allocateur.

### Mesure directe d’Inkling seul à 11 h 02

La première série de 1 201 relevés, de 10 h 46 min 49 s à 10 h 50 min 58 s, n’a capté Inkling qu’avec Qwen4. Une seconde observation, partiellement simultanée, a suivi les transitions et l’empreinte macOS du même processus pendant 1 866 relevés, de 10 h 49 min 15 s à 11 h 03 min 26 s CET. Qwen4 a expiré après 904 secondes d’inactivité. Son déchargement a été confirmé à 11 h 02 min 19,404 s. Inkling est resté seul jusqu’à l’arrêt automatique après la troisième génération complète. Aucune intervention sur la résidence.

| Fin CET | Entrée + sortie | Durée | Relevés | Maximum physique du processus (octets) | Gio | KV logique estimé (Mio) | Capacité KV du scénario (Mio) |
|---|---:|---:|---:|---:|---:|---:|---:|
| 11 h 02 min 34,297 s | 150 + 285 | 6,27 s | 30 | 20 413 369 232 | 19,01 | 81,56 | 176 |
| 11 h 02 min 43,633 s | 150 + 290 | 5,70 s | 28 | 20 241 320 848 | 18,85 | 82,50 | 176 |
| 11 h 03 min 26,487 s | 150 + 722 | 15,13 s | 72 | 20 273 580 992 | 18,88 | 163,50 | 192 |

Ces trois observations sont distinctes des 26 lignes historiques du CSV. Pour chaque génération, seules les lectures de `ri_phys_footprint` entre la fin moins la durée annoncée et la fin, avec retrait de 20 ms de chaque côté, sont conservées. Pas nominal de 200 ms pendant la résidence exclusive. Les 130 relevés établissent un maximum échantillonné de 19,01 Gio, pas un plafond garanti. Les écarts entre maxima ne permettent pas de mesurer les seuls tenseurs KV. Les trois contextes sont inférieurs à la fenêtre glissante. Les allocations effectives par requête et le comportement aux franchissements de fenêtre restent à vérifier avec un compteur interne. La lecture passive n’a ni instrumenté le moteur ni provoqué de trafic d’inférence.

## Mesure isolée des allocations KV Inkling

Le 26 décembre, deux exécutions sur Metal du Mini ont reproduit les mêmes tailles K/V à l’octet près sur [37 points de huit requêtes synthétiques](inkling-kv-lab-20261226.csv). Seuls deux fichiers de code du Studio ont été copiés en lecture seule dans un dossier temporaire du Mini. Le banc vérifie les empreintes des modules Inkling et mlx-lm avant les mesures. Le fichier du cache mlx-lm local est identique à celui du Studio. Chaque scénario construit ses propres caches sans charger les poids.

Les mesures additionnent les tailles des tenseurs K et V des 8 passages globaux et 40 passages glissants en BF16. Les vues partagent les mêmes buffers. La mémoire active MLX inclut des arrondis et des allocations annexes. Le pic MLX du CSV concerne uniquement la mise à jour indiquée, avec une case vide si le compteur n’a enregistré aucun pic. Les différences de quelques octets du pic entre essais ne changent pas la capacité KV.

| Positions conservées | Global (Mio) | Glissant (Mio) | Total (Mio) |
|---|---:|---:|---:|
| 435 | 16 | 160 | 176 |
| 1 024 | 32 | 160 | 192 |
| 1 025 | 40 | 320 | 360 |
| 2 048 | 64 | 320 | 384 |
| 2 049 | 72 | 320 | 392 |
| 2 362 | 80 | 320 | 400 |

La première ligne utilise 150 positions puis 285 ajouts unitaires. Les suivantes utilisent 314 positions puis 2 048 ajouts unitaires. Ces longueurs reprennent des compteurs observés, sans rejouer les contenus. À 1 025 positions les fenêtres réservent 1 024 emplacements supplémentaires par passage et le cache global un bloc supplémentaire. Les vues glissantes à 1 039 positions ne montrent plus que 1 023 positions alors que les buffers en réservent toujours 2 048.

À 2 362 positions, un bloc unique réserve 449,0625 Mio, contre 400 Mio par blocs alignés de 256 suivis de 58 positions. Dans le scénario irrégulier, la réallocation de la fenêtre fait même passer la capacité totale de 562,3125 à 449,8125 Mio entre 4 096 et 4 097 positions. Après ajout puis rejet de huit positions à 1 024, les buffers restent à 360 Mio. Une requête neuve à 1 024 réserve 192 Mio.

Pour CM02, une réduction du nombre de positions ne prouve aucune restitution de mémoire. Comptabiliser la capacité réservée et revérifier la mémoire disponible après une réallocation. Ces mesures exactes du cache cible isolé excluent convolutions, modèle auxiliaire, poids, opérations d’attention et lots concurrents. Elles ne déterminent pas les allocations historiques d’une requête de production. Aucun changement de seuil.

[Procédure et limites du banc](../../outputs/studio-sync/sse-1.5/docs/studio-qualification.md#inkling-2-target-cache-26-december)

## États auxiliaires et lots Inkling du 26 décembre

Le Mini a exécuté DSpark avec les poids réels du modèle spéculatif, les projections d’entrée et de sortie et la normalisation d’Inkling. Les quatre sorties intermédiaires attendues du modèle cible ont été remplacées par des tenseurs synthétiques déterministes. Les fichiers nécessaires ont été lus à débit limité sur le Studio et conservés dans le laboratoire temporaire privé du Mini, hors dépôt. Aucun appel au moteur en production.

**Deux requêtes dans un même lot.** Les contextes de 1 032 et 435 positions donnent chacun les sept mêmes propositions qu’en solo, dans les deux ordres du lot. Après retrait de la première ligne, les sept propositions du bloc suivant de la ligne restante concordent également avec son témoin solo. Ce contrôle porte sur les propositions gloutonnes. La profondeur de vérification configurée est de deux. Le modèle principal n’a pas évalué les propositions.

| Poste mesuré | Une ligne | Deux lignes |
|---|---:|---:|
| Anneaux K/V du modèle spéculatif | 12 668 928 octets | 25 337 856 octets |
| Positions des anneaux | 4 124 octets | 8 248 octets |
| État récurrent Markov | 512 octets | 1 024 octets |
| Dernier vecteur conservé par identifiant | 4 608 octets | 9 216 octets |
| Sorties cachées du bloc | 32 256 octets | 64 512 octets |
| Historique logique des quatre convolutions sur 48 passages | 3 833 856 octets | 7 667 712 octets |

Les tenseurs partagés occupent déjà 938,66 Mio dans le banc. L’augmentation de mémoire MLX active après chargement et liaison de DSpark est de 471,95 Mio. Le maximum observé pendant une proposition à deux lignes atteint 1 958,36 Mio pour le banc spéculatif, entrées et poids partagés compris. Ces mesures ne s’ajoutent pas directement à l’empreinte macOS du Studio. Le retrait des identifiants supprime les entrées de ligne et les vecteurs associés. Les références de travail de la tête Markov représentent encore 74 752 octets après retrait de la première ligne du lot, puis 37 376 après un bloc à une ligne et son retrait. Cela ne démontre ni une fuite croissante ni une remise à zéro physique.

**Retour arrière de la cible.** La méthode installée de retour arrière a traité séparément des historiques synthétiques marqués pour chaque ligne. À partir de 1 023 positions, une ancre et deux propositions, les acceptations (0, 2), (2, 0) et (1, 1) produisent respectivement (1 024, 1 026), (1 026, 1 024) et (1 025, 1 025). Le cas étendu (0, 7) donne (1 024, 1 031). Historiques de convolution vérifiés sur les 48 passages, décalages globaux, longueurs et clés glissantes contrôlés. Les fenêtres FP32 de vérification représentent 14,625 Mio par lot de deux à profondeur deux et 26,8125 Mio dans le cas étendu. Les vues des trois dernières positions ne doivent pas être additionnées à leur stockage source.

**Limites.** Le premier essai sur MLX 0.33.0 a échoué sur l’ordre des axes lors de l’écriture des anneaux. Deux transpositions ont été appliquées dans une copie temporaire du module DFlash pour le Mini. Le Studio conserve MLX 0.32.5. Le banc utilise les opérations MLX standard, une adaptation des décalages courts et des dépendances inactives simulées. L’équivalence numérique avec les noyaux optimisés du Studio, la vérification par la cible complète, les annulations concurrentes et l’ordonnancement de deux clients restent ouverts. Aucune augmentation de concurrence recommandée à ce stade.

[Reproduction du banc](../../outputs/studio-sync/sse-1.5/docs/studio-qualification.md#inkling-2-auxiliary-state-and-batched-dspark-26-december)

### Inkling sous MLX 0.32.5 et annulations concurrentes

Sur le Mini isolé, les empreintes SHA-256 du module natif, de libmlx et de la bibliothèque Metal correspondent au Studio. Les quatre contrôles Inkling passent, avec les écritures originales des anneaux. DSpark utilise ses poids réels et les tenseurs partagés, avec des états synthétiques de 1 032 et 435 positions. Les anneaux KV occupent 12 668 928 octets par ligne et 25 337 856 pour deux. Le pic MLX observé dans le banc de proposition à deux lignes atteint 2 053 470 359 octets, poids partagés inclus.

Après soumission asynchrone et avant adoption du bloc, annulation de chaque ligne séparément puis des deux dans les deux ordres. Dans les quatre cas, le nettoyage explicite invalide le bloc provisoire. Les sept propositions suivantes de la ligne survivante correspondent au calcul individuel. Réutilisation des identifiants en ordre inverse sans divergence. L’arrêt immédiat des noyaux GPU reste inconnu.

Trois essais indépendants sur ASGI avec fournisseur simulé et SQLite temporaire. Le retrait du client en attente laisse le flux actif finir. La double déconnexion et le retrait du client actif suivi de celui en attente ne déclenchent aucun second appel. Dans ce dernier essai, la réservation passe à `uncertain` avec un bail à zéro avant le retrait du second client. Le compteur HTTP à zéro ne prouve donc pas la disponibilité du moteur.

**Cible complète encore ouverte.** Les quatre fichiers représentent 16 211 691 939 octets. Sur 16 480 000 Kio disponibles, il resterait environ 0,61 Gio sur le disque système du Mini de 24 Gio de RAM. Aucun chargement de la cible ni essai en production. Prévoir un hôte Metal isolé avec suffisamment de disque et de mémoire pour vérifier les acceptations réelles, le pic combiné et la reprise après annulation de bout en bout avant CM04.

[Protocole et empreintes](../../outputs/studio-sync/sse-1.5/docs/studio-qualification.md#inkling-cancellation-with-studio-mlx-0325)

### Inkling complet et DSpark sur le Studio uniquement

Le 26 décembre 2026, suppression vérifiée du répertoire temporaire du Mini (2,2 Gio, interpréteurs, copies MLX, poids du banc et journaux). Les résultats précédents sur le Mini documentent les tests logiciels uniquement. La qualification matérielle repose désormais exclusivement sur le Studio.

Lecture SSH sur le Studio des journaux oMLX du 26 décembre de 00 h 05 min 29 s à 16 h 18 min 34 s CET. Sur 568 fins de chat Inkling, 269 retenues. Le journal indique 49 chargements avec DSpark (bloc 8, profondeur 2, adaptation désactivée) et rattachement DFlash à Inkling-2-Mini-oQ4e-mtp. Pour les générations retenues, seul Inkling figure dans l’ensemble reconstitué par chargements et déchargements. Chaque activation MTP de taille un est associée au bilan de même UID puis à la fin de chat suivante, avec même motif de fin et un token de plus côté MTP. Les transitions de modèle invalident le rapprochement en cours. Cette association chronologique reste indirecte. Les 299 exclusions ne sont pas des échecs établis.

| Périmètre | Acceptations | Propositions | Taux pondéré |
| --- | ---: | ---: | ---: |
| 269 générations | 42 018 | 59 353 | 70,79 % |
| Première profondeur | 24 740 | 34 613 | 71,48 % |
| Deuxième profondeur | 17 278 | 24 740 | 69,84 % |
| Sous-ensemble de 18 entrées dépassant 1 024 tokens | 650 | 993 | 65,46 % |

Pour chaque bilan, les deux profondeurs reconstituent les totaux acceptés et proposés. Entrée maximale de 4 650 tokens. À 16 h 18 min 21 s le chargement indique 16,64 GB dans le champ actual. Ce champ ne mesure pas le pic pendant la génération.

Du 19 au 26 décembre, les 5 153 activations MTP avec taille explicite, tous modèles confondus, indiquent batch=1. Une arrivée ultérieure reste possible. Le 22 à 22 h 54 min 37 s, le moteur a interrompu une requête Inkling sous pression mémoire et conservé le modèle chargé. À 23 h 10 min 45 s, une annulation sans attribution certaine apparaît. Les déchargements immediate abort et l’annulation de téléchargement sont exclus. Aucune preuve d’annulation dans un lot Inkling partagé, de continuation de la ligne survivante ou de libération du KV associé.

Aucune charge injectée, aucun changement de service. Maintenir la file séquentielle. Pour clôturer le volet concurrent, observer deux UID simultanés du même lot, leur retrait individuel ou double et la récupération des ressources sur le Studio sans solliciter la production.

### Contrôle passif du Studio le 27 décembre 2026

**CM01.** Le premier GET sur la passerelle clients a reçu 401 avec le jeton serveur. Le GET sur le serveur local a renvoyé 200 et sept entrées conformes à cm01_bindings.json pour les identités physiques, opérations, liaisons et empreintes structurées. La récupération après redémarrage reste à tester hors production.

**CM02 et D122.** Lecture du code installé dans runtime-087. Dans omlx/admin/routes.py, la construction de /api/activity appelle get_status du contrôleur mémoire. Quand celui-ci est actif, model_memory_max reprend ceiling_bytes issu de hard_limit et model_memory_used reprend current_bytes. Sans contrôleur actif, le chemin de secours utilise current_model_memory et final_ceiling. Dans process_memory_enforcer.py, la lecture pendant une requête combine le relevé physique macOS corrigé et les derniers compteurs MLX des ordonnanceurs, puis ajoute les processus externes. Le getter dans scheduler.py renvoie la dernière valeur mémorisée. Aucun âge associé à cette valeur dans le chemin examiné. Une réponse rapide ne suffit donc pas à établir D122. Exiger une date de collecte du composant le plus ancien avant de permettre le parallélisme.

Après la borne précédente du 26 à 16 h 18 min 34,027 s et jusqu’au 27 à 00 h 37 min 11,520 s CET, 383 fins de chat Inkling supplémentaires et 727 activations MTP tous modèles confondus (690 puis 37), toutes de taille initiale un. Aucune ligne « cancelled, aborting » ou « Hard memory pressure: aborted » sur ce complément. La récupération en lot reste ouverte. Aucun envoi de génération ni modification du Studio.

### Temps moteur du Studio · journée du 27 décembre 2026

Le 28 décembre, lecture passive du journal oMLX du 27 et des agrégats horaires de usage.sqlite3 en lecture seule sur le Studio, sans journal WAL présent. Fenêtre de minuit à minuit CET. Aucune requête injectée. Sur 1 376 fins de chat, six concernent le petit Qwen3 et restent hors comparaison.

| Modèle | Fins chronométrées | Préremplissage (s) | Génération (s) | Requête oMLX (s) | Médiane journal (s) | P95 journal (s) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Inkling | 400 | 2 683,41 | 3 612,95 | 6 296,36 | 7,94 | 35,69 |
| Nano | 415 | 5 348,95 | 787,24 | 6 136,19 | 11,69 | 30,66 |
| Qwen4 | 555 | 1 591,95 | 1 699,27 | 3 291,22 | 1,98 | 30,14 |
| Ensemble | 1 370 | 9 624,31 | 6 099,46 | 15 723,77 | | |

Pour chaque modèle les nombres de fins, de requêtes et de requêtes chronométrées concordent. Les durées arrondies du journal totalisent 15 723,73 s. Les écarts absolus par modèle avec les agrégats SQL ne dépassent pas 0,11 s. Parmi ces fins, 12 Inkling et 77 Qwen4 portent le champ stream_model_ttft. Les 12 flux Inkling cumulent 1 936,49 s et le maximum atteint 381,50 s.

Dans server.py de runtime-087, le chronométrage JSON entoure engine.chat après le chargement. Pour le flux, le chronométrage court jusqu’à la fin du générateur. Le préremplissage utilise le délai au premier token quand disponible. Les champs horaires décrivent donc les durées vues par oMLX. Sur 1 372 activations MTP avec taille explicite, toutes commencent à une ligne. Pour 15 paires consécutives, les intervalles reconstruits depuis la fin et la durée se recouvrent de plus de 100 ms. Cela ne démontre pas une exécution simultanée sur GPU.

Contrôle secondaire sur une activation suivie d’un bilan MTP de même UID, motif de fin identique au chat suivant et un token supplémentaire, hors transitions détectées. Les 387 rapprochements Inkling couvrent 4 322,41 s de chat contre 3 198,25 s de compteurs backbone, MTP, échantillonnage et cache cumulés. Les 414 Nano donnent 6 112,11 s contre 743,17 s, les 475 Qwen4 donnent 1 382,90 s contre 989,80 s. Le rapprochement reste indirect. Les compteurs partiels ne permettent pas de déterminer le temps GPU exclusif.

Pour D100 et D102, conserver séparément les temps de transport CM04 et les durées internes oMLX. Il manque encore des bornes d’exécution corrélées à la tentative et aux autres demandes simultanées pour répartir les périodes communes sans double compte.

### Coût des transitions et attente du 27 décembre 2026

Mesure passive sur le Mac Studio le 28 décembre, journée civile précédente en CET. Le journal oMLX contient 174 chargements terminés dont 170 pour les trois modèles étudiés. Pour chaque cible, le chronomètre part de la première éviction explicitement destinée à lui faire de la place, à défaut du début de chargement, et s’arrête à la fin de chargement du même modèle. Les évictions successives sont regroupées. Les durées de transition sont des intervalles muraux, pas des durées GPU exclusives.

| Cible | Modèles évincés | Nombre | Médiane (s) | P95 (s) |
| --- | --- | ---: | ---: | ---: |
| Inkling | Aucun explicite | 25 | 3,037 | 5,266 |
| Inkling | Nano | 18 | 3,817 | 18,138 |
| Qwen4 | Aucun explicite | 23 | 3,681 | 4,877 |
| Qwen4 | Nano | 41 | 4,420 | 12,798 |
| Nano | Aucun explicite | 6 | 8,738 | 9,335 |
| Nano | Inkling | 7 | 9,828 | 10,914 |
| Nano | Qwen4 | 15 | 9,806 | 18,164 |
| Nano | Inkling et Qwen4 | 34 | 10,657 | 18,970 |
| Nano | Inkling et petit Qwen3 | 1 | 11,154 | 11,154 |

Médiane basse et P95 au rang supérieur. Le P95 correspond au maximum pour les petits effectifs. Les 170 transitions cumulent 1 192,453 s dont 219,941 s avant le chargement proprement dit et 972,512 s de chargement. Médiane globale 4,619 s, P95 12,796 s, maximum 19,331 s. Les 116 cas avec éviction cumulent 965,666 s. Le cas avec Qwen3 est exclu de la simulation à trois modèles.

**File centrale.** Le journal SQLite courant perdait ses premières entrées pendant les lectures. L’archive du Monitor permet de retrouver la journée complète avec 763 entrées, 761 admissions achevées, deux annulations après 25,478 et 51,200 s, aucune expiration enregistrée. Le fichier du serveur ne redéfinit pas les valeurs par défaut de 300 s en file et 600 s au total trouvées dans les copies du code CM02. Le client peut renoncer plus tôt. Aucune hypothèse sur le motif des deux annulations.

Rapprochement en mémoire sur le Studio par identifiant de file entre l’archive et les compteurs d’appels, puis par unique fin de chat dans l’intervalle de tentative, modèle et nombres de tokens d’entrée et de sortie concordants. Les 761 fins sont distinctes et les tentatives centrales ne se chevauchent pas. La correspondance avec oMLX reste indirecte. Aucune donnée individuelle exportée.

| Modèle | Nombre | Attente médiane / P95 (s) | Tentative médiane / P95 (s) | Chat oMLX médiane / P95 (s) | Charges incluses |
| --- | ---: | ---: | ---: | ---: | ---: |
| Qwen4 | 412 | 0,030 / 0,060 | 1,923 / 15,181 | 1,770 / 10,360 | 41 |
| Nano | 81 | 0,044 / 2,832 | 29,095 / 42,300 | 21,880 / 31,250 | 35 |
| Inkling | 268 | 0,040 / 0,055 | 8,926 / 20,890 | 7,920 / 17,710 | 2 |
| Ensemble | 761 | 0,040 / 0,060 | 5,040 / 30,874 | 3,570 / 29,820 | 78 |

L’attente va de l’entrée à l’admission. Son maximum atteint 53,430 s. Dix-sept attentes atteignent une seconde, neuf atteignent dix secondes et six atteignent trente secondes. Le délai admission-début de tentative est de 6 ms en médiane. Le signal de changement de modèle est présent dans 68 des 78 tentatives avec chargement et dans 80 autres sans chargement corrélé. Il ne suffit donc pas pour facturer une transition.

Sur 6 288,958 s entre début et fin de tentative, on retrouve 5 300,870 s de chat et 621,967 s de transitions ciblées entièrement contenues entre le début et la fin de chat journalisée. Le reliquat de 366,121 s a une médiane de 20 ms, un P95 de 4,759 s et un maximum de 9,989 s. Il dépasse une seconde pour 64 demandes. Ne pas l’attribuer au seul transport, à une attente interne ou au GPU sans autre instrumentation. Le temps exclusif GPU et la répartition des recouvrements hors file centrale restent ouverts.

### Origine du résidu et inactivité du 27 décembre 2026

**Résidu de 366,121 s.** Reprise sur le Studio des 761 rapprochements, en lecture seule et sans conservation des traces individuelles. Pour chaque tentative, on soustrait d’abord de la durée entre début de tentative et journalisation de fin de chat la durée de chat publiée et les transitions ciblées. On mesure séparément la durée entre cette ligne de journal et la clôture de la tentative SQLite. Le premier terme est un écart de chronométrage. Il ne localise pas à lui seul un délai avant génération.

| Composante | Nombre | Cumul | Médiane |
| --- | ---: | ---: | ---: |
| Écart supérieur à 1 s, avec réveil de maintenance à ±1 s de l’intervalle | 64 | 329,929 s | 4,782 s |
| Autres écarts avec chargement | 69 | 18,476 s | 130 ms |
| Autres écarts sans chargement | 628 | 12,955 s | 13 ms |
| Fin de chat jusqu’à clôture SQLite, toutes tentatives | 761 | 4,761 s | 5 ms |

**Vérification de la piste macOS.** Le premier filtrage textuel de pmset incluait aussi des lignes techniques contenant le mot Wake. Le contrôle final exige les colonnes d’événement Sleep et DarkWake et les libellés d’entrée en veille et de sortie de Deep Idle. Sur 606 paires du jour, les réveils associés aux 64 écarts longs suivent tous une entrée Maintenance Sleep. Sans tolérance, 58 intervalles contiennent le réveil (301,197 s d’écart cumulé), aucun des 697 autres. Avec une seconde de tolérance de chaque côté, adaptée à la résolution de pmset, on retrouve les six restants (28,732 s), sans autre correspondance. À cinq secondes, 25 intervalles courts sont aussi associés. Parmi les écarts longs, 39 concernent Inkling, 13 Nano et 12 Qwen4. Seuls neuf incluent un chargement.

Le lien avec la gestion d’énergie est fort. Les événements SQLite utilisent l’heure civile et oMLX mesure la durée avec perf_counter. Pour 50 des 64 cas, le moteur a déjà journalisé l’activation MTP plus de 50 ms avant le début déduit par soustraction de la durée du chat. Cela exclut une interprétation systématique en attente de prétraitement. Les intervalles pmset englobent aussi les transitions de veille et ne coïncident pas exactement avec les écarts. Les 329,929 s (90,1 %) ne sont donc pas une mesure de temps effectivement suspendu. Ne pas les déduire automatiquement des consommations. La préparation, les contrôles du moteur, le transport et la clôture ne sont pas individuellement chronométrés. Une mesure simultanée des horloges aux deux bornes serait nécessaire pour isoler les contributions exactes.

**Déchargements.** Le délai d’inactivité global configuré est 900 s. Dans engine_pool.py, le délai propre au modèle prévaut. Le contrôle compare l’heure au dernier accès et épargne notamment les modèles épinglés, occupés ou encore réservés. Le délai de maintien du GPU à chaud est un réglage distinct. Classification des 176 débuts de déchargement du jour par motif immédiatement précédent.

| Motif | Nombre |
| --- | ---: |
| Faire de la place à un autre modèle | 151 |
| Préremplissage nécessitant de la mémoire | 7 |
| Pression mémoire explicite | 3 |
| Expiration du délai d’inactivité | 15 |

Les 15 expirations d’inactivité concernent Qwen4 (9), Nano (3), Inkling (1) et le petit Qwen3 (2). Inactivité annoncée de 901 à 909 s, médiane 902 s. Chaque expiration est suivie du début de déchargement du même modèle. Dans les 30 s, neuf fins explicites, cinq dépassements du délai de stabilisation mémoire et une stabilisation indéterminée. La médiane jusqu’à ce dernier signal est de 2,572 s. Ne pas assimiler ces six issues incertaines à une restitution immédiate de mémoire.

Treize modèles expirés ont été rechargés plus tard le même jour. Délai médian avant le début du rechargement de 2 708,028 s. Ces treize chargements cumulent 57,240 s, ou 90,359 s avec évictions. Ce coût n’est pas intégralement évitable, une autre cause d’éviction aurait pu intervenir. Les deux autres observations sont censurées à la fin de journée. Aucun réglage d’énergie ou d’inactivité modifié.

## Studio · Veille et accès directs du 28 décembre 2026

À 23 h 20 min 58 s CET, activation de l’agent de session `~/Library/LaunchAgents/local.studio.prevent-idle-sleep.plist` sur le Studio. Il exécute `/usr/bin/caffeinate -is` sous le compte connecté. Le changement global par `pmset` exigeait une authentification administrateur. Le délai système enregistré reste donc de 1 min. Les assertions système et inactivité sont actives, celle de l’écran est absente. La veille écran reste à 10 min. La protection reprend à la connexion et ne couvre pas l’écran de connexion avant ouverture de session. Pour revenir au comportement initial, décharger cet agent avec launchctl bootout puis retirer son seul fichier plist.

Le dernier événement de veille observé à 23 h 26 date de 23 h 20 min 40 s, avant activation. Aucune génération injectée ni modification des services. Entre 23 h 20 min 58 s et 23 h 25 min 58 s, les 18 fins de chat oMLX correspondent à la file locale UniversRobot du Mini. Aucune demande enregistrée dans le Monitor central pendant cette fenêtre.

| Modèle | Appels | Sortie en tokens | Médiane oMLX de génération | Durée médiane journalisée par oMLX |
|---|---:|---:|---:|---:|
| Qwen4 | 7 | 13–19 | 181,5 tokens/s | 0,34 s |
| Inkling | 11 | 10–22 | 87,5 tokens/s | 0,50 s |

Le processus `tommy_recurring_profiles.py` a été vu sur le port local 17891 du Mini, transféré par SSH au relais 18081 puis à oMLX sur 8081. Seize fins de transport de `tommy_recurring_publication` correspondent aux fins locales à moins de 500 ms. Deux appels Inkling ne sont pas attribués à une tâche précise. Les réponses courtes et l’absence de trafic central empêchent de déduire un gain de performance de la passerelle.

Dans l’heure précédente, les 44 générations Gemma observées concordent avec les intervalles UniversRobot et la tâche `robot_translation_prepare`. Cette activité recouvre les longues requêtes Qwen de Paseo, elles-mêmes visibles dans la file centrale. Les rapprochements utilisent l’empreinte du modèle, l’intervalle local et les horaires de transport. Les chevauchements imposent de vérifier la file centrale et les volumes de tokens avant attribution. Il n’existe pas d’identifiant unique commun aux trois journaux.

## Attribution des appels directs du 28 décembre 2026

Sur le Studio, entre 11 h 00 inclus et 23 h 27 exclu (CET), 995 fins de chat oMLX ont été rapprochées des deux files. Ce périmètre couvre les générations terminées, hors sondes, embeddings et tentatives sans fin de chat.

| Attribution | Inkling | Qwen4 | Gemma | Nano | Qwen3 0,6B | Total |
|---|---:|---:|---:|---:|---:|---:|
| CortexMux central | 287 | 41 | 0 | 68 | 0 | 396 |
| UniversRobot direct, publication Tommy | 238 | 233 | 0 | 0 | 0 | 471 |
| UniversRobot direct, préparation de traductions | 0 | 15 | 92 | 0 | 0 | 107 |
| UniversRobot direct, tâche indéterminée | 14 | 1 | 5 | 0 | 0 | 20 |
| Origine inconnue | 0 | 0 | 0 | 0 | 1 | 1 |
| Total | 539 | 290 | 97 | 68 | 1 | 995 |

Priorité au rapprochement central par intervalle d’inférence, modèle et nombres de tokens entrants et sortants. Pour les 598 autres correspondances UniversRobot, chaque fin oMLX tombe dans un intervalle local distinct de même empreinte de modèle. Pour 578 de ces intervalles, un événement distinct de fin de transport suit la fin locale dans les 500 ms. Cela donne une attribution temporelle, sans identifiant de bout en bout. Les deux appels Inkling encore indéterminés du contrôle précédent sont compris dans les 14.

Le processus du Mini exécutant `scripts/tommy_recurring_profiles.py` a été vu sur le port 17891. Le tunnel SSH correspondant aboutit au relais 18081 du Studio puis à oMLX sur 8081. La tâche `tommy_recurring_publication` représente 78,8 % des 598 appels directs attribués à UniversRobot. La tâche `robot_translation_prepare` concentre 92 des 97 fins Gemma. Les 68 fins Nano concordent avec la file centrale. Les appels Paseo présents dans le Monitor ne constituent pas une preuve d’accès direct.

À 21 h 41 min 16 s, la fin de génération Qwen3 0,6B de 404 tokens ne concorde avec aucune des deux files. Les statistiques horaires d’oMLX ne donnent pas l’identité du client. Ne pas attribuer cet appel à une application sans autre trace.

## Monitor · Débit de génération et débit d’appel

Correction du 28 décembre sur le Monitor du Studio et dans la préversion 1.5. Le délai d’attente précède l’admission. Le total inclut cette attente. « Appel · tok/s » conserve le quotient du nombre de tokens produits par la durée entre début et fin d’inférence, hors file, avec chargement, préparation du contexte et suspensions éventuelles. « oMLX · tok/s » reprend la vitesse de génération publiée par le moteur.

La corrélation exige un modèle identique, les deux comptages de tokens et une fin de génération dans la fenêtre de l’inférence. Le Monitor ne conserve en mémoire que les métriques du journal courant et des sept dernières rotations disponibles. Les mesures absentes, ambiguës, les tentatives multiples et les embeddings ne donnent pas de débit de génération. Le tiret évite de substituer le débit de l’appel. Sans identifiant commun, cette correspondance technique n’est pas une preuve d’identité absolue.

Les moyennes portent sur la sélection filtrée avant pagination. Le débit global oMLX est le total des tokens divisés par la somme des durées de génération estimées à partir des débits arrondis du moteur. Les nombres de mesures sont affichés séparément. Les champs historiques tps et average_tps restent compatibles. Les nouveaux champs sont generation_tps et generation_samples.

Après mise à jour, la route Tailscale du Monitor retourne 453 mesures de chaque type pour 463 lignes sur 24 h, avec 31,7 tok/s par appel et 51,7 tok/s en génération. Seul le Monitor a été redémarré. Sauvegarde des trois fichiers dans le répertoire privé backup-throughput.yl97KbOB du Monitor sur le Studio.

## Monitor · Durées par requête

Le champ phases expose les durées disponibles en secondes. L’attente (wait) va de l’entrée en file à l’admission. Le chargement (loading) exige une seule paire ordonnée de début et fin du même modèle dans l’appel, avant le traitement oMLX. Il est mesuré en temps mural, veille éventuelle comprise. Un tiret signifie que la durée n’a pas pu être isolée.

Le prétraitement (preprocessing) couvre tout le délai moteur avant le premier token, y compris les préparatifs du contexte. Si le journal contient stream_model_ttft, le Monitor reprend ce délai (model_ttft) et le retranche du temps moteur pour obtenir la génération (generation). Sinon il estime la génération par tokens produits divisés par le débit arrondi et en déduit le prétraitement. Le signe ≈ identifie les estimations. Une séparation incompatible avec les arrondis est écartée. Le détail accessible par l’heure indique le solde (other) du total après déduction des phases connues. Il peut inclure des suspensions, des échanges et un chargement non isolé.

Contrôle en lecture seule sur le Studio avant mise à jour du Monitor seul. Sur 3 417 appels rapprochés, 255 chargements isolés et 4 délais au premier token explicites. Après redémarrage du Monitor, les 25 premières lignes via Tailscale présentent les durées moteur. Sauvegarde privée backup-phases.LpGV3jyF.

## Résidence oMLX du Studio · 28 décembre 2026 à 23 h 41 CET

Sur les journaux du 21 au 28 décembre (journée du 28 partielle), les trois modèles principaux cumulent 1 643 chargements terminés, 1 434 événements Evicting et 126 expirations TTL. Les estimations locales d’Inkling et de Qwen4 totalisent 39,08 Gio. Nano seul demande 45,61 Gio avant marge. Le moteur a évincé les deux autres pour l’admettre sous son plafond de 54,81 Gio.

| Modèle | Expirations | Ancien délai | Nouveau délai | Rechargements candidats | Temps de chargement observé pour ces candidats |
| --- | ---: | ---: | ---: | ---: | ---: |
| Qwen4 | 45 | 15 min | 30 min | 16 | 59,5 s |
| Inkling | 53 | 15 min | 45 min | 26 | 69,2 s |
| Nano | 28 | 15 min | 15 min | 0 | 0 s |

Un candidat correspond au prochain début de chargement après expiration, uniquement pour le même modèle, avant le délai supplémentaire diminué de 10 s de marge. Durée murale entre Loading et Loaded. Pour Qwen4, 45 min ne couvrent aucun cas supplémentaire. Pour Inkling, 60 min couvriraient trois cas supplémentaires pour 5,3 s. Ces durées historiques ne garantissent pas un gain net. Prolonger la résidence peut aussi reporter une éviction sur le chemin d’une autre requête. Comparer les rechargements après expiration, le P95 par modèle, les évictions et la pression mémoire sur des journées de trafic comparable.

Modification à chaud via l’administration locale mTLS. Seuls les deux champs ttl_seconds ont changé après comparaison JSON avec la sauvegarde privée backup-residence-umx2soul/model_settings.json dans le répertoire oMLX-8081 du Studio. Aucun épinglage, délai global conservé à 900 s, aucun rechargement demandé ou différé. Pour revenir au réglage initial, envoyer séparément pour les deux modèles un PUT sur /admin/api/models/{model_id}/settings avec le corps JSON `{"ttl_seconds":null}` depuis l’administration locale authentifiée. Vérifier le retour au délai global et la conservation des autres paramètres.
