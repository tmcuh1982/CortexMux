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
