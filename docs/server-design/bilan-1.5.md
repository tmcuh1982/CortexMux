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
