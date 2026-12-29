# CortexMux Server 1.5 · Bilan pour le 26 décembre 2026

**26 décembre · [Agents et mémoire](qualification-cm01-cm02.md#agents-universrobot-et-pics-mémoire).** Les 122 transports se répartissent entre Blaise (63), la publication de Tommy (28), le tri média (16), Vision (10) et l’analyse de Tommy (5). Pic physique du processus de 50,22 Gio depuis son démarrage. Pics KV et décodage individuels encore inconnus. Priorité au test isolé de la route Blaise et à la mesure par requête avant CM04. Aucun changement sur le Studio.

**Studio · 26 décembre 2026.** [Attribution et mémoire](qualification-cm01-cm02.md#attribution-du-26-décembre-2026). Les 625 fins sont rapprochées, dont 122 avec la file locale UniversRobot (80 Nano et 42 Inkling). Sur 47 chargements, trois modèles observés. Nano concentre les 69 réductions de préremplissage. Avant CM04, tester en isolation la coordination des deux files et qualifier les pics de décodage, le KV réel, la fraîcheur et TLS. Lecture seule, aucune charge injectée.

**Studio · 25 décembre 2026.** [Contrôle passif de CM01 et CM02](qualification-cm01-cm02.md#observation-du-mac-studio) sur 1.4.2rc1. Sept liaisons conformes. Sur 24 h, 503 admissions et 503 succès CM09. Le premier relevé laissait 122 fins oMLX sans correspondance. File séquentielle maintenue, CM04 en attente. Aucun changement en production.

**Le parcours CM03 demandé fonctionne de bout en bout en local.** Deux applications, trois sessions et deux projets ont utilisé la même référence de demande sans partager leurs reçus ni leurs compteurs. Les contrôles utilisent CortexIdentity 0.16.0, CortexPolicy 0.1.0.dev0, la passerelle, le serveur 1.5 et la file SQLite. Seuls le fournisseur oMLX et les données des utilisateurs sont simulés dans ce parcours.

Développement local réalisé le 25 décembre dans `outputs/studio-sync/sse-1.5`, branche `codex/streaming-sse-1.5`, sur les modifications locales existantes. Pendant ce développement, aucun accès distant, secret réel, démarrage de service, changement du Studio, déploiement, publication ou migration. Modifications locales non commitées.

## Ce que les essais établissent

| Cas | Résultat observé |
|---|---|
| Session absente, anonyme, inconnue, révoquée ou présentée par le mauvais client | Refus. Le chat public à lui seul ne donne aucun droit d’inférence. |
| Modèle ou opération hors du périmètre | Catalogue filtré et requête refusée avant le fournisseur. |
| Même référence de demande | Chaque session reçoit son propre reçu. La répétition dans une même session est refusée par l’historique en mémoire. |
| Révocation pendant l’attente SQLite ou entre admission et transmission | Aucun envoi au fournisseur, en JSON comme en SSE. Une autre session peut continuer. |
| Révocation pendant une réponse JSON ou après un refus mémoire | Aucun résultat restitué ou second appel automatique. |
| Révocation après le premier contenu SSE | Le premier contenu reste livré. Aucun fragment suivant, aucune marque de réussite, aucun rejeu. La file conserve une issue incertaine en l’absence de preuve d’arrêt du moteur. |
| Statistiques CM09 | Les trois sessions ont des compteurs distincts pour le même modèle. Les étiquettes déclarées par le client ne déterminent pas le périmètre. La passerelle ne publie pas les statistiques globales. |

## Contrôles effectués

| Contrôle | Résultat |
|---|---|
| Suite sans Identity, Policy ni Memory | 968 réussites, 22 tests ignorés dont 12 dépendant des bibliothèques hôtes |
| Suite avec les sources locales Identity et Policy | 980 réussites, 10 intégrations externes ignorées |
| Parcours ciblés avec les sources puis hors du dépôt avec la roue et les outils de l’archive source | 107 réussites dans chaque configuration, déjà comprises dans la suite complète |
| Ruff, format, mypy et différences Git | Réussis. 122 fichiers du noyau et trois outils vérifiés par mypy |
| Construction locale hors ligne et Twine | Roue et archive source 1.5.0.dev0 conformes. Les outils hôtes restent séparés de la roue du noyau |

Le passage de 30 tests initiaux à 43 tests ciblés de passerelle et de sessions inclut les contrôles avec les bibliothèques réelles. Les 40 scénarios de référence CM02 et CM04 sont complétés par 24 contrôles de distribution et de file CM01–02.

## Fichiers et portée

- [Adaptateur hôte](../../outputs/studio-sync/sse-1.5/tools/host_sessions.py) et [passerelle](../../outputs/studio-sync/sse-1.5/tools/client_gateway.py). L’hôte de confiance autorise explicitement l’inférence. Le garde vérifie la session d’origine et la politique de lecture du foyer ou de l’espace partagé. Le jeton applicatif seul reste disponible sur la passerelle technique distincte.
- Sous `src/cortexmux` dans la copie 1.5, `server.py`, `server_stream.py`, `providers/mlx/receipt.py` et `providers/mlx/client.py` portent les contrôles d’admission, d’envoi et de restitution. La fonction de vérification circule dans le contexte ASGI privé du même processus. Elle ne traverse pas un appel HTTP entre deux processus.
- [Parcours intégré](../../outputs/studio-sync/sse-1.5/tests/unit/test_cm03_embedded.py), `test_host_sessions.py` et `test_gateway_sessions.py` dans le même dossier. Les tests existants de passerelle technique et de flux restent inclus.
- [Banc de simulation](../../outputs/studio-sync/sse-1.5/tools/admission_lab.py), `test_cm02_memory_lab.py` et `test_cm04_admission_lab.py`. Les scénarios D94 à D123 couvrent notamment les preuves de départ, le vieillissement, les fenêtres de temps moteur, les limites de lot et la fraîcheur des mesures. Les calculs utilisent des horloges simulées. La file active reste séquentielle.
- [Contrat de passerelle](../../outputs/studio-sync/sse-1.5/docs/client-gateway.md), [qualification](../../outputs/studio-sync/sse-1.5/docs/studio-qualification.md) et [journal des changements](../../outputs/studio-sync/sse-1.5/CHANGELOG.md).

## Limites et prochaine priorité

**Prochaine priorité** — qualifier sur matériel le candidat corrigé avant toute intégration CM04. Voir la [comparaison CM01 et CM02](qualification-cm01-cm02.md). Le lecteur actuel connaît l’heure de consultation du tableau de bord. Elle ne prouve pas l’âge de la mesure dans oMLX. Il reste à qualifier la cadence, les unités et le plafond effectif à la source. Les scénarios testent le refus du parallélisme en cas d’incertitude.

La vérification ne porte pas sur le matériel du Studio, une connexion réseau réelle ou un redémarrage. La fermeture du flux ne certifie pas l’arrêt physique du moteur. La déduplication et la reprise durables relèvent de CM05. Les quotas, les chaînes de délégation et la mémoire facultative restent à qualifier séparément. La recette complète de mise en production CM03 reste ouverte.

**Décisions à prendre** — aucune pour poursuivre hors ligne. Avant tout essai réel, choisir un environnement autorisé et vérifier si l’hôte et le serveur peuvent rester dans le même processus. Une passerelle déléguée distante nécessitera un autre mécanisme de vérification des droits.

## Reproduire les contrôles locaux

Depuis le dépôt principal, avec les deux projets hôtes voisins et le Python 3.14 du dépôt, exécuter les commandes suivantes. Le moteur graphique sans interface évite l’arrêt de Matplotlib rencontré lors du premier passage.

```sh
export PATH="$PWD/.venv/bin:$PATH"
cd outputs/studio-sync/sse-1.5
export PYTHONPATH=src:. MPLBACKEND=Agg
export MPLCONFIGDIR="$(mktemp -d)"
ruff check .
ruff format --check .
mypy src/cortexmux
git diff --check
python -m pytest -q
export MYPYPATH=../../../../CortexIdentity/src:../../../../CortexPolicy/src
export PYTHONPATH="$PYTHONPATH:$MYPYPATH"
mypy --explicit-package-bases --python-version 3.14 tools/admission_lab.py tools/client_gateway.py tools/host_sessions.py
python -m pytest -q
out="$(mktemp -d)"
PIP_NO_INDEX=1 UV_OFFLINE=1 python -m build --no-isolation --outdir "$out"
python -m pytest -q tests/unit/test_{cm03_embedded,host_sessions,gateway_sessions,client_gateway,cm02_memory_lab,cm04_admission_lab,chat_sse}.py
python -m twine check "$out"/*.whl "$out"/*.tar.gz
```

## Vérification complémentaire du 25 décembre

Le test ajouté dans `test_cm03_embedded.py` a reproduit la livraison du résultat JSON après révocation pendant l’envoi des en-têtes. Correction dans `tools/client_gateway.py`, documentée dans `docs/client-gateway.md` et `CHANGELOG.md`. Le statut 200 déjà transmis reste visible, le corps est vide, le reçu est refusé et le fournisseur simulé compte un seul appel. Les six fichiers de tests ciblés passent (58 cas). Les contrôles complets après correction figurent dans le tableau ci-dessus. Les 83 cas incluent aussi les tests de flux du fichier `test_chat_sse.py`. La priorité reste la qualification CM01–02.


## Qualification complémentaire CM01 et CM02

Les 24 nouveaux contrôles passent sur la roue locale 1.5. Le candidat 1.4.2rc1 échoue sur neuf contrôles de date du lecteur historique. La correction est vérifiée dans la copie 1.5 et sur une copie temporaire de la roue précédente, sans modifier la branche de référence. Les deux versions conservent le même contrat pour les sept alias reconstitués à réglages identiques. La reproduction des 180 secondes confirme la distinction entre annulation et expiration, sans identifier le client de l’incident. [Résultats, empreintes et contrôles sur matériel restant à faire](qualification-cm01-cm02.md).

## Pilote Blaise du 26 décembre

Dans la copie 1.5, les quatre scénarios ajoutés à `tests/unit/test_cm01_contract.py` passent avec le client synchrone de l’arbre UniversRobot local. Le transport v2, le serveur et SQLite sont réels en processus. Une réponse perdue est récupérée sans deuxième POST. Le mauvais mandat et une liaison altérée bloquent l’envoi. Audit SQL hôte et fournisseur simulés. Aucun changement de route en production.

## Mesure KV isolée et contrôles du 26 décembre

[Résultats et périmètre](qualification-cm01-cm02.md#essais-isolés-du-26-décembre). Le banc `tools/kv_peak_lab.py` et le test `tests/unit/test_cm02_memory_lab.py` mesurent sur le Mini 120 puis 128 Mio de KV dense et un pic de 144,4 Mio pendant l’extension. Procédure dans `docs/studio-qualification.md` et changement inscrit dans `CHANGELOG.md` de la copie 1.5. Aucune intervention sur le Studio.

Ruff et format conformes (270 fichiers), mypy conforme (122 sources), différences vérifiées dans les deux arbres. Suite principale avec le client Blaise, 972 réussites et 23 tests ignorés. Relances séparées réussies pour les 12 tests avec CortexIdentity et CortexPolicy et le test Metal. Restent 10 intégrations avec services réels volontairement désactivées. Priorités suivantes, vérifier la réconciliation SQL de Blaise sur une base de recette isolée et mesurer les modèles complets sur une machine de qualification. CM04 reste en attente.

## Réconciliation SQL de Blaise le 26 décembre

Cinq tests PostgreSQL réussis avec le client UniversRobot synchrone et le serveur 1.5 en mémoire. Les fichiers `tests/unit/blaise_pg_lab.py` et `tests/unit/test_cm01_contract.py` utilisent un cluster PostgreSQL 18.6 éphémère par scénario, un socket privé sans TCP et un rôle de test distinct du propriétaire. La création et la clôture du journal, la comparaison SQL et le GET de vérification sont réels. Succès et récupération après perte de réponse avec un POST, refus sur divergence SQL ou serveur, aucun départ si l’audit initial est interdit. Seules les définitions SQL nécessaires ont été chargées dans la base vide. Le schéma métier complet, Goose, les mandats de production et le fournisseur réel restent hors de ce test.

## Modèle complet et contrôles du 26 décembre

[Résultats SQL et MLX](qualification-cm01-cm02.md#réconciliation-sql-et-modèle-témoin-complet). Deux exécutions indépendantes du témoin complet Qwen3 4B sur le Mini confirment 576 Mio de KV à 4 096 tokens puis 612 Mio au premier pas, avec un pic de préremplissage de 3 217,6 Mio. Fichiers 1.5 concernés, `tools/full_kv_lab.py`, `tests/unit/test_cm02_memory_lab.py`, `docs/studio-qualification.md` et `CHANGELOG.md`. Les poids Nano, Inkling et Qwen4 du Studio ne sont pas disponibles dans les emplacements vérifiés sur le Mini. Prochaine priorité, qualification sur une machine isolée disposant de ces poids et d’oMLX. Aucun service du Studio sollicité.

Suite de 984 réussites et 17 tests ignorés avec les sources locales des hôtes. Cinq tests SQL et deux tests Metal réussis séparément, soit 991 réussites distinctes et 10 intégrations réelles non exécutées. Ruff et format conformes sur 272 fichiers, mypy conforme sur 122 fichiers sources et contrôle des différences dans les deux dépôts. Aucun déploiement.

## Observation directe du Studio le 26 décembre

[Qualification passive des trois modèles](qualification-cm01-cm02.md#observation-passive-du-studio-le-26-décembre). Les journaux couvrent 1 022 fins et 85 chargements. Sur deux fenêtres de 1 052 lectures macOS au total, six intervalles complets exploitables. Maxima du processus pendant les générations de Nano seul 48,75 Gio, Qwen4 seul 24,80 Gio et Inkling avec Qwen4 40,25 Gio. Les 24 consultations d’activité ont confirmé deux situations de décodage. Aucun envoi d’inférence ou changement du Studio. La part KV linéaire est estimée. Le pic d’Inkling seul et les allocations KV exactes restent inconnus. Garder CM04 en attente et les seuils inchangés. Contrôle documentaire uniquement.

## Inkling et allocations par requête du 26 décembre

[Analyse du cache](qualification-cm01-cm02.md#inkling-seul-et-cache-par-requête-du-26-décembre) et [26 lignes anonymisées](inkling-kv-20261226.csv). La configuration et le code installés expliquent pourquoi la pente globale de 32 Kio par token ne suffit pas. Le scénario à contexte court ajoute 160 Mio de capacité glissante, soit 176 à 184 Mio de capacité KV totale estimée pour cet échantillon. Aucune valeur utilisée pour l’admission.

### Pic échantillonné d’Inkling seul

Le 26 décembre, après éviction naturelle de Qwen4, 130 relevés pendant trois générations complètes donnent **19,01 Gio** au maximum pour le processus oMLX avec Inkling seul. [Mesures et calcul par requête](qualification-cm01-cm02.md#mesure-directe-dinkling-seul-à-11-h-02). Les capacités KV estimées sont de 176, 176 et 192 Mio. Les allocations réelles ne sont pas exposées par requête. Les 26 lignes historiques ont été recalculées et vérifiées. Observations terminées sans intervention sur les services. Priorité aux contextes dépassant 1 024 positions et à la validation isolée des compteurs internes. Aucun seuil modifié.

## Banc KV Inkling du 26 décembre

[Résultats détaillés](qualification-cm01-cm02.md#mesure-isolée-des-allocations-kv-inkling). Deux exécutions isolées sur le Mini, huit scénarios et 37 tailles reproductibles. Le passage de 1 024 à 1 025 positions porte la capacité globale et glissante cumulée de 192 à 360 Mio. Le rejet de huit positions conserve la capacité agrandie. À longueur égale, le découpage de l’entrée influe aussi sur la réservation. Aucun modèle lancé sur le Studio.

Dans la copie 1.5, ajout de `tools/inkling_kv_lab.py`, tests dans `tests/unit/test_cm02_memory_lab.py`, procédure dans `docs/studio-qualification.md` et changelog. Ruff et format conformes sur 273 fichiers, mypy conforme sur 122 sources. Suite principale de 985 réussites et 18 tests ignorés. Les deux tests ciblés passent sur Metal dont un déjà inclus dans la suite. Restent 17 contrôles non exécutés pendant cette étape (10 intégrations, 5 SQL, 2 autres bancs Metal). Contrôles de différences conformes. Prochaine priorité, mesurer les états auxiliaires et les lots sur une copie intégrale isolée du moteur. CM04 en attente.

## Inkling DSpark et états auxiliaires du 26 décembre

[Rapport et limites](qualification-cm01-cm02.md#états-auxiliaires-et-lots-inkling-du-26-décembre). Dans la copie 1.5, ajout de `tools/inkling_draft_lab.py`, contrôles dans `tests/unit/test_cm02_memory_lab.py`, procédure dans `docs/studio-qualification.md` et changelog. Les poids auxiliaires réels et des entrées synthétiques ont servi à comparer deux requêtes seules puis en lot dans les deux ordres. Propositions et continuation identiques. Quatre retours arrière sur 48 passages réussis. Les deux écritures adaptées pour MLX 0.33.0 restent dans le laboratoire. Aucune modification du Studio. Prochaine priorité, qualification isolée du couple cible et DSpark sous la version MLX du Studio avant tout essai de concurrence serveur.

Ruff et format conformes sur 274 fichiers, mypy conforme sur 122 sources. Suite de 986 réussites et 19 tests ignorés. Les deux contrôles ciblés passent sur Metal, dont un déjà inclus, soit 987 tests distincts réussis. Dix intégrations, cinq essais PostgreSQL et trois bancs Metal antérieurs non relancés. Contrôles de différences conformes.

### Qualification isolée Inkling sous MLX 0.32.5

[Résultats et limites](qualification-cm01-cm02.md#inkling-sous-mlx-0325-et-annulations-concurrentes). Quatre scénarios d’annulation DSpark et trois déconnexions concurrentes ASGI réussis sur deux bancs distincts. Aucune intervention sur les services du Studio. Le disque du Mini ne permet pas de charger prudemment la cible complète. Le pic combiné, les acceptations et la reprise réelle restent à établir avant CM04.

Copie 1.5 contrôlée par Ruff, format, mypy et git diff --check. Suite générale de 989 réussites et 19 tests ignorés. Quatre contrôles Inkling réussis séparément sur Metal, dont le contrôle de source déjà inclus dans la suite générale.

### Studio seul — 26 décembre 2026

Environnement expérimental du Mini supprimé. [Observation passive du Studio](qualification-cm01-cm02.md#inkling-complet-et-dspark-sur-le-studio-uniquement) sur Inkling complet et DSpark. 42 018 propositions acceptées sur 59 353 pour 269 générations rapprochées. Annulations concurrentes et pic combiné par requête encore ouverts. File séquentielle conservée avant CM04.

### CM04 · Simulation et exécution séquentielle du 27 décembre 2026

Dans la copie 1.5, [ordonnanceur isolé](../../outputs/studio-sync/sse-1.5/tools/cm04_scheduler.py) et [six nouveaux tests](../../outputs/studio-sync/sse-1.5/tests/unit/test_cm04_scheduler.py). Sur la même trace de six demandes, simulation et appels synthétiques sous bail SQLite réel produisent l’ordre 0, 1, 3, 2, 4, 5. Contrôles de pondération, attente, révocation, urgence avant transmission, annulation et suspension. La durée du rappel sert de mesure expérimentale. Le serveur actif ne charge pas cet outil.

26 tests ciblés réussis. Suite générale de 995 réussites et 19 tests ignorés. Ruff, format, mypy du noyau et des deux outils et différences Git conformes. [Contrôle passif du Studio](qualification-cm01-cm02.md#contrôle-passif-du-studio-le-27-décembre-2026). Sept liaisons conformes. Fraîcheur MLX non démontrée, parallélisme maintenu désactivé.

### CM03 et réglages CM04 · 27 décembre 2026

[Adaptateur hôte](../../outputs/studio-sync/sse-1.5/tools/cm04_host.py) testé avec CortexIdentity et CortexPolicy, trois sessions, deux projets et SQLite privé. Comptabilité commune par organisation et projet, contrôle des droits propre à chaque session et environnement. Une révocation avant départ empêche l’appel. Pendant l’exécution elle empêche la restitution du résultat. Exécuteur simulé avec résultat complet, hors routes HTTP et SSE.

[Réglages TOML](../../outputs/studio-sync/sse-1.5/configs/cm04.example.toml) validés par le nouvel outil d’administration locale. Un changement de plafond pendant l’attente modifiant le gagnant invalide la sélection avant transmission. 48 tests ciblés réussis, suite générale de 1 006 réussites et 19 tests ignorés. Ruff, format, mypy et différences Git conformes. Aucun changement de production.

### CM04 · Routes et administration graphique du 27 décembre 2026

[Activation optionnelle de la passerelle embarquée et du Monitor](../../outputs/studio-sync/sse-1.5/docs/client-gateway.md#optional-sequential-cm04-gateway). Les demandes de conversation JSON et SSE utilisent un ordonnanceur commun avant la file SQLite. Sur deux essais mixtes avec fournisseur simulé, arrivée rouge, rouge, bleu et exécution rouge, bleu, rouge. Une entrée SQLite par demande. Le retrait d’un client en attente ne déclenche aucun appel supplémentaire. Le délai consommé avant SQLite est déduit du budget. La durée facturée au classement inclut le transport du fournisseur et la transmission du flux. Les demandes en présélection ne figurent pas encore dans les statistiques SQLite.

[Aperçu du panneau sur données de test](cm04-monitor-preview.png). Contrôles de propriétaire, origine HTTPS, version et validation avant remplacement atomique du TOML dédié. Vérification sous Chromium avec configuration temporaire, enregistrement et relecture, annulation des modifications, largeurs de 390 et 1 180 pixels. Suite générale de 1 018 réussites et 19 tests ignorés. Ruff, format, mypy, construction et Twine conformes. Aucun déploiement, parallélisme désactivé.

### Présélection et comparaison CM04 du 28 décembre 2026

[Mesures Studio](qualification-cm01-cm02.md#temps-moteur-du-studio--journée-du-27-décembre-2026) et [reproduction hors ligne](../../outputs/studio-sync/sse-1.5/tools/cm04_compare.py) par la commande `PYTHONPATH=src:. python -m tools.cm04_compare` depuis la copie 1.5.

**Périmètre.** Simulation de 1 370 durées à partir de 20 tranches de durées triées par modèle, en conservant les sommes à la milliseconde et les 257 séries de modèles dans l’ordre des fins de chat. Les durées sont redistribuées à l’intérieur de chaque modèle. Les projets A, B, C et D représentent 60 %, 20 %, 10 % et 10 % des arrivées synthétiques, à poids et priorité P2 identiques. Une arrivée par minute ou huit arrivées toutes les huit minutes. La référence reproduit le classement SQLite par défaut avec affinité et vieillissement, sans sonde, refroidissement ni autre file. Le dernier modèle est supposé résident. Les transitions n’incluent aucun coût de chargement. Les dépassements de 300 s sont comptés sans sortir les demandes de la simulation.

**Résultat avec la graine 20261227.** À cadence régulière, ordre identique entre CM04 et SQLite. En rafales, 951 positions diffèrent. Les temps sont exprimés en secondes.

| Politique | Changements de modèle | P95 attente | Moyenne A | B | C | D |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Ordre d’arrivée | 256 | 155,51 | 39,55 | 46,40 | 36,15 | 45,96 |
| SQLite par défaut | 292 | 151,33 | 38,45 | 45,28 | 35,77 | 40,12 |
| CM04 sans préférence | 366 | 127,90 | 52,75 | 21,01 | 14,17 | 13,44 |
| CM04 avec préférence | 316 | 151,33 | 53,19 | 21,89 | 14,30 | 14,25 |

101 sélections favorisent le modèle résident. Le maximum atteint 324,43 s pour les quatre politiques et une attente dépasse 300 s dans chaque cas. Le contrôle sans conservation des séries produit 892 transitions en ordre d’arrivée, contre 256 observées. Les transitions de modèles ne sont pas des chargements physiques.

**Sensibilité.** Sur 20 mélanges des durées avec séries conservées, CM04 réduit systématiquement l’attente moyenne de B, C et D de 20,51 s, 24,29 s et 26,77 s en moyenne face au classement SQLite. A attend 14,84 s de plus. En moyenne, 16,8 transitions supplémentaires. P95 meilleur 13 fois, moins bon 6 fois, inchangé une fois. Le nombre d’attentes atteignant 300 s augmente dans huit variantes, baisse dans trois et reste stable dans neuf. Conserver les réglages expérimentaux jusqu’à une comparaison avec les coûts de chargement et les arrivées corrélées.

[Monitor sur données synthétiques](cm04-preselection.png) et [configuration](../../outputs/studio-sync/sse-1.5/docs/client-gateway.md#cm04-preselection-statistics). Présélection indépendante des statistiques SQLite, historique par période et état en direct. Chromium contrôlé à 390 et 1 180 pixels. Suite générale de 1 023 réussites et 19 tests ignorés. Aucun déploiement.

### CM04 avec coûts de transition et expirations · 28 décembre 2026

[Mesures sur le Studio](qualification-cm01-cm02.md#coût-des-transitions-et-attente-du-27-décembre-2026) et [protocole reproductible](../../outputs/studio-sync/sse-1.5/docs/studio-qualification.md#cm04-transition-and-deadline-replay). Même charge synthétique de 1 370 demandes que précédemment. Départ à froid, coexistence simulée de Qwen4 et Inkling, Nano seul, sans déchargement d’inactivité. Les coûts conditionnels sont intégrés au classement des projets et au temps occupé après sélection. Les demandes expirées sont retirées sans engendrer de charge et exclues des percentiles d’attente.

À cadence régulière, les quatre politiques ont 158 chargements simulés (997,293 s au coût médian) et aucune expiration à 300 s. Les 170 chargements mesurés dépassent cette estimation de douze. Le modèle ne reproduit ni les demandes externes simultanées ni les déchargements intermédiaires.

| Rafales de huit, délai de 300 s | Chargements | Coût cumulé (s) | P95 attente (s) | Maximum admis (s) | Expirations |
| --- | ---: | ---: | ---: | ---: | ---: |
| SQLite, médian | 204 | 1 315,899 | 151,650 | 259,668 | 1 |
| CM04, médian | 199 | 1 255,417 | 134,988 | 273,362 | 1 |
| SQLite, stress P95 | 204 | 2 837,687 | 156,489 | 283,453 | 1 |
| CM04, stress P95 | 203 | 2 765,748 | 141,662 | 285,071 | 2 |

Sur cette trace, les délais de 60, 120, 180 et 300 s produisent respectivement 350, 89, 37 et 1 expirations sous SQLite contre 349, 83, 29 et 1 sous CM04 aux coûts médians. Ce sont des simulations de file, indépendantes des délais réseau et du budget total d’exécution.

Sur vingt variantes aux coûts médians, CM04 réduit le coût de chargement dans 19 cas (43,954 s de gain moyen) et le P95 dans 12 cas (5,287 s de gain moyen). L’attente moyenne du projet majoritaire augmente de 15,28 s. Les trois autres gagnent respectivement 21,23, 27,81 et 31,62 s. Moins d’expirations dans cinq cas, davantage dans six, égalité dans neuf. Conserver les délais et le mode séquentiel. Les hypothèses de résidence ne sont utilisées que pour la simulation.

Suite générale de 1 026 réussites et 19 tests ignorés. Ruff, format, mypy et différences Git conformes. Aucun déploiement.

### CM04 sous contention soutenue · 28 décembre 2026

[Analyse du résidu et des déchargements](qualification-cm01-cm02.md#origine-du-résidu-et-inactivité-du-27-décembre-2026). Les 64 grands écarts associés à des réveils de maintenance concentrent 329,929 s du résidu. La part exacte imputable à la suspension reste inconnue. Quinze expirations d’inactivité sont distinctes des expirations de demandes.

[Simulation hors ligne reproductible](../../outputs/studio-sync/sse-1.5/docs/studio-qualification.md#cm04-sustained-contention-and-idle-expiration). Chaque scénario reprend 1 370 demandes et les coûts médians mesurés. Les arrivées et projets sont synthétiques. Le modèle retire les résidents inactifs à 900 s au premier choix suivant et ne coupe aucune exécution. Sur la première trace à cadence régulière, six retraits simulés portent les chargements de 158 à 162. En rafales de huit toutes les huit minutes, neuf retraits et une expiration de demande à 300 s par politique. Sous surcharge continue, aucun retrait pour inactivité sur la première trace.

| Arrivées | Délai file | Expirations SQLite moyennes | Expirations CM04 moyennes | Variantes avec davantage d’expirations CM04 |
| --- | ---: | ---: | ---: | ---: |
| 8 par minute | 180 s | 499,2 | 524,1 | 17/20 |
| 8 par minute | 300 s | 492,1 | 523,0 | 16/20 |
| 32 toutes les deux minutes | 180 s | 907,5 | 935,4 | 15/20 |
| 32 toutes les deux minutes | 300 s | 893,9 | 930,0 | 18/20 |

À 300 s, le projet A porte 60 % des arrivées et concentre en moyenne 472,7 des 523 expirations CM04 à huit demandes par minute (301,9 sous SQLite). À 32 demandes par rafale, les chiffres correspondants sont 696,5 et 537,5. CM04 effectue plus de chargements sur les vingt variantes des deux charges. Le P95 moyen des seules demandes admises à huit par minute passe de 294,59 à 290,83 s. Ce gain ne compense pas mécaniquement les expirations exclues du calcul.

Aucune modification de seuil recommandée sur cette seule base. Évaluer une protection à l’approche de l’échéance en conservant les garanties des projets minoritaires. Vérifier séparément les coûts de transition et le profil de durée des demandes admises. 1 028 tests réussis, 19 ignorés. Ruff, format, mypy et différences Git conformes.

### CM04 · Comparaison des protections sous forte contention

**Décision proposée.** Conserver CM04 sans modification en production. La variante C2 mérite une qualification complémentaire, car son gain global est modeste et ne s’étend pas à chaque projet.

[Résultats CSV par charge, délai et projet](cm04-comparaison-mecanismes.csv) · [Protocole reproductible](../../outputs/studio-sync/sse-1.5/docs/studio-qualification.md#cm04-policy-trials-under-sustained-contention)

Chaque simulation utilise 1 370 demandes synthétiques de quatre projets A, B, C et D (60 %, 20 %, 10 %, 10 %), à poids égaux. Les coûts et durées proviennent des agrégats du Studio. Les arrivées se font par huit chaque minute ou par 32 toutes les deux minutes. Délais de 180 ou 300 s. Les vingt permutations de durées initiales donnent 80 comparaisons par stratégie. L’ordre des modèles et les volumes par projet sont fixes.

- **E · Échéance.** Crédit progressif pendant les 60 dernières secondes de la plus ancienne demande admissible du projet. Une demande résidente plus récente ne peut plus dépasser le gagnant équitable dans sa dernière minute.
- **M · Majorité.** Réduction de 20 % du coût de classement, plafonnée à 60 s, si le projet dépasse la moitié des arrivées sur 15 minutes. Les crédits ne modifient jamais la consommation enregistrée.
- **C · Transition.** Si le délai restant est inférieur ou égal au coût estimé de transition augmenté de 12 s, privilégier la transition la moins coûteuse entre demandes de modèles non résidents de même projet, même rang et même arrivée.
- **C2 · Variante de C.** Tenir compte du temps médian de chat des demandes déjà en attente jusqu’à la même date d’arrivée pour détecter le risque. Départager les mêmes candidats sur le chargement et la médiane de chat par modèle. Aucune durée future individuelle ne participe au classement.

| Variante | Expirations moyennes sur 1 370 | Écart moyen face à CM04 | Cas avec moins d’expirations sur 80 |
| --- | ---: | ---: | ---: |
| CM04 | 728,10 | — | — |
| E | 730,50 | +2,40 | 34 |
| M | 730,21 | +2,11 | 37 |
| C | 728,34 | +0,24 | 23 |
| E + M | 736,39 | +8,29 | 32 |
| E + C | 731,26 | +3,16 | 33 |
| M + C | 731,55 | +3,45 | 36 |
| E + M + C | 737,88 | +9,78 | 26 |
| C2 | 723,99 | −4,11 | 41 |

E augmente les chargements moyens de 111 à 128. M réduit le taux d’expiration de A de 70,11 % à 68,57 %, mais augmente ceux de B de 36,43 % à 39,80 %, de C de 18,50 % à 20,50 % et de D de 19,46 % à 21,47 %. Les trois mécanismes ensemble déplacent une partie des expirations vers les petits projets.

**Validation séparée.** Vingt nouvelles permutations par scénario pour CM04, C et C2, soit 240 simulations supplémentaires. C coûte 0,30 expiration de plus en moyenne. C2 passe de 735,20 à 729,83 expirations (46 améliorations, 9 égalités, 25 dégradations). Son P95 moyen des attentes admises augmente de 78 ms. Sur les quatre scénarios réunis, le changement de part moyenne de temps moteur reste inférieur à 0,12 point pour chacun des quatre projets.

| Projet | Expirations CM04 | Expirations C2 | Part du temps CM04 | Part du temps C2 |
| --- | ---: | ---: | ---: | ---: |
| A | 69,94 % | 69,53 % | 34,32 % | 34,44 % |
| B | 37,91 % | 37,23 % | 26,06 % | 26,00 % |
| C | 21,19 % | 20,85 % | 19,93 % | 19,89 % |
| D | 20,00 % | 20,22 % | 19,70 % | 19,68 % |

Pour D, avec 32 arrivées toutes les deux minutes et une échéance de 180 s, le taux monte de 34,49 % à 35,95 %. Il faut donc vérifier la distribution par projet et par modèle avant activation. Les 160 contrôles complémentaires à une arrivée par minute ou huit toutes les huit minutes donnent les mêmes moyennes d’expirations et de P95 pour CM04 et C2. La validation porte sur de nouvelles permutations du même profil historique. Elle ne prouve pas une amélioration sur d’autres journées ou d’autres répartitions de charge.

## CM04 · Répartition de charge et régulation en entrée

[Résultats par scénario et par projet](cm04-repartition-regulation.csv). Reproduction dans la copie 1.5 avec `python -m tools.cm04_intake_matrix`. Pour chaque graine de 20261267 à 20261276, les quatre variantes reçoivent les mêmes 1 370 demandes synthétiques de priorité égale. La répartition entre projets est mélangée indépendamment des durées et des modèles. Même le profil 60/20/10/10 diffère donc du cycle fixe précédent. Coûts médians de transition, inactivité de 900 s, aucune relance. Les permutations réutilisent les agrégats historiques de la même journée.

R estime à chaque arrivée le temps restant de la génération en cours et le travail en attente à partir des durées moyennes par modèle. Il ajoute un coût de chargement par modèle absent de la mémoire dans la file. Il exclut les demandes déjà expirées. Au sein d’une rafale, le projet ayant le moins de travail en attente passe en premier pour l’admission. À partir de 100 % du délai disponible, R refuse les demandes supplémentaires, sauf la première d’un projet sans demande en attente. Cette exception ne garantit pas une exécution. Les demandes retenues gardent leur ordre initial.

Les deux contrôles à faible charge (1/60 s et 8/480 s, délai 300 s) donnent zéro refus et 1,96 expiration en moyenne pour chaque variante. Sous contention (8/60 s ou 32/120 s, délai 180 ou 300 s), chaque ligne ci-dessous regroupe 40 comparaisons appariées. Les valeurs sont des moyennes par série de 1 370 demandes.

| Répartition | Servies CM04 | Servies C2 | Servies C2 + R | Expirées C2 + R | Refusées C2 + R |
| --- | ---: | ---: | ---: | ---: | ---: |
| 25/25/25/25 | 650,3 | 652,4 | 641,8 | 172,1 | 556,1 |
| 40/30/20/10 | 641,2 | 640,5 | 633,8 | 176,7 | 559,5 |
| 60/20/10/10 | 634,1 | 635,2 | 634,6 | 176,1 | 559,4 |
| 85/5/5/5 | 639,4 | 643,1 | 635,7 | 155,0 | 579,3 |

Sur 160 séries sous contention, CM04 sert en moyenne 641,23 demandes, CM04 + R 635,60, C2 642,79 et C2 + R 636,46. C2 perd légèrement sur 40/30/20/10. R réduit le pic moyen de file de C2 de 55,8 à 33,2 et la moyenne des P95 des attentes des seules demandes démarrées de 231,8 à 224,2 s. Les expirations reculent de 727,2 à 170,0 mais il faut ajouter 563,6 refus, dont 125 demandes servies par C2 seul. Les changements d’ordre permettent aussi de servir d’autres demandes. Le solde est négatif sur les quatre répartitions.

Avec 85 % des arrivées, A consomme 62,50 % du temps moteur sous C2 et 62,72 % avec R. Le taux de service de D sur toutes ses demandes baisse de 95,00 % à 91,88 %. La protection d’une place par projet ne suffit donc pas à préserver le service des petits projets. Conserver CM04 comme référence. Tester ensuite des seuils moins restrictifs et des relances temporisées en suivant les demandes uniques par projet et par modèle. Aucune activation.

## CM04 · Seuils et relances de C2

[960 simulations locales](cm04-relances.csv), reproductibles avec `python -m tools.cm04_retries` dans la copie 1.5. Même protocole que ci-dessus, cinq nouvelles permutations (20261278 à 20261282) de la même journée par scénario. Comparer les variantes sur ces mêmes graines uniquement. Les 320 contrôles à faible charge ne déclenchent aucun refus ni relance. Les 640 autres essais couvrent 80 séries appariées par variante. Le seuil multiplie le budget de travail estimé en file. Après un premier refus, une seule nouvelle tentative est permise au délai indiqué. L’ancienneté et l’échéance restent celles de la demande initiale. Aucune relance après expiration.

| Seuil | Relance | Servies sur 1 370 | Expirées | Refus définitifs | Relances | Pic de file moyen |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Sans régulation | — | 640,95 | 729,05 | 0 | 0 | 55,77 |
| 100 % | — | 620,30 | 179,68 | 570,02 | 0 | 34,01 |
| 125 % | — | 627,92 | 275,61 | 466,46 | 0 | 39,02 |
| 125 % | 15 s | 625,06 | 297,48 | 447,46 | 500,48 | 39,66 |
| 125 % | 45 s | 628,45 | 331,32 | 410,23 | 565,73 | 39,60 |
| 150 % | — | 630,76 | 361,81 | 377,43 | 0 | 44,06 |
| 150 % | 15 s | 633,89 | 374,86 | 361,25 | 397,99 | 44,38 |
| 150 % | 45 s | 635,94 | 401,29 | 332,77 | 440,96 | 44,25 |

Le pic exclut les demandes en attente de relance. À 150 % et 45 s, 39,73 demandes relancées aboutissent en moyenne mais le gain net face au même seuil sans relance se limite à 5,18. Cette variante dépasse C2 seul sur 33 séries sur 80. La moyenne des P95 d’attente des demandes démarrées, relance comprise, passe de 231,47 à 230,48 s.

Écarts de la variante 150 % et 45 s face à C2 seul. La deuxième colonne indique le nombre moyen de demandes servies en plus ou en moins. Les autres colonnes donnent les écarts en points de pourcentage du taux de service, calculé sur toutes les demandes uniques proposées dans chaque groupe.

| Répartition | Servies | A | B | C | D | Nano | Inkling | Qwen4 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 25/25/25/25 | −15,95 | −1,15 | −1,27 | −0,51 | −1,73 | −1,76 | +0,44 | −1,87 |
| 40/30/20/10 | +2,40 | −0,20 | −0,30 | +0,89 | +1,68 | −0,36 | +0,31 | +0,48 |
| 60/20/10/10 | −1,40 | −0,16 | +0,77 | −0,88 | −0,73 | −0,47 | +0,27 | −0,10 |
| 85/5/5/5 | −5,10 | −0,54 | +0,94 | +0,81 | 0,00 | −0,10 | −0,44 | −0,53 |

Sur les douze couples projet et modèle par répartition, la plus forte baisse de cette variante atteint 3,99 points pour A avec Nano à charge équilibrée. Même le seul gain global à 40/30/20/10 masque des pertes pour A, B et Nano. Ces écarts descriptifs ne garantissent pas la même distribution sur d’autres journées. Conserver la régulation en simulation.

## CM04 · Régulation adaptative et protections croisées

[Simulations détaillées](cm04-adaptatif.csv) obtenues avec `python -m tools.cm04_retries --factorial` dans la copie 1.5. Le protocole reprend les quatre répartitions, les six scénarios et les coûts précédents avec cinq nouvelles permutations (20261284 à 20261288). Chaque série est rejouée avec C2 seul puis les huit combinaisons suivantes sur la base du réglage fixe à 150 % avec une relance à 45 s. Les paramètres sont expérimentaux.

- **A** ajuste le seuil à 200 % si le moteur simulé a travaillé moins de 108 des 120 dernières secondes, chargements compris. Sinon le seuil est de 150 %, abaissé à 125 % si une demande en file a consommé au moins la moitié de son délai.
- **R** remplace la relance fixe par deux relances au maximum, après 10 à 20 s puis 30 à 60 s supplémentaires. Les délais sont tirés séparément par demande et par tentative, sans prolonger l’échéance initiale.
- **P** admet une demande au-delà du seuil si son couple projet et modèle est absent de la file active. La place redevient disponible quand la dernière demande du couple quitte la file. Cette protection ne réserve aucun temps moteur.

Dans le CSV, budget_pct vaut zéro pour C2 seul et 150 pour le seuil de départ des autres variantes. Les colonnes adaptive, progressive et protect indiquent les trois options. Le pic exclut les relances en attente. Les tentatives supplémentaires sont comptées séparément des demandes uniques.

Les 360 contrôles à faible charge ne déclenchent aucun refus ni relance. Sous contention, chaque ligne donne la moyenne de 80 séries de 1 370 demandes uniques. Les trois dernières colonnes indiquent la pire variation du taux de service en points face à C2 seul, parmi les quatre répartitions, par projet, par modèle puis par couple. Le dénominateur inclut toutes les demandes initiales du groupe. Les arrondis sont indépendants.

| Variante | Servies | Expirées | Refus final | Tentatives supplémentaires | Pic | Projet | Modèle | Couple |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| C2 seul | 647,77 | 722,23 | 0 | 0 | 55,76 | 0 | 0 | 0 |
| Fixe | 644,58 | 392,62 | 332,80 | 436,68 | 43,33 | −1,57 | −1,00 | −3,82 |
| A | 641,92 | 333,45 | 394,62 | 547,02 | 39,05 | −3,10 | −2,06 | −4,34 |
| R | 647,08 | 488,14 | 234,79 | 1 122,69 | 44,50 | −5,00 | −1,21 | −6,50 |
| P | 645,29 | 395,79 | 328,93 | 422,95 | 43,46 | −1,65 | −1,33 | −3,42 |
| A + R | 651,48 | 420,76 | 297,76 | 1 330,86 | 40,21 | −6,32 | −1,14 | −8,64 |
| A + P | 642,27 | 336,55 | 391,18 | 531,12 | 39,19 | −1,60 | −1,55 | −3,80 |
| R + P | 649,81 | 487,52 | 232,66 | 1 089,17 | 44,19 | −3,53 | −0,92 | −5,37 |
| A + R + P | 647,05 | 424,86 | 298,09 | 1 281,22 | 40,06 | −3,90 | −1,23 | −6,54 |

A + R dépasse C2 seul dans 44 séries sur 80. Le gain moyen varie de +2,75 à parts égales à +2,85 pour 40/30/20/10, +10,70 pour 60/20/10/10 et −1,50 pour 85/5/5/5. Sur ce dernier profil, C avec Inkling passe de 95,33 % de service à 86,68 %, puis à 88,79 % avec P ajouté. R + P atteint 89,95 % sur ce couple et égale le volume global de C2 sur ce profil.

La réduction du pic de file avec A + R s’accompagne de presque autant de relances que de demandes initiales. Le coût réseau de ces tentatives n’est pas simulé. Le faible gain moyen reste à confirmer sur des journées indépendantes. Ne pas activer ces variantes. Priorité au plafonnement des relances et à la mesure du service effectivement obtenu par les couples minoritaires.

## CM04 · Plafond de relances et service obtenu sur quatre journées

[Résultats détaillés](cm04-jours.csv) obtenus avec `python -m tools.cm04_retries --days` dans la copie 1.5. Lecture passive sur le Studio des archives oMLX du 24 au 27 décembre 2026 CET. Seuls les effectifs, sommes des durées par vingtième de distribution et longueurs triées des séries par modèle ont été récupérés. Aucune génération injectée. Les 4 645 fins de chat retenues se répartissent ainsi.

| Décembre | Inkling | Nano | Qwen4 | Total |
| --- | ---: | ---: | ---: | ---: |
| 24 | 86 | 269 | 47 | 402 |
| 25 | 164 | 196 | 528 | 888 |
| 26 | 936 | 228 | 821 | 1 985 |
| 27 | 400 | 415 | 555 | 1 370 |

Les profils des 24, 25 et 26 servent à la validation. Le 27 reste la journée de calibration des estimations et des coûts de transition. Les séries sont permutées sans fusion, les durées réparties dans chaque tranche et les projets affectés synthétiquement. Cette reconstruction change aussi l’ordre du 27 par rapport aux essais précédents. Les résultats mesurent la sensibilité aux profils historiques sous les mêmes charges imposées. Ils ne reproduisent pas les refus ni les projets réels du Studio.

Chaque profil est soumis aux quatre répartitions, aux six scénarios précédents et à trois permutations appariées (20261290 à 20261292). Les variantes régulées reprennent A + R, régulation adaptative et deux relances progressives désynchronisées au maximum.

- **L** limite les relances programmées à 25 % des demandes initiales déjà reçues. Une seconde tentative de relance consomme aussi le budget. Le plafond est cumulatif sur la simulation, sans limite instantanée.
- **S** mesure le taux de service des demandes dont le délai initial d’attente est écoulé. Les refus et expirations restent au dénominateur. Une génération compte dès sa fin pour cette population. Après cinq observations du couple projet et modèle, un déficit supérieur à cinq points face au taux global donne droit à une place au-delà du seuil si ce couple est absent de la file. La première place par projet reste protégée.

Sous contention, les trois journées de validation représentent 144 séries par variante, soit 157 200 demandes simulées par variante. Les taux ci-dessous sont pondérés par les volumes offerts, sans compter deux fois une demande relancée. La dernière colonne compte les tentatives supplémentaires pour 100 demandes initiales.

| Variante | Servies | Expirées | Refus définitifs | Relances / 100 |
| --- | ---: | ---: | ---: | ---: |
| C2 | 78,08 % | 21,92 % | 0 % | 0 |
| A + R | 77,49 % | 8,94 % | 13,57 % | 72,89 |
| A + R + S | 77,15 % | 9,13 % | 13,71 % | 72,45 |
| A + R + L | 76,82 % | 4,39 % | 18,79 % | 15,28 |
| A + R + L + S | 76,67 % | 4,34 % | 18,99 % | 15,31 |

Sur la répartition 60/20/10/10, D avec Nano représente 828 demandes simulées par variante. Son taux de service passe de 95,05 % sous C2 à 88,77 % sous A + R. L ou S séparément le portent à 89,37 %, les deux ensemble à 88,53 %. Pour la combinaison complète, la plus forte perte par projet est de 4,19 points pour C sur cette répartition. Par modèle, la plus forte perte concerne Inkling à parts égales (1,96 point). La réservation d’une place ne garantit pas la sélection avant expiration. Les permutations réutilisent les mêmes observations et ne constituent pas des journées indépendantes supplémentaires.

| Profil sous contention | C2 | A + R | A + R + S | A + R + L | A + R + L + S |
| --- | ---: | ---: | ---: | ---: | ---: |
| 24 décembre | 57,48 % | 57,31 % | 57,22 % | 55,18 % | 55,04 % |
| 25 décembre | 80,77 % | 79,98 % | 79,72 % | 78,97 % | 78,93 % |
| 26 décembre | 81,04 % | 80,46 % | 80,04 % | 80,24 % | 80,03 % |
| 27 décembre (calibration) | 47,97 % | 47,57 % | 47,72 % | 46,57 % | 46,68 % |

Les 480 simulations à faible charge ne déclenchent aucune relance. Sur les 1 440 simulations, les comptes sont conservés et aucun plafond activé n’est dépassé. Garder C2 seul comme référence de simulation. Le gain de volume précédemment observé avec A + R ne se confirme pas ici. Aucun changement de production.

## CM04 · Comparaison directe avec C2 et observation du Studio

[576 simulations appariées](cm04-direct.csv) avec `python -m tools.cm04_retries --days --direct`. Les profils, permutations et paramètres sont ceux de la section précédente. Aucune régulation ni relance. CM04 utilise le sélecteur de référence et C2 départage certains modèles froids à risque au sein du même projet, à rang et seconde d’arrivée identiques. Les 288 lignes C2 reproduisent toutes les mesures communes du précédent CSV. Sur les 96 paires à faible charge, mêmes demandes servies et même P95. Sous contention, 48 paires par jour donnent les taux de service suivants.

| Décembre | CM04 | C2 | Solde C2 en demandes | Victoires / égalités / défaites C2 |
| --- | ---: | ---: | ---: | ---: |
| 24 | 57,846 % | 57,478 % | −71 | 13 / 16 / 19 |
| 25 | 80,661 % | 80,774 % | +48 | 16 / 22 / 10 |
| 26 | 80,878 % | 81,042 % | +156 | 17 / 22 / 9 |
| 27 (calibration) | 47,901 % | 47,971 % | +46 | 20 / 4 / 24 |

Sur les 157 200 demandes simulées des 24 au 26, C2 sert 4 020 demandes supplémentaires mais en perd 3 887 servies par CM04. Le solde de 133 correspond à +0,085 point (77,992 % à 78,077 %). La moyenne des P95 des attentes des demandes démarrées baisse de 167 ms, avec 1,42 chargement et 5,95 s de transition supplémentaires par série en moyenne. La plus forte baisse par couple et répartition touche B avec Inkling sur 40/30/20/10 (−1,77 point). Les quatre jours réunis donnent +179 sur 222 960 demandes. Les permutations ne sont pas indépendantes et le gain n’est pas constant. Maintenir CM04 comme référence.

### Observation passive sur le Mac Studio

[Compteurs du Monitor](cm04-observation.csv) et [procédure](../../outputs/studio-sync/sse-1.5/docs/studio-qualification.md#cm04-versus-c2-and-passive-monitor-preflight). Le 28 décembre, exécution ponctuelle à priorité réduite du [lecteur](../../outputs/studio-sync/sse-1.5/tools/cm04_observe.py) transmis par entrée standard. Lecture seule de history.sqlite3, sans requête moteur, installation ni tâche persistante. Arrêt si journal SQLite présent, fichier modifié pendant la lecture ou budget dépassé.

Les 24, 25, 26 et 27 décembre CET donnent respectivement 184, 676, 1 443 et 761 premières admissions. Sur 3 067 entrées et 3 064 premières admissions, aucune admission avec plusieurs demandes encore en attente dans l’archive. Aucun modèle inconnu à ces instants, aucune réadmission détectée ni intervalle manquant. Cette mesure exclut les appels hors file et ne décrit pas la concurrence entre générations déjà lancées.

Reprendre ponctuellement sur des journées closes en cas de contention naturelle. Relever les admissions avec plusieurs modèles puis celles avec plusieurs modèles arrivés dans la même seconde. Une telle coïncidence ne suffit pas à valider C2. Le Monitor ne fournit pas le projet fiable ni tout l’état de sélection. Avant tout départage réel, comparer hors ligne deux copies d’un même état anonymisé incluant priorités, éligibilité, échéance, consommation, résidences et reports. Ne prendre aucun bail et ne réinjecter aucune décision. En l’absence de cas exploitables, la qualification réelle reste ouverte.

## CM04 · Observation parallèle à état identique

[Comparateur](../../outputs/studio-sync/sse-1.5/tools/cm04_shadow.py) et [protocole](../../outputs/studio-sync/sse-1.5/docs/studio-qualification.md#cm04-and-c2-shadow-mode). Dans la copie 1.5, la passerelle accepte un observateur facultatif désactivé par défaut. À la sélection, les identifiants sont remplacés par des numéros propres à chaque capture. Deux copies utilisent la même horloge, les mêmes éligibilités, poids, limites, résidences, reports et consommation passée. Seul le sélecteur d’origine décide. Le consommateur séparé ne reçoit aucun accès à la file et ne renvoie aucun ordre. Quatre captures peuvent attendre. Les suivantes sont abandonnées et comptées. L’état reste en mémoire. La pseudonymisation ne justifie pas la conservation de captures individuelles.

[32 simulations à trajectoire CM04 unique](cm04-parallele.csv), graine 20261290, quatre répartitions, rafales de 8 toutes les 60 s avec délai de 300 s ou de 32 toutes les 120 s avec délai de 180 s. Les choix C2 ne modifient jamais l’état suivant.

| Profil de décembre | Décisions comparées | Choix différents |
| --- | ---: | ---: |
| 24 | 1 851 | 7 |
| 25 | 5 738 | 15 |
| 26 | 12 964 | 34 |
| 27 | 5 105 | 19 |
| Total | 25 658 | 75 |

Les 75 divergences (0,29 %) conservent le projet et le rang. La somme des différences locales de chargement médian vaut −61,983 s. Elle ne représente pas un gain mesuré de bout en bout. Deux exécutions du laboratoire donnent un CSV identique.

**Studio, 28 décembre.** La [sonde de capacité](../../outputs/studio-sync/sse-1.5/tools/cm04_studio_probe.py) a lu uniquement le schéma et les compteurs SQLite à priorité réduite, sans installation. Zéro demande en attente, aucun bail détenu et aucune colonne projet dans jobs. Cette file aval ne fournit pas l’état de présélection. Zéro comparaison réelle. Ne pas inventer les projets ou les états de résidence. La qualification en conditions réelles nécessite une source en amont et une mesure préalable du coût de capture en environnement isolé. Aucun observateur persistant ni changement de production.

## CM04 · Coût de l’observation et raccordement Studio

[Mesures brutes](cm04-cout.csv) et [mémoire des captures](cm04-memoire-observateur.csv). Banc local sur Mac mini arm64, Python 3.14.7, environnement de développement existant. Passerelle ASGI 1.5 isolée, sessions CM03 et SQLite temporaires, Qwen4 simulé résident, aucun moteur réel. Quatre paires de processus par charge, ordre alterné avec et sans observation, quatre appels de chauffe puis 64 requêtes chronométrées par processus, moitié HTTP et moitié SSE. Les 512 requêtes observées sur 1 024 ont toutes été comparées, sans perte. Ce test couvre le coût du chemin de décision avec un modèle unique. Il ne valide pas les arbitrages multimodèles sur le Studio.

| Moyennes des quatre processus par variante | Série sans | Série avec | Rafales de 8 sans | Rafales de 8 avec |
| --- | ---: | ---: | ---: | ---: |
| CPU processus par requête (ms) | 6,469 | 6,677 | 7,073 | 7,382 |
| Latence P50 (ms) | 5,625 | 5,833 | 27,270 | 28,577 |
| Latence P95 (ms) | 6,016 | 6,575 | 44,905 | 47,255 |
| Pic RSS processus (Mio) | 81,32 | 81,38 | 81,58 | 82,26 |

Surcoût CPU moyen de 0,209 ms en série et 0,309 ms en rafale. La capture côté propriétaire prend 29,8 et 37,0 µs, le consommateur utilise 139 et 161 µs CPU par demande. Le P95 inclut la réponse complète. Son écart varie de +0,25 à +1,35 ms en série et de +1,21 à +3,78 ms en rafale. Le pic RSS inclut Python et pytest. En rafale, une paire à +2,50 Mio tire la moyenne vers le haut. Ce différentiel ne mesure pas directement les allocations de l’observateur.

Mesure complémentaire tracemalloc avec consommateur arrêté. Quatre captures de huit demandes et 64 intervalles atteignent 60 672 octets au pic. À la limite testée de 256 demandes et 4 096 intervalles, le pic atteint 2 353 976 octets (2,24 Mio). Le cinquième envoi est abandonné dans les quatre cas. Ces valeurs excluent le moteur, le propriétaire et le fil consommateur. Elles ne constituent pas une borne du RSS en production.

**Raccordement préparé, désactivé.** [Procédure et retrait](../../outputs/studio-sync/sse-1.5/docs/studio-qualification.md#scoped-studio-attachment-and-cost-qualification). Le [consommateur](../../outputs/studio-sync/sse-1.5/tools/cm04_worker.py) se raccorde à un propriétaire 1.5 inactif avant ouverture des routes. Correspondance exacte des identifiants physiques, conservation des identités authentifiées CM03 côté propriétaire, arrêt après vidange. Une résidence absente reste indisponible. Le contrôle passif du Studio confirme la 1.4.2rc1 et l’absence du point cortexmux.admit dans les fichiers contrôlés. Aucun déploiement, redémarrage ou trafic moteur. Avant observation sur le matériel cible, reproduire le banc dans une instance 1.5 indépendante, vérifier la source de résidence réelle et qualifier plusieurs modèles avec un historique long.

## CM04 · Passerelle isolée sur Mac Studio

Le 28 décembre 2026, installation hors ligne de la copie 1.5.0.dev0 dans `~/cm04-lab-1.5.nCBI64OR` sur Mac-Studio-Uno (23 Mio, Python 3.14.10). [Procédure de reproduction](../../outputs/studio-sync/sse-1.5/docs/studio-qualification.md#mac-studio-offline-benchmark). Le lanceur utilise un environnement privé, la priorité nice 18 et un profil macOS qui refuse par défaut les accès. Contrôle avant mesure des interdictions réseau entrantes, sortantes et de liaison à un port, échec attendu d’une liaison locale sur port éphémère, accès refusé aux répertoires CortexMux de production et oMLX. Passerelle et client en mémoire, sessions temporaires, SQLite privé et réponses oMLX simulées. Aucun service lancé en permanence. Les processus partagent le matériel du Studio avec la production. L’effet éventuel sur ses latences n’a pas été mesuré.

[48 processus et mesures individuelles](cm04-studio-cout.csv). Quatre paires indépendantes par profil, ordre alterné, 4 appels de chauffe puis 48 appels chronométrés par processus. Qwen4, Inkling et Nano alternent avec 16 appels chacun, moitié HTTP et moitié SSE, le dernier modèle simulé étant considéré résident. La condition zéro conserve les appels de chauffe. Les autres remplacent l’historique de chauffe par 256 ou 1 024 intervalles séquentiels entre deux projets sur 800 s dans la fenêtre de 900 s. Les 1 152 demandes instrumentées sur 2 304 ont toutes été comparées, sans rejet de capture ni état indisponible.

Moyennes par variante. CPU du processus par demande et moyenne des P95 des réponses complètes en millisecondes. Les colonnes doubles indiquent sans puis avec observateur. RSS en Mio, différence des pics moyens des processus incluant le banc. Écarts calculés avant arrondi.

| Intervalles ajoutés | Rafale | CPU sans / avec | P95 sans / avec | Écart P95 | Écart RSS |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 1 | 5,40 / 5,56 | 5,26 / 5,41 | +0,15 | +0,039 |
| 0 | 8 | 5,88 / 6,24 | 37,01 / 39,20 | +2,20 | +0,145 |
| 256 | 1 | 6,71 / 7,39 | 6,63 / 7,57 | +0,94 | +0,109 |
| 256 | 8 | 8,17 / 9,21 | 56,71 / 65,28 | +8,57 | +0,090 |
| 1 024 | 1 | 20,87 / 28,19 | 21,57 / 29,60 | +8,03 | −0,004 |
| 1 024 | 8 | 32,84 / 43,26 | 271,00 / 355,06 | +84,07 | +0,117 |

À 1 024 intervalles par rafales de huit, la hausse du P95 varie de 81,32 à 87,63 ms selon la paire. La capture prend 103 µs en moyenne. Le fil de comparaison consomme 10,20 ms CPU par requête. Dans un profilage distinct (`sh run.sh profile_shadow.py`, 20 comparaisons, huit candidats, 1 024 intervalles), engine_seconds occupe 0,288 s en temps propre sur 0,331 s au total. Il parcourt tous les intervalles pour chaque segment temporel, y compris si aucun intervalle ne se chevauche. Le profilage ne mesure pas directement la part de latence imputable à cette fonction.

[Allocations Python des quatre captures en attente](cm04-studio-memoire.csv), consommateur arrêté. Avec huit candidats, le pic atteint 157 528 octets à 256 intervalles et 544 488 à 1 024. Au maximum testé (256 candidats, 4 096 intervalles), il atteint 2 353 792 octets, soit 2,24 Mio. Dans chaque cas, la cinquième capture est abandonnée. Les mesures excluent l’inférence, la mémoire des modèles et le trafic réseau.

**Décision proposée.** Garder l’observation désactivée en production. Optimiser le calcul pour les historiques séquentiels, conserver la répartition exacte du temps partagé en cas de chevauchement et vérifier l’identité des décisions avant de rejouer le même banc sur le Studio.

## CM04 · Optimisation du temps moteur et validation sur le Studio

Le 28 décembre 2026, [engine_seconds](../../outputs/studio-sync/sse-1.5/tools/admission_lab.py) additionne les durées entières des intervalles chronologiques disjoints en temps linéaire. Pour les données désordonnées ou concurrentes, la fonction trie les bornes, cumule la part exacte d’un intervalle actif entre deux bornes et attribue à chaque intervalle la différence des cumuls. Deux demandes du même projet reçoivent chacune leur part. Aucune conversion flottante.

[Tests indépendants](../../outputs/studio-sync/sse-1.5/tests/unit/test_cm04_engine_seconds.py) sur 3 000 cas aléatoires dans les deux sens, calcul de référence unité par unité, intervalles ouverts, dupliqués, discontinus et tronqués. Contrôles supplémentaires jusqu’à 4 096 intervalles. [Comparaison des traces](cm04-identite-decisions.csv) sur les 576 relectures des 24 au 27 décembre avec les mêmes quatre répartitions, six scénarios et graines 20261290 à 20261292. Les deux traces de 51 651 334 octets sont identiques octet par octet. Chaque politique est comparée à sa propre version précédente, y compris choix effectif, choix équitable, scores exacts, bornes temporelles, état du lot, reports et bilan final. Aucune différence sur 265 506 décisions CM04 et 265 685 décisions C2. C2 dispose déjà de son calcul séquentiel distinct.

[Mesures initiales](cm04-studio-cout.csv) et [nouvelle série](cm04-studio-cout-optimise.csv). Même laboratoire isolé, même pilote, source précédente conservée dans admission_lab.before. Confinement revérifié avant le lancement. Quatre paires de processus par charge, 48 processus, 2 304 requêtes chronométrées hors chauffe. Les 1 152 demandes instrumentées ont toutes été comparées, sans perte. Les deux versions bénéficient de l’optimisation du sélecteur CM04, avec ou sans observation. Moyennes des P95 par processus et écarts CPU par demande en millisecondes. RSS en Mio, différence moyenne des pics avec et sans observation après optimisation.

| Historique | Rafale | P95 observé avant → après | Surcoût P95 avant → après | Surcoût CPU avant → après | Écart RSS après |
| ---: | ---: | ---: | ---: | ---: | ---: |
| Court | 1 | 5,41 → 5,36 | 0,15 → 0,05 | 0,154 → 0,091 | −0,043 |
| Court | 8 | 39,20 → 37,28 | 2,20 → 0,91 | 0,361 → 0,146 | +0,086 |
| 256 | 1 | 7,57 → 5,31 | 0,94 → 0,16 | 0,678 → 0,148 | +0,086 |
| 256 | 8 | 65,28 → 40,13 | 8,57 → 3,47 | 1,036 → 0,445 | +0,117 |
| 1 024 | 1 | 29,60 → 6,11 | 8,03 → −0,72 | 7,313 → −0,483 | +0,055 |
| 1 024 | 8 | 355,06 → 55,70 | 84,07 → 10,53 | 10,424 → 0,665 | +0,328 |

À 1 024 intervalles et huit demandes, le P95 sans observation passe de 271,00 à 45,17 ms. Le surcoût P95 varie de 2,48 à 27,88 ms sur les quatre paires. Le fil de comparaison consomme 0,311 ms CPU par requête contre 10,197 ms auparavant. Le profilage séparé de 20 comparaisons passe de 331 à 29 ms, dont 8 ms de temps propre dans engine_seconds contre 288 ms. Pic tracemalloc de 2 353 976 octets pour quatre captures au maximum testé. Le RSS inclut tout le processus. Les écarts négatifs en série reflètent la dispersion des mesures et ne prouvent aucun gain dû à l’observation.

Le laboratoire est arrêté, sans changement du déploiement 1.4.2rc1. Les modèles et historiques sont simulés. L’effet éventuel du partage du matériel sur les latences de production n’a pas été mesuré. Maintenir l’observation désactivée en production et préciser la dispersion du P95 sur davantage de répétitions avant activation.

## CM04 · Stabilité du P95 et surcharge prolongée

[80 processus sur le Mac Studio](cm04-studio-stabilite.csv) le 28 décembre 2026. Même laboratoire 1.5 isolé, priorité réduite, réseau et accès aux répertoires de production interdits. Historique initial de 1 024 intervalles, trois modèles simulés, appels HTTP et SSE à parts égales. Vingt paires par profil avec ordre alterné, quatre appels de chauffe puis 48 mesures par processus. Sur 3 840 réponses mesurées, les 1 920 demandes avec observation ont toutes été comparées. Le P95 de chaque processus est la 46e durée sur 48 classées par ordre croissant. Le surcoût est calculé dans chaque paire avant agrégation.

| Profil | Moyenne P95 sans / avec (ms) | Surcoût moyen | Médiane des écarts | Min → max | Paires avec hausse |
| --- | ---: | ---: | ---: | ---: | ---: |
| Série | 5,41 / 5,81 | +0,41 ms | +0,30 ms | −0,21 → +2,53 ms | 18 / 20 |
| Rafales de 8 | 38,86 / 42,26 | +3,40 ms | +2,72 ms | −2,83 → +25,74 ms | 17 / 20 |

En rafales, le P95 avec observation varie de 40,05 à 69,30 ms. Deux paires dépassent 8 ms de surcoût, dont la première à +25,74 ms. Toutes les valeurs sont conservées. La moyenne précédente de +10,53 ms sur quatre paires reste sensible aux pointes. Les nouvelles mesures montrent un surcoût habituel plus faible et une dispersion persistante. Aucun seuil d’acceptation n’était fixé. Le coût CPU moyen supplémentaire est de 0,31 ms en série et 0,48 ms en rafales, avec des écarts moyens de pic RSS de +0,09 et +0,23 Mio.

### Surcharge et reprise du consommateur

[154,45 s de mesures](cm04-studio-surcharge.csv) dans la passerelle isolée. Deux rafales de huit par cycle avec un délai minimal de 0,5 s entre les débuts de rafales. Après dix cycles normaux, retard artificiel de 125 ms par comparaison durant 60 cycles, blocage du seul consommateur durant 60 cycles, puis reprise durant 15 cycles. Les 2 320 appels ont abouti (1 160 HTTP et 1 160 SSE). Les P95 ci-dessous sont calculés sur les durées individuelles de chaque phase, sans moyenne par cycle.

| Phase | Réponses | Comparaisons terminées | Captures abandonnées | Restantes en fin de phase | P95 (ms) | Pic RSS cumulé (Mio) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Initiale | 160 | 160 | 0 | 0 | 82,85 | 85,20 |
| Ralentie | 960 | 449 | 509 | 2 | 102,00 | 89,84 |
| Bloquée | 960 | 0 | 957 | 5 | 112,13 | 91,36 |
| Reprise | 240 | 245 | 0 | 0 | 120,92 | 91,50 |

Au maximum, quatre captures attendent et une est en cours. Les cinq sont résorbées au premier relevé après déblocage (environ 1,00 s). Les 240 nouvelles demandes de reprise sont toutes observées. Sur toute la série, 854 comparaisons et 1 466 abandons de capture, aucun état indisponible ni incohérence. Le pic RSS concerne le processus entier, historique et doubles de test compris. Il ne prouve pas une stabilisation mémoire à long terme.

La couverture revient, mais le P95 ne redescend pas au niveau initial. L’historique passe de 1 024 à 3 344 entrées. Trois cycles présentent des pointes proches de deux secondes, dont une à 2 037 ms pendant la reprise. La série sans témoin simultané ne permet pas de les attribuer au consommateur. Les latences du service de production n’ont pas été mesurées.

**Limite confirmée sur le Studio.** Le [test de frontière](../../outputs/studio-sync/sse-1.5/tests/unit/cm04_soak.py) initialise 4 096 intervalles tous hors fenêtre. Quatre réponses réussies. Une comparaison à 4 096 entrées, puis trois états indisponibles à 4 097, 4 098 et 4 099. Le propriétaire administré conserve l’historique pour les extensions de fenêtre. La capture applique son plafond avant filtrage. Ce blocage persiste si la liste continue de croître, indépendamment de la capacité du consommateur. Maintenir l’observation désactivée en production. Corriger la sélection de l’historique utile sans perdre les garanties de changement de fenêtre puis répéter le test avec et sans observation.

## CM04 · Historique utile et diagnostic des pauses

La [capture](../../outputs/studio-sync/sse-1.5/tools/cm04_shadow.py) recherche par dichotomie le premier intervalle terminé après le début de la fenêtre courante, sur le registre séquentiel ordonné par date de fin. Elle tronque les intervalles à la fenêtre et ne compte que les durées positives des projets en attente. Les 4 096 premiers intervalles utiles sont acceptés. Si un 4 097e est nécessaire, la comparaison entière est déclarée indisponible pour éviter une décision biaisée. Le registre d’origine reste intact. Cette limite ne plafonne pas la mémoire du registre principal.

Sur le Studio, les quatre demandes avec 4 096 à 4 099 entrées brutes dont 4 096 expirées sont désormais toutes comparées, contre une sur quatre précédemment. Les tests locaux sur 12 000 entrées et six fenêtres successives retrouvent les consommations du registre complet. Les 25 658 décisions du laboratoire à état identique reproduisent le CSV précédent.

[Passerelle témoin](cm04-temoin.csv) et [passerelle observée](cm04-observee.csv). Deux sessions successives dans le laboratoire privé du Studio, 1 024 intervalles initiaux puis 2 320 appels de trois modèles simulés par session. Les phases du témoin reprennent les mêmes cadences sans consommateur. Les durées individuelles couvrent la réponse entière, y compris les pointes. Les maxima des sondes se recouvrent et ne sont pas cumulables. Le processus indépendant ne partage ni le verrou Python ni la file de la passerelle.

**Changements de fenêtre sur le Studio.** Le test isolé recharge successivement 900, 7 000, 1 800, 7 000 et 900 s avec 5 000 intervalles initiaux. Cinq réponses réussies. Les trois fenêtres courtes sont comparées. Les deux extensions dépassent le budget utile et sont signalées indisponibles. L’observation reprend dès le rétrécissement, sans perte des 5 000 entrées originales.

### Surcharge avec et sans observation

| Phase | Réponses par session | P95 témoin (ms) | P95 observé (ms) | Comparaisons terminées | Captures abandonnées |
| --- | ---: | ---: | ---: | ---: | ---: |
| Initiale | 160 | 77,61 | 90,43 | 160 | 0 |
| Ralentissement simulé | 960 | 99,01 | 101,03 | 450 | 506 |
| Blocage simulé | 960 | 111,56 | 111,87 | 0 | 959 |
| Reprise | 240 | 137,13 | 121,02 | 245 | 0 |
| Ensemble | 2 320 | 110,65 | 111,64 | 855 | 1 465 |

Les 4 640 réponses sont valides. Le P95 global vient des 2 320 durées par session. Les cinq captures encore en attente au déblocage ont été traitées dès le premier relevé de reprise. Aucun état indisponible sur le parcours observé, qui finit à 3 344 entrées. Le pic RSS du processus atteint 89,97 Mio sans observation et 91,73 Mio avec observation. Le temps CPU cumulé vaut respectivement 34,88 et 36,28 s. Les sessions successives ne permettent pas d’attribuer tous les écarts à l’observation.

### Origine des pointes proches de deux secondes

[Corrélation des sondes avec les événements macOS](cm04-pauses.csv). Dans le témoin, deux cycles culminent à 1,982 et 2,026 s. Avec observation, trois cycles atteignent 1,979, 1,981 et 2,016 s. Ces cinq cycles coïncident tous avec une interruption simultanée de la boucle, du fil témoin et du processus indépendant. Le temps maximal de présélection mesuré dans ces cycles reste inférieur à 2 ms et le ramasse-miettes à 1 ms. Les délais SQLite peuvent inclure la pause, mais le second processus n’utilise pas SQLite.

Les dix interruptions de la sonde indépendante (1,597 à 1,647 s) se terminent chacune à moins d’une seconde de l’événement DarkWake de sortie de Deep Idle suivant un Maintenance Sleep, selon pmset. Les cinq autres interruptions ne produisent pas de requête de deux secondes. L’hypothèse la mieux étayée est une pause système au passage veille/réveil qui affecte les tâches en vol. Le phénomène se reproduit sans observateur. Les sondes ne permettent pas d’attribuer toute la durée à la veille ni de corriger automatiquement le temps facturé. Le premier essai historique ne disposait pas de ces sondes. La conclusion porte sur la reproduction instrumentée.

Aucun changement des réglages d’énergie, de la file ou des services en production. La correction est limitée à la copie de développement et au laboratoire arrêté. Elle ne requiert aucune migration de données. Le raccordement au service 1.4.2rc1 reste distinct.

## CM04 · Répétition de migration réversible

[Plan de migration et de retour arrière](cm04-migration-studio.md). Le 28 décembre, sauvegarde privée vérifiée sur le Studio, 1 716 entrées et trois bases intègres. Retour en processus isolé 1.4.2rc1 → 1.5.0.dev0 → 1.4.2rc1 réussi, six modèles, 25 tests intégrés et contenu des bases inchangé. Aucun changement de production. La première observation réelle exige encore un raccordement passif ne modifiant pas l’ordre de sélection historique.

## CM04 · Présélection passive

[49 tests réussis en laboratoire Studio](cm04-migration-studio.md#présélection-passive-du-frontal-historique). Ordre, autorisations et réponses préservés sur les scénarios testés. Le frontal historique refuse les concurrents par HTTP 429. La comparaison à un candidat ne qualifie pas encore l’équité en file réelle.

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
