# CM04 · Migration réversible et observation sur le Mac Studio

## Décision du 28 décembre 2026

**Répétition isolée réussie. Maintien de la production en 1.4.2rc1.** Les trois services macOS sont restés actifs. Aucun port ouvert par le laboratoire, aucune requête au moteur, aucun rechargement de service, aucun changement de routage ou de réglage énergétique. L’observation réelle reste désactivée.

La production actuelle sépare la passerelle clients du serveur. Dans la copie 1.5.0.dev0, CM04 exige un serveur ASGI intégré et des sessions CM03 vérifiées. Fournir directement un GatewayScheduler change la présélection. La comparaison CM04/C2 est passive vis-à-vis de ce sélecteur, mais son introduction peut modifier l’ordre antérieur. **Ne pas remplacer la passerelle existante par ce montage pour une simple mesure.** La première étape réelle doit conserver la décision existante et comparer deux sélections fictives à partir d’un état complet capturé avant la prise de bail. Un état incomplet doit rester indisponible.

## Point de restauration vérifié

- Studio, compte du propriétaire, `~/cm04-recovery-4rqlrww7`, répertoire privé 0700, manifeste publié à 15 h 27 min 05 s CET. Copie locale au Studio, sans redondance hors machine. Le manifeste contrôle les contenus et cibles de liens, pas les ACL ni l’authenticité face à une modification malveillante.
- 1 716 entrées vérifiées. Environnement Python installé hors caches, configuration server.toml, lanceur CM02, passerelle clients, Monitor et ses actifs, configuration propriétaire et trois fichiers LaunchAgent. La copie de la version installée évite de dépendre d’une ancienne roue potentiellement différente.
- Bases server-cm02.sqlite3, monitor/history.sqlite3 et monitor/calls.sqlite3. La première tentative contenant un bail a été écartée. La seconde a été prise à file vide, sans journal actif et avec contrôle de stabilité des fichiers. Les contrôles d’intégrité portent sur les copies. Il ne s’agit pas d’une transaction répartie. Actualiser le point après vidange lors d’une future bascule.
- Restent en place les jetons serveur et clients, paramètres oMLX, clés TLS, modèles, interpréteur système et routage externe. Leur présence a été contrôlée, sans les intégrer à la sauvegarde. Ce point de retour vise une mise à niveau sur la même machine, pas une perte du disque. Ne pas modifier ces dépendances lors de la bascule.

## Reproduire les contrôles sans toucher aux services

Exécuter sur le Studio dans le laboratoire privé déjà préparé. La première commande valide le confinement. Le contrôleur crée une restauration distincte, puis chaque processus applicatif s’exécute sous le bac à sable. L’échec d’une étape invalide la répétition.

```sh
cd "$HOME/cm04-lab-1.5.nCBI64OR" || exit 1
umask 077
sh run.sh check.py &&
nice -n 18 /Library/Frameworks/Python.framework/Versions/3.14/bin/python3 -S -B \
  -m tools.cm04_drill "$HOME/cm04-recovery-4rqlrww7"
```

Pour créer une nouvelle sauvegarde, utiliser dans ce même répertoire `nice -n 18 /Library/Frameworks/Python.framework/Versions/3.14/bin/python3 -S -B -m tools.cm04_backup`. Noter le nouveau nom et le fournir à la répétition. En présence de travail, de journaux non vides ou de fichiers changeants, différer sans forcer un checkpoint ou une annulation. Ne jamais utiliser un répertoire dépourvu de manifeste.

### Résultats

| Contrôle | 1.4.2rc1 restaurée | 1.5.0.dev0 | Retour 1.4.2rc1 |
| --- | --- | --- | --- |
| Configuration, politique wait, schéma SQLite 3 et file vide | Conforme | Conforme | Conforme |
| Refus sans jeton, santé authentifiée, contrat | Conforme | Conforme | Conforme |
| Catalogue client et opérations | 6 modèles | Identiques | Identiques |
| Construction Monitor et lecture des compteurs | Conforme | Conforme | Conforme |
| Intégrité et contenu logique des trois bases | Référence | Identiques | Identiques |

Les 25 tests CM03/CM04 intégrés ont réussi dans la copie candidate, y compris HTTP, SSE, retraits d’autorisation et observation avec moteur simulé. Ces essais utilisent leurs propres bases temporaires. Après le retour, les 1 716 entrées restaurées concordent avec la sauvegarde. Le contrôle final en processus neuf a pris 0,57 s. Ce temps ne couvre ni arrêt, ni vidange, ni restauration disque, ni redémarrage réel. Les tests de compatibilité sur données restaurées n’ont injecté aucune génération. Identifiants, certificat et index MFLUX de substitution. Aucun test de négociation TLS réelle, de trafic Tailscale, de génération matérielle ou de reprise des flux en cours.

## Conditions préalables à l’observation réelle

1. Prévenir le propriétaire et convenir d’une fenêtre de bascule avant toute action sur les services. Conserver la version 1.4.2rc1 sur son chemin initial. Installer la version candidate dans un répertoire versionné distinct, avec verrouillage des dépendances, du lanceur et du manifeste. Ne pas promouvoir le laboratoire ni ses identifiants fictifs.
2. Préparer un raccordement passif en amont. Vérifier la résolution CM03 côté serveur, les six modèles, les clients historiques sans session, les reçus, la révocation, les flux SSE et les appels hors file. Ne jamais déduire le projet d’un en-tête libre. Maintenir le chemin historique si une session manque et compter uniquement une observation indisponible, sans contourner l’autorisation. Qualifier la résidence des modèles simultanés et les échéances réelles.
3. En environnement isolé, démontrer que l’activation et le retrait de l’observateur préservent l’ordre, les appels, les autorisations et les réponses du chemin historique. Vérifier la désactivation sans redémarrage, la saturation et le retour après extension de fenêtre. Contrôles effectués pour le frontal seul et, séparément, pour les fenêtres du simulateur. La capture complète de la file reste ouverte. Le laboratoire ne suffit pas à autoriser la mise en service.
4. Préparer les définitions de services candidates en dehors de LaunchAgents. Comparer les chemins, utilisateurs, ports, limites, accès TLS, routes et autorisations. Conserver les protections de bouclage, l’accès propriétaire au Monitor et le routage existant. Vérifier le retour sur une copie avec écritures synthétiques si la version candidate modifie le schéma ou le format des événements. Exclure toute migration irréversible pendant ce pilote.

## Déroulement futur sous contrôle du propriétaire

1. Relever versions, empreintes, état des trois agents, sessions actives, profondeur de file, baux, flux ouverts et compteurs. Enregistrer une référence de latence et d’erreurs à charge comparable. Définir avec le propriétaire les seuils de suspension. Ne pas confondre les pauses de veille du Studio avec le coût de l’observateur.
2. Suspendre les nouvelles admissions en amont dans la fenêtre convenue. Attendre la fin des flux et des baux, y compris le travail non visible dans la file. Le lanceur actuel prévoit 630 s de grâce. En cas de doute, différer la bascule. Ne jamais tuer une génération, rejouer une demande incertaine ou effacer un bail.
3. Après vidange, produire une nouvelle sauvegarde vérifiée et répéter sa restauration. Conserver les trois définitions d’origine. Basculer les composants nécessaires, serveur avant passerelle clients, Monitor en dernier si nécessaire. Un seul propriétaire de la file et du port à tout instant. Garder l’observation désactivée pour les contrôles initiaux.
4. Contrôler santé, refus sans jeton, séparation des clients, catalogue, autorisations, activité moteur, file et statistiques. Rouvrir progressivement. Une fois la référence stable, observer un périmètre restreint de trafic naturel, puis élargir. Aucun appel de qualification supplémentaire au moteur. Compter admissions éligibles, comparaisons, données indisponibles, abandons, divergences de rang ou projet, latences et RSS. Conserver uniquement les agrégats. Sans contention multi-modèle, la validation de C2 reste ouverte.

## Arrêt et retour arrière

- **Incident limité à l’observation.** Désactiver la capture, laisser finir les comparaisons en cours et vérifier que le flux historique continue. Arrêter le pilote dès une décision modifiée, une fuite d’identité, une divergence de rang ou projet inexpliquée, une perte de couverture persistante ou un dépassement du budget de latence convenu.
- **Incident applicatif.** Suspendre les admissions, vider sans annulation, conserver les journaux et l’état récents. Arrêter le frontal candidat avant son serveur. Réactiver les anciens chemins et définitions, puis démarrer le serveur, la passerelle clients et le Monitor. Vérifier la version 1.4.2rc1, les contrôles du tableau, les dernières demandes et l’absence de bail orphelin avant réouverture.
- **Données.** Garder les bases les plus récentes lorsqu’elles sont compatibles. Ne jamais écraser des opérations postérieures à la sauvegarde. En cas de corruption ou de schéma incompatible, isoler les fichiers récents avec leurs journaux, restaurer dans un répertoire neuf, vérifier et rapprocher les événements avant toute substitution. Laisser les admissions suspendues si le rapprochement est incomplet. Ne jamais utiliser directement les fichiers de test comme restauration de production.
- **Clôture.** Vérifier qu’aucun processus candidat ne tourne, consigner le motif, les versions, les écarts et l’heure de reprise. Conserver le dernier point vérifié sur le Studio selon la politique de rétention.

[Feuille de route](05-roadmap.md) · [Bilan 1.5](bilan-1.5.md)

## Présélection passive du frontal historique

Dans la copie 1.5, `create_gateway(passive=...)` conserve le sémaphore historique et exclut le sélecteur actif. Le commutateur local est éteint par défaut. Après les contrôles du frontal et le refus éventuel pour occupation, un POST chat peut alimenter une simulation sans attente du résultat. Aucun en-tête de projet fourni par le client ne fait autorité. La session vérifiée ou une association locale univoque fournit le projet. Un projet, modèle ou état de résidence inconnu rend la mesure indisponible. Aucun jeton, message ou identifiant de corrélation ne passe au consommateur.

**49 tests réussis sur le Mac Studio** dans le laboratoire 1.5 avec refus réseau vérifié, ASGI en mémoire, identités de test et moteur simulé.

- Référence JSON issue du fichier client_gateway.py de la sauvegarde 1.4.2rc1, chargé avec les dépendances du laboratoire 1.5. Par passage, 17 réponses dont huit refus 429 pendant un appel retenu, deux 401 et une erreur 503. Identité des sept appels transmis dans l’ordre (méthode, chemin, en-têtes, corps), des statuts, en-têtes et octets reçus. Catalogue et retrait de jeton inclus.
- Comparaison 1.5 désactivée et active en JSON et SSE, puis saturation forcée (deux pertes sur six échantillons) et exception systématique. Même trace. Désactivation en cours de requête et réactivation sur la même instance. Contrôles CM03 séparés avec révocations, restrictions, reçus et usurpation. Les tests de fenêtre portent sur le simulateur.
- Le frontal refuse les concurrents. Sa simulation repart sans historique avec un candidat unique. Un échantillon ne prouve ni admission moteur ni équité en contention. Le SSE est comparé en 1.5 sur les octets reçus, sans mesure du rythme des fragments.

**Avant toute bascule**, qualifier la source fiable et fraîche de résidence, les associations historiques et la coexistence CM03, puis la capture complète avant bail avec historique réel. Mesurer le coût sur ce chemin. Aucun changement de service ou de configuration en production.

## CM04 avant attribution du moteur

94 tests réussis dans le laboratoire privé du Studio, dont 19 nouveaux cas. Le confinement a bloqué les connexions entrantes, sortantes et l’ouverture de ports. Inspection de copies temporaires de la sauvegarde 1.4.2rc1 limitée aux champs de schéma et au catalogue. Aucun accès au moteur actif.

| Information | Preuve obtenue | Limite |
|---|---|---|
| Client et projet | Le Monitor conserve le client. Les tables calls et jobs ne portent pas le projet. Un client de test partagé peut relever de deux projets selon sa session CM03. | En mode historique, seule une association locale unique est admise. Une délégation invalide interdit tout repli. Aucun projet réel attribué par déduction. |
| Résidence | Trois identifiants physiques attendus sur six modèles configurés. Tests sur réponses oMLX synthétiques pour Nano, Inkling, Qwen4, Inkling avec Qwen4 et liste vide. | Une mesure doit dater de moins de cinq secondes, être postérieure au dernier changement et décrire un moteur au repos. Chargement, activité, données incomplètes ou incohérentes rendent la résidence inconnue. La présence au catalogue ne prouve pas le chargement actuel. |
| File SQLite | Douze propriétaires concurrents, deux projets, trois modèles. Un seul bail, ordre FIFO identique avec et sans capture. Les douze instantanés vont de douze lignes à une. | Une ressource SQLite à la fois. Les refus 429 et les appels directs hors file sont invisibles. |

Le banc fournit un tampon privé distinct par tentative. Dans la transaction gagnante, après le choix historique et avant l’écriture du jeton, il relève les lignes par ordre d’insertion et les identifiants admissibles. Lecture du tampon uniquement après validation de la transaction. Un test sépare quatre lignes dont une admissible, une en refroidissement, une différée et une expirée. À 257 lignes, aucune capture partielle et le bail reste attribué. Aucun changement de schéma. Les identifiants locaux restent dans le banc, la comparaison reçoit des alias.

La première simulation suppose une ressource neuve, des attentes de même durée, des arrivées à la seconde et les rangs 1 à 3. Elle refuse une association absente, une reprise ou un modèle précédent. Pour les admissions suivantes, raccorder les projets vérifiés aux identifiants de file, la télémétrie horodatée et l’historique des temps moteur et des lots. Mesurer ensuite le coût du relevé sous verrou. Le raccordement de bout en bout et la mise en service restent ouverts.

## CM04 sous contention avec historique

**96 tests réussis sur le Studio isolé.** La passerelle intégrée transmet le projet de la session CM03 vérifiée au moyen d’un contexte local réinitialisé en sortie. Le banc associe ce projet à la clé SQLite avant insertion. Deux sessions du même client alternent en HTTP et SSE. Les tests vérifient la révocation, l’en-tête falsifié, les intervalles restitués au bon projet, la panne du consommateur et l’absence de télémétrie exploitable. Aucune association implicite pour les clients historiques.

Les échantillons oMLX simulés ont un horodatage source et expirent après cinq secondes au plus ou dès la fin d’un appel. Le chronomètre monotone couvre l’appel fournisseur simulé, transport et consommation du flux compris. Il exclut l’attente SQLite et les contrôles préalables. Ce temps ne mesure pas directement le GPU. Les décisions utilisent le service constaté sur cette ressource neuve. Elles ne cumulent aucun avantage de lot fictif. Le banc renonce aux comparaisons si l’historique devient incomplet ou dépasse 4 096 intervalles.

### Mesures du Studio en millisecondes

Deux séries, chacune de huit blocs alternés sans et avec capture, 32 tours par bloc. À chaque tour, 24 concurrents sur 256 demandes FIFO, huit projets et trois modèles. Le banc injecte des associations synthétiques et un service simulé de 1 ms hors chronométrage. La vérification CM03 de bout en bout est testée séparément. Percentiles inclusifs calculés sur les durées regroupées.

| Durée | Médiane sans | Médiane avec | P95 sans | P95 avec |
|---|---:|---:|---:|---:|
| Section SQL gagnante sous verrou | 1,3885 | 1,9741 | 1,7132 | 2,5075 |
| Attribution gagnante avec attente | 37,1675 | 30,3819 | 80,4594 | 80,8152 |
| Toutes les tentatives | 32,0285 | 32,7866 | 71,8646 | 69,6028 |
| Préparation et transmission après transaction, deuxième série | — | 1,9498 | — | 2,6448 |

6 144 tentatives par mode, 256 gagnants par mode, 128 mesures après transaction. Un seul bail par tour et ordre FIFO conservé. Les 256 captures ont été comparées sans perte ni incohérence. La section SQL exclut acquisition du verrou, ouverture, initialisation et validation finale. Le coût après transaction inclut l’anonymisation et la mise en file, sans attendre la comparaison. Les variations d’attente ne prouvent aucun gain de débit. Aucune mesure de latence HTTP réelle.

**Suite proposée.** Réduire la seconde lecture SQL sous verrou et le coût de préparation des 256 candidats. Vérifier à nouveau l’identité des ensembles admissibles et des résultats sous charge mixte. L’adaptateur reste limité à un processus isolé avec base neuve. Aucun raccordement de production.

## CM04 sous charge mixte après optimisation

Le chemin observé conserve l’ordre SQLite et calcule l’admissibilité dans la projection de la première lecture. Les lignes différées restent visibles. Le contrôle de capacité reste appliqué avant le choix historique. La seconde lecture complète disparaît. Chaque projet reçoit un alias réutilisé uniquement dans son instantané. Le constructeur de candidat anonyme est vérifié contre la copie de référence pour tous les champs.

**Banc du Mac Studio isolé.** Deux séries de douze blocs en ordre inversé, 32 tours par bloc, 24 concurrents et 256 demandes en file. Trois priorités, 32 demandes différées, huit projets inégalement représentés, trois modèles simulés, résidence variable et service de 1 à 8 ms. Les gagnants attendus restent les premiers candidats interactifs. Les 18 432 tentatives ont produit un seul bail par tour. Les deux modes observés ont traité chacun 256 captures sans perte ni incohérence. 99 tests réussis sur le Studio, dont la comparaison des candidats anonymisés et des résultats CM04/C2 sur des états déterministes.

Chaque cellule donne la médiane puis le P95 en millisecondes, calculés sur les durées regroupées des deux séries. Par mode, 256 gagnants et 6 144 tentatives.

| Mesure | Sans capture | Avant optimisation | Après optimisation |
|---|---:|---:|---:|
| Section SQL gagnante | 1,3271 / 1,6689 | 2,0199 / 2,5176 | 1,3805 / 1,7179 |
| Préparation et transmission hors verrou | — | 1,9474 / 2,4266 | 1,3264 / 1,6373 |
| Gagnant avec attente | 27,3406 / 76,7369 | 34,5616 / 77,4202 | 36,4536 / 79,2515 |
| Ensemble des tentatives | 31,1217 / 69,2094 | 32,6354 / 71,5701 | 32,8946 / 70,8577 |

La médiane SQL diminue de 31,7 % et celle de la préparation de 31,9 %. Cette dernière mesure comprend aussi la construction des candidats et la transmission au consommateur. L’attente du gagnant comprise dans la durée totale reste à analyser. La médiane totale augmente dans les deux séries (31,91 à 36,45 ms puis 35,07 à 37,91 ms). Le P95 du gagnant évolue en sens opposé selon la série. Aucun gain de latence client établi. Instrumenter séparément l’attente du verrou de fichier, les reprises, l’ouverture SQLite et la validation avant un éventuel pilote. Aucun changement de production.

## CM04 · Origine du délai supplémentaire

Sur le Studio confiné, la médiane de l’attribution gagnante passe de 35,1003 à 36,9821 ms (+1,8818 ms). Le P95 passe de 77,6133 à 77,3870 ms. Le premier essai avait donné +1,8920 ms en médiane. Ses traces ne séparaient pas les étapes. En retirant SQL et transmission pour chaque gagnant de cet essai, la médiane du reste passe de 31,3225 à 33,8536 ms. Les mesures détaillées ci-dessous proviennent exclusivement du nouveau passage.

**Protocole.** Deux copies instrumentées privées, 16 blocs alternés de 32 tours sur la même charge mixte, 24 concurrents et 256 demandes dont 32 différées. 12 288 tentatives, 256 gagnants par version. Chronomètre monotone, somme des phases vérifiée pour chaque tentative. Même ordre attendu, aucune capture perdue. Pas de modification du code servi, du verrou ou des délais de reprise.

| Phase du gagnant en ms | Moyenne avant | Moyenne optimisée | Médiane avant | Médiane optimisée |
|---|---:|---:|---:|---:|
| Préparation et ouverture du fichier de verrou | 1,1798 | 1,2434 | 1,1620 | 1,2013 |
| Acquisition du verrou POSIX, pauses incluses | 31,8201 | 33,5361 | 29,3007 | 31,5826 |
| Vérifications du fichier et connexion SQLite | 0,2138 | 0,2166 | 0,1720 | 0,1704 |
| WAL et BEGIN IMMEDIATE | 0,4133 | 0,4197 | 0,4321 | 0,4272 |
| Schéma et politique | 0,0297 | 0,0293 | 0,0295 | 0,0299 |
| Corps SQL | 1,8648 | 1,2910 | 1,9958 | 1,3654 |
| COMMIT | 0,3258 | 0,3270 | 0,3328 | 0,3388 |
| Fermeture SQLite | 0,5027 | 0,5111 | 0,5082 | 0,5241 |
| Libération du verrou | 0,0077 | 0,0074 | 0,0072 | 0,0072 |
| Après libération, transmission comprise | 1,8534 | 1,2658 | 2,0067 | 1,3515 |
| Total | 38,2111 | 38,8474 | 35,1003 | 36,9821 |

**Décomposition additive sur les moyennes.** Acquisition +1,716 ms, reste −1,080 ms, total +0,636 ms. Les médianes ne s’additionnent pas. Les échecs de prise de verrou passent en moyenne de 3,375 à 3,570 par gagnant. Les pauses aléatoires de 2 à 12 ms cumulées passent de 23,590 à 25,130 ms demandées et de 31,616 à 33,350 ms constatées. Ces pauses font partie de l’acquisition. Le temps cumulé sous verrou des prédécesseurs passe de 20,073 à 21,478 ms et recouvre une partie de ces pauses. Le rang moyen du gagnant passe de 12,18 à 12,59.

**Contrôle à ordre fixe.** 3 072 tentatives non gagnantes en série, douze demandeurs, quatre blocs, capture activée puis désactivée en alternance. Avec 32 lignes différées, la médiane SQL optimisée avec capture vaut 0,256 à 0,257 ms contre 0,234 à 0,235 ms sans capture. Sans ligne différée, cette pénalité disparaît. La nouvelle lecture matérialise les lignes différées avant de savoir qui gagne. Ce coût contribue à la contention. Sa part exacte dans la variation de médiane reste indéterminée du fait des réveils aléatoires et du rang variable.

**Suite proposée.** Tester une lecture en deux temps qui conserve le filtre d’admissibilité pour tous et complète uniquement les données manquantes du gagnant dans la même transaction avant bail. Comparer à rang contrôlé puis sous concurrence naturelle, sans modifier simultanément les pauses. Aucun déploiement.

## CM04 · Lecture SQL en deux temps

Le premier SELECT filtre les candidats selon le groupe, la disponibilité, les échéances, les baux et les périodes de refroidissement. Les demandes écartées ensuite pour capacité restent dans cette première lecture. Seul le gagnant lit le complément SQL, avec les mêmes paramètres et le même instant dans la transaction avant attribution du bail. La fusion rétablit l’ordre rowid. Une ligne supplémentaire permet de détecter le dépassement de 256 lignes sans publier une capture partielle. La trace SQL du test vérifie l’absence de seconde lecture chez un concurrent perdant. Le banc couvre aussi l’échec du SELECT complémentaire.

### Comparaison avec la lecture unique

Studio isolé, chronométrage par phase, mêmes temporisations de 2 à 12 ms et même scénario mixte. 16 blocs alternés de 32 tours, 24 concurrents, 256 demandes dont 32 différées, trois modèles simulés et huit projets. 12 288 tentatives, 256 captures par version, un bail par tour et toutes les comparaisons traitées sur la série complète. Valeurs en ms, médiane puis P95.

| Mesure | Lecture unique | Deux temps |
|---|---:|---:|
| SQL cumulé des prédécesseurs | 10,089 / 22,525 | 7,895 / 21,359 |
| Acquisition du verrou par le gagnant | 31,460 / 75,028 | 27,964 / 73,392 |
| SQL du gagnant | 1,393 / 1,739 | 1,573 / 1,949 |
| Gagnant avec attente | 36,333 / 80,362 | 33,397 / 79,763 |
| Ensemble des tentatives | 33,784 / 72,884 | 32,083 / 70,575 |

Le rang moyen du gagnant varie de 12,28 à 11,61. En donnant le même poids à chacun des 24 rangs, la moyenne totale du gagnant passe de 39,99 à 38,42 ms. Cette normalisation descriptive ne contrôle pas les réveils aléatoires. Le contrôle complémentaire à ordre fixe porte sur 3 072 tentatives perdantes. Avec 32 demandes différées, la différence de médiane SQL entre capture activée et désactivée passe de +0,028 et +0,035 ms à −0,012 et −0,012 ms dans les deux répétitions respectives. La pénalité de collecte des lignes différées chez les perdants disparaît.

### Limites et suivi

Deux séries préalables écartées du tableau. La première s’arrête au bloc 15 sur le contrôle de capture de la version en deux temps. Ses 14 blocs complets donnent une médiane gagnante de 34,21 contre 37,59 ms, en sens inverse. La deuxième s’arrête au bloc 10 avec une observation incomplète sur 32 dans la référence. Le motif détaillé reste inconnu. Le banc consigne désormais les compteurs, le nombre de lignes, la disponibilité et l’âge de la télémétrie en cas d’échec. Aucun seuil assoupli. Le gain total reste à confirmer sur davantage de répétitions avec suivi des captures incomplètes. 105 tests réussis au Studio. Production inchangée.

## CM04 · Stabilité sur 48 blocs

[Résultats agrégés du Studio](cm04-stabilite-48-blocs.json). Trois séries de 16 blocs, 24 paires adjacentes en ordre alterné, 32 tours par bloc, 24 concurrents et 256 demandes dont 32 différées. Les 36 864 tentatives et les 1 536 attributions sont conservées, y compris les pics et la capture rejetée. Fournisseur et télémétrie simulés. Le banc privé utilise deux copies instrumentées avec les mêmes pauses de reprise.

### Diagnostic de la capture manquante

Une seule capture manquante sur 1 536. La lecture unique donne 768 comparaisons, la lecture en deux temps 767. Aucun abandon du consommateur, aucune incohérence. Au bloc 46, tour 28, le contrôle de fraîcheur au moment du bail a rejeté un échantillon âgé de 6,765647 s pour une limite de 5 s. L’échantillon était valide à la publication. Les 256 lignes et 27 intervalles précédents étaient présents. Le bail est attribué, seule la simulation est omise.

Le délai monotone entre la publication et le début du traitement après transaction est de 1,880332 s, dont 1,876427 s en attente du verrou. L’âge civil de la télémétrie dépasse ce délai d’environ 4,89 s, alors même que la lecture de l’heure de la transaction précède la fin de celle-ci. Une veille ou une correction de l’horloge est possible. Le banc ne distingue pas ces causes système. Un autre pic de 1,947 s au bloc 13 n’a entraîné aucun rejet. Les traces anciennes ne permettent pas d’attribuer rétrospectivement les deux interruptions précédentes à la même cause.

Le test de reproduction injecte les deux durées sans modifier l’horloge du Studio. Le bail est conservé et l’observation reprend avec l’échantillon frais suivant. Les tests de limite acceptent 4,999 s et refusent 5 s. Garder la limite de fraîcheur. Pour distinguer veille et correction horaire, mesurer aussi une horloge continue incluant la veille dans une prochaine série.

### Durées et variabilité

Médiane et P95 regroupés en ms. Les latences reflètent le chronomètre monotone du banc.

| Mesure | Lecture unique | Deux temps |
|---|---:|---:|
| SQL des prédécesseurs | 9,660 / 23,169 | 8,279 / 21,127 |
| Attente du verrou | 29,884 / 74,591 | 27,584 / 71,174 |
| SQL du gagnant | 1,373 / 1,762 | 1,546 / 1,957 |
| Gagnant avec attente | 35,174 / 81,236 | 33,475 / 77,753 |
| Toutes tentatives | 33,233 / 72,393 | 32,745 / 71,606 |

Les médianes gagnantes des trois séries passent respectivement de 36,829 à 33,567 ms, de 35,174 à 33,478 ms et de 33,722 à 32,397 ms. Le gain médian regroupé atteint 4,8 %. Le P99 passe de 93,383 à 88,959 ms.

Dans 19 paires sur 24, la médiane du gagnant est plus basse avec la lecture en deux temps. La différence moyenne des médianes par paire vaut −3,272 ms, intervalle descriptif à 95 % de −5,730 à −0,558 ms. Le P95 baisse dans 15 paires sur 24, différence moyenne −1,838 ms, intervalle de −6,235 à +2,361 ms. Le gain au P95 reste incertain. Intervalles par rééchantillonnage de 5 000 groupes de 24 paires avec remise. Ces intervalles décrivent les blocs du banc et ne prédisent pas la latence HTTP réelle.

114 tests réussis dans le laboratoire du Studio. Aucune activation sur la passerelle de production.

## CM04 · Trois horloges et P95 sur 64 blocs

[Résultats agrégés et événements du Studio](cm04-trois-horloges.json). Quatre séries de 16 blocs, 32 paires adjacentes, 49 152 tentatives et 2 048 attributions dans les blocs complets. Charge mixte et temporisations conservées. Données et fournisseur simulés sous confinement réseau. Aucun changement de veille, d’heure ou de service.

### Diagnostic

Le banc encadre l’heure civile et le chronomètre actif par deux lectures de l’horloge continue. Selon la [documentation Mach d’Apple](https://developer.apple.com/documentation/kernel/mach), mach_absolute_time s’arrête en veille et mach_continuous_time continue. La différence entre les deux durées mesure la suspension. La différence entre heure civile et durée continue révèle une correction éventuelle. Le seuil de diagnostic retenu est de 10 ms au-delà de l’incertitude de lecture. La limite de fraîcheur demeure de 5 s.

Six suspensions naturelles détectées pendant les fenêtres mesurées. Cinq entre publication et observation, de 3,971 à 6,274 s, et une de 7,440 s entre deux tours. Pour ces six événements, l’écart entre temps civil et continu reste sous 0,08 ms. Aucune correction horaire détectée au seuil retenu. Pas de mesure entre processus.

Les cinq suspensions pendant une attribution coïncident exactement avec les cinq échantillons périmés. Les 256 lignes sont présentes. Le bloc 6, tour 3, cumule 1,926 s actives et 4,714 s de suspension. L’âge au bail dépasse donc 5 s. La suspension entre tours n’a causé aucune perte. 1 021 comparaisons sur 1 024 en lecture unique, 1 022 sur 1 024 en deux temps. Aucun abandon du consommateur. Les anciens incidents sans horloge continue restent indéterminés.

### Stabilité

| Indicateur en ms | Lecture unique | Deux temps |
|---|---:|---:|
| Médiane du gagnant | 34,827 | 32,715 |
| P95 du gagnant | 81,874 | 80,747 |
| P95 du gagnant sans anomalie d’horloge | 81,207 | 80,494 |
| P99 du gagnant | 94,672 | 93,967 |
| P95 de toutes les tentatives | 72,006 | 71,330 |
| P95 SQL cumulé des prédécesseurs | 23,595 | 21,479 |
| P95 SQL du gagnant | 1,740 | 1,964 |
| P95 continu de la publication au début de l’observation | 81,152 | 79,795 |

Les latences d’attribution utilisent le chronomètre actif habituel. La dernière ligne couvre une fenêtre différente, veille incluse. Le calcul principal conserve les cinq rejets. Le P95 du gagnant baisse dans 16 paires sur 32. Différence des P95 regroupés de −1,127 ms, intervalle descriptif à 95 % de −6,293 à +5,534 ms par 5 000 rééchantillonnages de paires entières. Pas de gain P95 établi. Les résultats par série et les intervalles des moyennes des différences figurent dans le JSON.

**Limite.** La première exécution du bloc 39 en lecture unique a expiré sur le verrou POSIX de 2 s. Les 38 blocs complets ont été conservés, puis la mesure a repris au bloc 39 avec les mêmes seuils. Les durées du bloc interrompu ne sont pas disponibles. Aucun lien démontré avec la veille. Le banc consigne désormais les trois durées en cas d’erreur de capacité pendant les tentatives. Reproduire cet incident avant le pilote. 127 tests Studio et 1 143 tests locaux réussis, 19 ignorés localement.

## CM04 · Verrou et reprise automatique après réveil

[Mesures et horloges du laboratoire Studio](cm04-reprise-verrou.json). La limite de fraîcheur reste strictement inférieure à 5 s. Le verrou POSIX reste configuré à 2 s. Aucun changement de production, de réglage de veille ou de temporisation.

### Qualification des expirations

Six essais de 24 concurrents sur des fichiers de verrou neufs. Deux répétitions par condition. La pause de blocage est indépendante des temporisations de reprise de SQLiteQueue.

| Verrou privé | Expirations | Baux | Résultat |
|---|---:|---:|---|
| Libéré après 250 ms | 0 sur 48 | 2 | Premier candidat à chaque tour |
| Libéré après 1,75 s | 0 sur 48 | 2 | Premier candidat à chaque tour |
| Maintenu jusqu’aux expirations | 48 sur 48 | 0 | Aucune tentative moteur enregistrée |

Le code consulte l’échéance monotone après chaque échec de prise du verrou. Il peut donc constater le dépassement tardivement. Sans veille, les 24 expirations ont pris 2,001 à 2,013 s actives. Une veille naturelle de 4,740 s pendant la seconde répétition a porté la durée du groupe à 8,010 s continues, dont 3,270 s actives. Les deux secondes ne bornent pas le délai civil. Les trois horloges ne permettent pas d’attribuer tout le dépassement actif à la veille.

Après chaque essai, le banc retire explicitement les demandes synthétiques restantes et vérifie une nouvelle demande et l’intégrité SQLite. Un septième essai par la méthode asynchrone run force la contention après l’entrée en file et libère le verrou avant le retrait. En 2,019 s, refus sans appel fournisseur, zéro tentative, aucun bail ou projet résiduel, puis une nouvelle demande servie une seule fois. La cause de l’expiration de l’ancien bloc 39 reste inconnue.

**Retrait bloqué.** Un huitième essai maintient le verrou pendant l’attribution puis le retrait. Deux délais successifs totalisent 4,009 s. La demande reste en SQLite sans jeton moteur, avec zéro tentative et 55,991 s restantes sur son bail d’attente de 60 s. Une telle ligne peut retarder les demandes suivantes. Après expiration naturelle, l’entrée suivante a supprimé la ligne, enregistré queue_expired et exécuté exactement un appel simulé. Aucun effacement manuel. La reprise de l’observateur ne résout pas ce délai de nettoyage.

### Reprise passive

Le banc échantillonne les horloges avant la collecte, à la publication et après attribution. Toute veille détectée invalide les données précédentes, même pour une suspension courte. Une correction horaire, une lecture incertaine ou un échec d’horloge suspend aussi l’observation. Le premier échantillon valide postérieur à l’invalidation, vérifié en temps civil et continu, permet le prochain transfert. Sans échantillon valide, l’observation reste suspendue. La reprise dépend du flux normal de télémétrie. Aucun appel de rafraîchissement au moteur, aucun rejeu, aucune remise à zéro de l’historique.

32 blocs complets, 24 576 tentatives en charge mixte, 1 024 attributions, 1 023 comparaisons. Trois veilles naturelles et trois reprises automatiques. Aux blocs 13 et 29, les suspensions de 4,589 et 5,631 s entre tours n’ont coûté aucune comparaison. Au bloc 21, tour 24, la suspension de 2,739 s a invalidé la télémétrie âgée de 4,697 s au bail. Les 256 lignes et 23 intervalles étaient présents. La demande a conservé son bail et la comparaison suivante a réussi avec un échantillon frais. Aucun abandon du consommateur. Les tests à horloge contrôlée acceptent 4,999 s et refusent 5 s et 5,001 s. 135 tests réussis au Studio dans le laboratoire confiné.

## CM04 · Nettoyage anticipé des demandes abandonnées

[Résultats et ordre témoin](cm04-nettoyage-anticipe.json). Le banc 1.5 utilise explicitement CleanupQueue sur une base privée neuve. La file courante du Studio reste inchangée. Aucun appel au moteur réel, aucune modification du schéma ni des seuils.

### Conditions de suppression

Seul le propriétaire de la demande peut programmer une reprise après confirmation de l’inscription et échec du retrait final avant admission. La preuve reste en mémoire et perd sa validité dès l’obtention d’un jeton. L’âge, la disparition d’une session ou l’absence de trafic ne suffisent jamais à supprimer une ligne.

Sous verrou, le nettoyage compare le groupe, la clé, la ligne, le modèle, la priorité, les horodatages, le bail et le dernier événement d’inscription. Il exige un jeton absent, zéro tentative, aucune relance différée et un bail d’attente encore valide. Le journal et la suppression sont validés dans la même transaction. Une suppression refusée annule aussi l’écriture du journal. La réponse d’erreur initiale est conservée. Le moteur ne reçoit aucun rejeu.

Un seul consommateur par instance. Trois essais au maximum par demande. La file de reprises est limitée à la capacité configurée et à 256 entrées. Une preuve absente ou modifiée, une saturation, un redémarrage ou un verrou durable laissent agir l’expiration normale. Une ligne en attente peut donc encore subsister dans ces cas.

### Mesures du Studio

Trois essais avec échec provoqué de l’attribution et du retrait, puis libération du verrou privé. Le délai mesure la période allant du début de la fermeture du descripteur bloquant à la fin du nettoyage. Ces valeurs individuelles ne constituent pas un P95.

| Libération après échec du retrait | Délai continu de nettoyage | Résultat |
|---|---:|---|
| Immédiate | 3,72 ms | Une suppression |
| Après une pause demandée de 250 ms | 9,69 ms | Une suppression, veille naturelle de 11,22 s pendant le blocage |
| Après une pause demandée de 2,2 s | 3,50 ms | Une reprise supplémentaire puis une suppression |

Dans chaque essai, la seule demande abandonnée a produit un unique événement de retrait. Les 24 demandes légitimes ont conservé l’ordre SQLite de la file témoin. Les décisions CM04 simulées, leur référence équitable et le temps de service simulé par projet sont identiques au témoin sur huit projets, trois modèles et trois niveaux de priorité. La simulation inclut des choix où la préférence pour le modèle chargé modifie la sélection équitable. Le test vérifie l’absence d’écart introduit par le nettoyage sur ce scénario.

152 tests réussis au Studio, dont 17 consacrés au nettoyage. Les protections couvrent notamment les baux actifs, incertains ou renouvelés, les réessais, la réutilisation d’une clé, les preuves manquantes et l’annulation de transaction. Un essai avec 24 abandons simultanés vérifie un retrait par demande. En local, 1 164 tests réussis et 19 ignorés. Étape suivante possible en laboratoire, mesurer la contention induite par un grand nombre de retraits simultanés avec admissions légitimes concurrentes.

## CM04 · Nettoyage sous forte contention

[Mesures agrégées du Studio](cm04-nettoyage-charge.json). La qualification porte sur deux vagues de 36 blocs. Chaque scénario apparaît 12 fois en ordre alterné. Par bloc, 24 demandes légitimes simultanées, huit projets et trois modèles simulés. Le banc provoque les erreurs d’attribution et de retrait de 128 demandes pour constituer la rafale d’abandons. L’inscription, la prise du verrou, le nettoyage et les admissions légitimes utilisent SQLite. Le coût des échecs injectés en préparation est exclu. Les données restent dans des bases temporaires privées, sans moteur réel.

### P95 des admissions

Durées monotones en ms. La colonne attente va jusqu’au début du fournisseur simulé. La colonne attribution mesure uniquement la tentative gagnante, verrou compris. La colonne hors veille exclut les blocs avec anomalie d’horloge et sert d’analyse de sensibilité. Les départs simultanés incluent l’inscription. Les départs préinscrits commencent après la barrière commune.

| Départ et scénario | Demandes | Attente | Attente hors veille | Attribution |
|---|---:|---:|---:|---:|
| Simultané, file saine | 288 | 1 807,6 | 1 562,7 | 26,5 |
| Simultané, expiration naturelle | 288 | 1 574,5 | 1 574,5 | 20,6 |
| Simultané, nettoyage | 288 | 1 553,9 | 1 553,9 | 22,9 |
| Préinscrit, file saine | 264 | 1 567,0 | 1 567,0 | 22,6 |
| Préinscrit, nettoyage | 288 | 2 733,8 | 1 614,3 | 36,0 |
| Préinscrit, nettoyage en tête | 288 | 1 910,0 | 1 910,0 | 20,1 |

Avec des abandons moins prioritaires, le témoin conserve les lignes jusqu’à expiration et laisse les clients avancer. Le P95 d’attente avec nettoyage diffère de −20,6 ms sur les 12 paires, intervalle descriptif de −157,6 à +68,9 ms. Le P95 de l’attribution gagnante augmente de 2,3 ms, intervalle de −2,8 à +8,4 ms. Les intervalles proviennent de 5 000 rééchantillonnages par paire. Aucun gain stable démontré.

Une veille de 9,92 s intervient dans le témoin sain simultané. Pour les préinscrits, une veille de 4,47 s intervient pendant un bloc de nettoyage dont la vidange prend 2,22 s actives. Sur dix paires préinscrites sans anomalie, l’écart d’attente face à une file saine est de +19,9 ms, intervalle de −47,3 à +122,1 ms. Les écarts appariés ne se déduisent pas des colonnes non appariées. Avec les abandons en tête à priorité égale, les 288 services démarrent après la vidange. Le P95 de vidange est alors de 307 ms.

### Intégrité et limites

Les 36 blocs de nettoyage ont retiré exactement 4 608 lignes abandonnées. Les 864 demandes légitimes de ces blocs ont été servies une seule fois dans l’ordre réel d’inscription FIFO, avec trois appels par projet dans chaque bloc. Aucun rejeu, suppression légitime ou chevauchement de service détecté. 42 services simultanés et 40 préinscrits ont débuté avant la fin des retraits moins prioritaires. Un bloc préinscrit sain a rencontré une erreur de capacité. Il n’a pas été rejoué et ses 24 durées sont exclues. 71 blocs complets sur 72, soit 1 704 demandes analysées. Le test vérifie l’ordre et le nombre de demandes servies, sans établir l’équité à long terme.

**La couverture de CM04 reste insuffisante.** Avec nettoyage et arrivées simultanées, 42 comparaisons sont bloquées par les lignes abandonnées sans projet et 246 par les écarts de budget d’attente à l’entrée SQLite dépassant la tolérance de 50 ms. Même en file saine, 248 des 288 demandes simultanées rencontrent cet écart. Le P95 mesure donc les admissions historiques avec l’observateur installé, sans comparaison passive complète à chaque tour. Chez les préinscrits, 248 comparaisons sur 288 avec retraits moins prioritaires et 288 sur 288 avec retraits en tête. Conserver les protections actuelles. Qualifier les échéances individuelles et la représentation des retraits confirmés avant tout pilote. 157 tests réussis au Studio isolé.

## CM04 · Échéances individuelles et abandons confirmés

Le banc privé 1.5 du Mac Studio utilise désormais le délai restant de chaque ligne SQLite à l’instant de la décision. CM04 et C2 reçoivent la même échéance relative. Le seuil commun de 50 ms disparaît. La limite de fraîcheur de cinq secondes reste active.

Après échec du retrait, le propriétaire transmet une preuve liée à l’inscription validée. La lecture gagnante vérifie le dernier événement d’entrée, la ligne, le groupe, le modèle, la priorité et les horaires. Seule la copie détachée peut omettre une demande inchangée sans projet actif, sans tentative ni report. Une preuve incohérente ou un projet inconnu sans preuve bloque la comparaison. L’ordre SQLite et le mécanisme de suppression restent indépendants. La limite de 256 lignes s’applique avant filtrage.

### Mesures du Studio isolé

[Résultats agrégés](cm04-echeances.json) et [référence précédente](cm04-nettoyage-charge.json). Même rotation de 12 cycles, 24 clients, huit projets et trois modèles simulés. Le bac à sable interdit les connexions réseau. P95 en millisecondes actives. L’attente commence à la demande ou à la libération de la barrière pour les préinscrits. L’attribution mesure la tentative gagnante avec capture. Les deux populations ont des points de départ différents.

| Charge | Comparaisons avant | Maintenant | P95 attente | Hors blocs avec veille | P95 attribution |
|---|---:|---:|---:|---:|---:|
| Simultanée saine | 39/288 | 287/288 | 2 485,0 | 1 691,8 | 22,4 |
| Simultanée avec nettoyage | 0/288 | 288/288 | 1 583,8 | 1 583,8 | 30,5 |
| Simultanée avec expiration naturelle | 0/288 | 263/264 | 2 555,0 | 1 564,7 | 22,6 |
| Préinscrite saine | 264/264 | 264/264 | 1 638,7 | 1 638,7 | 24,2 |
| Préinscrite avec nettoyage | 248/288 | 287/288 | 1 739,2 | 1 542,9 | 26,7 |
| Préinscrite avec abandons en tête | 288/288 | 288/288 | 1 768,4 | 1 768,4 | 20,1 |

70 blocs complets sur 72. Le témoin à expiration du cycle 10 n’a pas confirmé les 128 abandons avant mesure. Le décompte exact manque et cet arrêt est enregistré avec une valeur nulle. Le témoin sain préinscrit du cycle 8 a subi deux erreurs de capacité. Aucun rejeu. Les deux blocs restent exclus des durées et de la couverture. Les trois comparaisons manquantes sur 1 680 correspondent chacune à l’attente d’un échantillon frais dans un bloc avec veille.

Les 36 blocs avec nettoyage ont retiré 4 608 abandons. Les 864 admissions légitimes ont respecté l’ordre FIFO, sans perte, doublon ni chevauchement de service. 52 services simultanés et 42 préinscrits ont commencé avant la fin des retraits moins prioritaires. Ces contrôles ne démontrent pas l’équité à long terme.

En arrivée simultanée avec nettoyage, l’écart de P95 entre campagnes est de +29,9 ms pour l’attente (intervalle descriptif de −61,5 à +143,7 ms) et +7,6 ms pour l’attribution (−0,5 à +15,0 ms). Pour les préinscrits avec nettoyage, l’attente varie de −78,9 ms sur dix paires sans anomalie (−159,9 à +47,9 ms). Ces sessions distinctes ne permettent pas d’isoler le coût du code. Dans la nouvelle session, face à l’expiration naturelle, le nettoyage donne +21,7 ms d’attente sur dix paires simultanées sans anomalie (−87,0 à +174,8 ms). Intervalles à 95 % par 5 000 rééchantillonnages de cycles.

163 tests réussis au Studio isolé. Avant pilote, instrumenter les échecs de préparation et de capacité et alterner les deux versions sur la même session pour isoler le coût de l’attribution. Aucune activation en production.

## CM04 · Alternance et diagnostic des témoins

[Mesures et empreintes des sources](cm04-alternance.json). Une session sur le Studio isolé, sans réseau ni moteur réel, a terminé 60 blocs sur 60 et 1 440 demandes légitimes. Aucune erreur naturelle de transaction. Chaque cycle alterne trois configurations sur une file temporaire neuve par bloc avec 128 abandons moins prioritaires et 24 arrivées concurrentes. Les six ordres passent deux fois chacun. Deux témoins supplémentaires par cycle reproduisent les conditions historiques. Les essais forcés sont séparés.

### Origine des échecs

Le témoin à expiration avait échoué avant mesure, lors de la préparation des 128 retraits. Le banc simulait une erreur de capacité lors de la réclamation et du retrait. Une inscription réellement bloquée pouvait ainsi passer le contrôle du type d’exception sans fournir de preuve de retrait. Sur le Studio, maintenir le verrou de fichier pendant une inscription provoque une expiration dans `_enter` à 2 009 ms et seulement 127 retraits programmés. L’effectif historique exact reste inconnu.

Dans le témoin sain, la barrière avait déjà confirmé les 24 inscriptions. Les deux erreurs sont donc survenues après inscription. Bloquer les deux premières tentatives dans `_claim` reproduit les deux erreurs de capacité à 2 002 et 2 005 ms. Aucun dépassement de la capacité de 500 places n’est nécessaire. Les traces historiques ont perdu la phase précise et la cause des exceptions. Ces essais établissent un mécanisme suffisant, sans prouver que les incidents initiaux avaient cette cause. Le nouveau banc distingue les erreurs de transaction des erreurs injectées et conserve phase, type, durée et horloges.

### Surcoût en observation passive

Le témoin désactivé contourne la capture à l’attribution et conserve le suivi de file, le nettoyage et le travailleur inactif. La version précédente applique le budget uniforme et ignore les preuves de retrait. Elle réalise 21 comparaisons sur 288, contre 288 sur 288 actuellement. Les 36 blocs avec nettoyage respectent les contrôles FIFO et retirent 4 608 abandons. Sur les 24 témoins supplémentaires, 575 comparaisons sur 576, dont une suspendue pour attendre une mesure fraîche.

| P95 en ms sur 11 paires sans anomalie par contraste | Référence | Actuelle | Écart et intervalle descriptif à 95 % |
|---|---:|---:|---:|
| Attente face au mode désactivé | 1 459,1 | 1 588,7 | +129,6 [+19,9 à +222,4] |
| Attribution face au mode désactivé | 26,3 | 29,3 | +3,0 [−3,3 à +10,5] |
| Attente face à la version précédente | 1 561,7 | 1 601,1 | +39,4 [−15,8 à +187,0] |
| Attribution face à la version précédente | 26,1 | 29,3 | +3,2 [−7,2 à +8,8] |

Les paires retenues diffèrent car une veille touche chacun des deux modes de référence dans des cycles différents. Sur les 12 paires, l’écart d’attente face au mode désactivé s’inverse à −588,1 ms avec un intervalle de −1 826,2 à +200,4 ms. Hors veille, le P95 d’attente augmente dans 9 paires sur 11 face au mode désactivé (+8,9 % en regroupant les demandes). Les intervalles proviennent de 5 000 rééchantillonnages par cycle. Les reprises aléatoires de 60 à 140 ms et la contention peuvent amplifier un retard. L’attribution seule ne permet pas de lui imputer tout l’écart.

Avant pilote, mesurer les reprises et le temps entre libération du moteur et prochaine attribution. Conserver la limite de fraîcheur et le délai de verrou actuels. 30 tests ciblés réussis au Studio et 1 179 tests locaux réussis, 19 ignorés.

## CM04 · Relances et passage de relais

[Mesures agrégées](cm04-relais.json). Sur le Studio isolé, 48 blocs complets, 1 152 demandes synthétiques et 1 104 passages de relais. Aucune erreur de capacité. Les 24 blocs avec capture donnent 574 comparaisons sur 576. Les deux suspensions pour fraîcheur correspondent à des veilles de 3,41 et 2,72 s dans la série appariée. Les 48 blocs restent dans le rapport. Aucun accès au moteur de production.

Chaque bloc reçoit 24 clients et 128 abandons moins prioritaires avec nettoyage. Une série conserve les tirages de 60 à 140 ms. La seconde impose à chaque client les mêmes tirages successifs dans les deux modes, avec vérification des préfixes communs. L’ordre réel d’inscription, la contention et le nombre de relances peuvent varier. L’attente court de la demande au début du service simulé. Le relais va de la validation SQLite de fin du service précédent à celle de la prochaine admission. Toutes les attentes ont été reconstituées à la nanoseconde sur l’horloge active.

| Série | Paires | P95 sans capture | P95 avec CM04 | Écart en ms et intervalle descriptif à 95 % |
|---|---:|---:|---:|---:|
| Naturelle, aucune veille | 12 | 1 632,3 | 1 697,1 | +64,8 [−34,7 à +249,9] |
| Tirages communs hors veille | 10 | 1 493,3 | 1 543,2 | +49,9 [−80,5 à +254,8] |
| Tirages communs avec veilles | 12 | 1 483,7 | 3 098,3 | +1 614,5 [−1,2 à +2 099,6] |

Les 129,6 ms de la campagne précédente ne se reproduisent pas à l’identique. Ils restent compatibles avec les intervalles obtenus par 5 000 rééchantillonnages de paires. Les anciennes traces ne contenaient pas les instants nécessaires pour décomposer rétrospectivement cet écart.

### Où le temps est passé

En série naturelle, 2 216 relances sans capture et 2 315 avec CM04 durent en moyenne 100,3 et 101,1 ms. Seule leur portion après libération du moteur retarde le prochain service. Elle représente 88,1 % puis 87,5 % du temps de relais. La durée moyenne du relais passe de 56,7 à 59,7 ms, son P95 de 119,6 à 121,8 ms. Les 3,0 ms supplémentaires par relais s’accumulent sur 23 passages, soit 68,7 ms en moyenne à la dernière demande. Les temporisations résiduelles en expliquent 52,3 ms en moyenne, avec un intervalle de −37,1 à +154,2 ms. Le traitement synchrone de la capture après validation prend 0,31 ms en moyenne et 0,46 ms au P95. Il exclut la lecture SQL, la comparaison asynchrone et leurs effets sur les autres tâches.

La décomposition du P95 naturel donne +35,5 ms pour les tentatives gagnantes après libération jusqu’à validation, +13,7 ms entre fin du service et libération, +13,6 ms de temporisation résiduelle, +6,3 ms d’observation synchrone et +6,9 ms de lancement hors observation. Les autres postes compensent environ 11,2 ms. Avec tirages communs hors veille, la composante de temporisation au P95 diminue de 56,4 ms tandis que la libération augmente de 66,6 ms et les tentatives gagnantes de 38,2 ms. Ces valeurs utilisent les mêmes rangs interpolés que le P95 de chaque population. Elles décrivent des demandes différentes et ne démontrent pas de causalité.

Le délai dominant entre services provient des réveils temporisés du prochain client FIFO. La part supplémentaire varie entre relances, libération et admission. Avant pilote, tester en laboratoire un réveil ciblé du prochain client après validation, avec repli temporisé, en mesurant aussi l’attente du verrou et le coût de validation. 12 tests ciblés réussis au Studio et 1 182 tests locaux réussis, 19 ignorés.

## CM04 · Réveil ciblé FIFO

[Résultats détaillés](cm04-reveil-fifo.json). Le banc isolé identifie le prochain candidat local selon la priorité vieillie puis l’ordre d’inscription. Après validation SQLite de la libération, un signal interrompt sa temporisation. SQLite reste seul responsable de l’admission et vérifie à nouveau les conditions. En l’absence de signal, la relance de 60 à 140 ms reste active. Aucun changement dans la passerelle de production.

### Comparaison sur le Studio

48 blocs complets avec CM04 en observation dans les deux modes. Chaque bloc associe 24 demandes concurrentes et 128 abandons moins prioritaires. L’attente va de la demande au début du service simulé. Le relais va de la validation de la libération à celle de l’admission suivante. L’ordre des variantes alterne. Chaque paire utilise une file neuve par variante.

| Série | Paires | P95 attente témoin | P95 réveil | Écart en ms et intervalle descriptif à 95 % |
|---|---:|---:|---:|---:|
| Naturelle | 12 | 1 637,7 | 625,9 | −1 011,8 [−1 085,1 à −881,3] |
| Tirages communs hors veille | 11 | 1 528,9 | 598,8 | −930,2 [−1 088,6 à −809,4] |
| Tirages communs avec veille | 12 | 1 688,8 | 611,4 | −1 077,4 [−2 527,0 à −839,3] |

Le P95 baisse dans les 24 paires. Une veille de 5,80 s dans un témoin à tirages communs explique l’exclusion de sa paire dans la seconde ligne. Couverture de 576/576 avec réveil et 575/576 sans réveil. Intervalles par rééchantillonnage de 5 000 séries de paires.

En série naturelle, le relais moyen passe de 57,8 à 13,6 ms et son P95 de 113,7 à 30,6 ms. Les clients consomment 257 signaux et terminent 702 temporisations de secours contre 2 116 temporisations seules. Plusieurs clients attendent simultanément. Ces compteurs ne correspondent pas à des services distincts.

### Équité et repli

Les 1 152 demandes ont été servies une fois, dans l’ordre réel des inscriptions FIFO, sans chevauchement ni suppression légitime. Les contrôles confirment 6 144 retraits d’abandons. Chaque variante sert 72 demandes par projet et 192 par modèle sur les deux séries. En série naturelle, le P95 des huit projets passe de 1 402–1 702 ms à 551–651 ms. Pour Qwen4, Inkling et Nano, les P95 passent respectivement de 1 629, 1 686 et 1 581 ms à 617, 610 et 640 ms. Tous les groupes progressent également à tirages communs hors veille.

Hors comparaison, un bloc privé sans aucune notification a terminé les 24 services avec 240 relances temporisées, 128 retraits et 24 comparaisons. Les tests couvrent aussi la validation refusée, les signaux coalescés, l’annulation de l’attente et le contrôle du jeton. 16 tests ciblés réussis au Studio et 1 186 tests locaux réussis, 19 ignorés.

Ce prototype concerne une seule boucle dans un seul processus, après fin normale du service. L’équité observée porte sur des charges équilibrées et des services simulés courts. Avant pilote, tester la disparition du prochain client, les files partagées entre processus et les charges asymétriques.

## CM04 · Réveil entre processus et annulations en tête

[Mesures du Studio isolé](cm04-reveil-ipc.json). Deux processus se partagent les places paires et impaires de la même file SQLite temporaire. Après libération, une lecture supplémentaire désigne le prochain candidat selon la priorité vieillie et l’ordre FIFO. Un tube anonyme hérité transporte uniquement son numéro synthétique. Le signal interrompt l’attente et SQLite contrôle à nouveau le droit d’entrer. Les connexions réseau sont bloquées.

Les 46 blocs comptent 1 104 inscriptions, 22 annulations et 1 082 services. Chaque bloc vérifie les événements d’admission, de démarrage et de fin, l’absence de chevauchement, la vidange de la file et l’intégrité SQLite. Aucun doublon, aucune inversion FIFO ni perte de demande légitime dans ces essais.

### Charge déséquilibrée

Chaque paire réutilise le même ordre de projets mélangé et les mêmes suites de délais par client. Les 24 demandes sont préinscrites. Le chronomètre part au lancement du bloc et s’arrête au début de chaque service simulé. Les durées de service diffèrent selon le projet.

| Projet | Demandes par bloc | Service simulé | Services par mode hors veille | P95 relances seules | P95 réveil |
|---|---:|---:|---:|---:|---:|
| P0 | 18 | 6 ms | 144 | 1 554,6 ms | 388,8 ms |
| P1 | 4 | 3 ms | 32 | 1 481,9 ms | 328,1 ms |
| P2 | 2 | 1 ms | 16 | 1 204,5 ms | 347,6 ms |

Hors veille, le P95 global baisse de 1 519,5 à 386,0 ms sur huit paires, soit −74,6 %. Écart de −1 133,5 ms avec intervalle descriptif de −1 391,6 à −1 028,8 ms. Le P95 du délai entre retour de la transaction de fin et début du service suivant baisse de 112,4 à 18,4 ms. Les dix paires progressent, y compris les témoins affectés par deux veilles de 2,33 et 4,95 s. Avec ces deux paires, les P95 globaux sont de 3 027,5 et 375,6 ms.

Les dix blocs avec réveil ont reçu les 229 signaux envoyés entre processus. 215 attentes ont consommé un signal. Une relance peut déjà être en cours à la réception. Dans quatre autres blocs, toutes les notifications distantes ont été supprimées. Les 96 services ont abouti avec 655 temporisations et un réveil local. Le P95 remonte à 1 400,4 ms.

### Annulation du premier client en attente

| Moment de l’annulation | Cas | Services restants | Délai maximal vers le successeur |
|---|---:|---:|---:|
| Pendant le service précédent | 8 | 184 | 19,2 ms |
| Après réception du signal, avant tentative | 8 | 184 | 44,1 ms |
| Après attribution SQLite, avant retour du jeton à la tâche | 6 | 138 | 28,6 ms |

Chaque projet a été visé aux trois étapes. Aucun client annulé n’a démarré. Dans les six courses avec attribution, la tâche récupère le jeton de la tentative protégée pour enregistrer son annulation avant de transmettre le réveil. Les délais du tableau sont mesurés depuis la fin de transaction du prédécesseur.

Le banc exerce directement les primitives SQLite et le réveil. Il ne couvre ni les routes HTTP/SSE ni la comparaison passive CM04/C2. Les files finies vérifient l’ordre et le service des minorités, sans établir l’absence de famine sous arrivées continues ni l’équité en secondes moteur. La disparition brutale d’un processus reste à qualifier avant intégration.

## CM04 · Résilience et passerelle ciblée

[Mesures du Studio isolé](cm04-resilience.json). Banc privé sans accès réseau, bases jetables, moteur simulé et sessions de test. La passerelle de production et ses paramètres restent inchangés.

### Disparition du propriétaire

Le processus enfant s’arrête brutalement sans exécuter le nettoyage Python. Le successeur tente une admission toutes les 100 ms avec un bail expérimental de 1 s. Les durées incluent la fin du service synthétique du successeur.

| Arrêt | Reprises | Résultat |
|---|---:|---|
| En attente | 2/3 | Environ 1,05 s. La ligne expirée cesse de bloquer et disparaît à l’inscription suivante. |
| Moteur réservé, appel commencé | 3/3 | Environ 1,15 s. Attribution bloquée jusqu’à réconciliation. |
| Suppression non validée | 3/3 | Environ 1,15 s. SQLite annule la suppression et la réservation reste protégée. |
| Fin validée avant notification | 3/3 | 106 à 107 ms. La première relance suffit. |

Deux essais préparatoires ont révélé la persistance temporaire de la ligne expirée et une expiration du demandeur survivant. La campagne instrumentée conserve chacun des 12 essais, dont une veille de 4,70 s qui fait expirer le bail du survivant. Aucun rejeu automatique. Les six réconciliations utilisent la preuve de fin du processus qui simulait lui-même le moteur. En présence d’un moteur externe, la mort du client ne suffit jamais à établir son inactivité.

### Charge continue

Le simulateur du planificateur de passerelle maintient 18, 4 et 2 clients actifs avec des services de 6, 3 et 1 ms. Chaque client soumet une nouvelle demande après sa réponse. Douze blocs alternent réveil collectif et ciblé sur six secondes actives chacun, puis vidangent les demandes acceptées. 14 090 services terminés, sans chevauchement. Les parts de temps moteur excluent la vidange. Un bloc collectif a connu une veille de 4,44 s.

| Poids | Part P0 ciblée | Part P1 ciblée | Part P2 ciblée |
|---|---:|---:|---:|
| 1/1/1 | 33,34–33,46 % | 33,28–33,35 % | 33,27–33,30 % |
| 2/1/1 | 50,01–50,06 % | 24,97–25,00 % | 24,97–24,99 % |

Les trois projets sont servis dans chaque bloc. À poids égaux, le P95 ciblé de P0 atteint 755 à 761 ms, celui de P2 environ 21 ms. L’équité porte sur le temps moteur. Ces fenêtres courtes ne démontrent pas l’absence de famine à long terme.

### Raccordement HTTP et SSE

La fabrique privée `create_targeted_gateway` raccorde les deux routes au même propriétaire CM04. Après libération ou retrait, seul le candidat choisi par CM04 reçoit le signal. Une relance à 100 ms réévalue droits et sélection sans prolonger l’échéance. Le test de perte de signal couvre JSON et SSE. Les tests intégrés contrôlent aussi les flux jusqu’à leur terminaison, la révocation, la déconnexion et le nettoyage des attentes. 73 tests ciblés réussis au Studio et 1 211 tests locaux réussis, 19 ignorés.

Le raccordement a été exécuté en mémoire via ASGI avec SQLite et fournisseur simulé. Aucun port ouvert. La sélection ciblée est locale à une instance de passerelle. Les essais de disparition de processus et de charge continue sont distincts des tests de routes. Avant pilote, tester la reprise après veille avec les paramètres de déploiement et mesurer les routes sous charge prolongée.

## CM04 · Reprise et endurance HTTP/SSE

[Mesures Studio](cm04-reprise-routes.json). Lecture seule de la configuration et des valeurs par défaut installées. Le banc privé reproduit la politique d’activité `wait`, l’affinité de modèle, un bail de 60 s renouvelé en service toutes les 20 s, une attente maximale de 300 s, un délai total de 600 s et une capacité de 500 demandes. Serveur limité à 64 requêtes simultanées. La sonde de disponibilité et le fournisseur sont simulés. Aucune connexion au moteur, modification de la production ou mise en veille forcée.

### Reprise

Sur 90 cycles de deux demandes, les deux veilles naturelles détectées ont duré 4,53 et 4,72 s. Le service suivant a démarré respectivement 4,52 et 3,52 ms après le retour de la transaction de libération. Ces durées excluent la veille et le temps de libération. Aucun échec sur les 90 cycles.

En avançant uniquement l’horloge civile de la file, les demandes en attente et les réservations actives reprennent après 4,7, 30 et 59,99 s depuis un bail neuf. À 60, 61 et 301 s, la demande en attente expire et la réservation active bloque la prochaine attribution jusqu’à réconciliation explicite. Le banc confirme l’inactivité uniquement parce qu’il ne possède aucun moteur externe. Une sonde trop ancienne est écartée. La durée disponible avant expiration dépend du temps écoulé depuis le dernier renouvellement. Ces essais de frontière ne reproduisent pas une veille matérielle longue.

### Endurance de la passerelle 1.5 ciblée

Huit clients sur deux projets alternent JSON et SSE sur la route de conversation authentifiée en mémoire via ASGI. Le fournisseur simulé attend 20 ms par appel et 3 ms supplémentaires par fragment de flux. Le test mesure la réponse de bout en bout dans la passerelle, sans réseau ni calcul MLX. Le contrôle initial de deux secondes est exclu.

| Mesure en temps actif | Effectif | Médiane | P95 | P95 sans anomalie pendant la requête | Maximum |
|---|---:|---:|---:|---:|---:|
| HTTP JSON complet | 1 267 | 359 ms | 448 ms | 445 ms | 4 801 ms |
| SSE premier événement | 1 268 | 330 ms | 400 ms | 396 ms | 4 797 ms |
| SSE complet | 1 268 | 343 ms | 414 ms | 411 ms | 4 811 ms |

2 535 réponses HTTP 200 pour 2 535 appels simulés. Tous les flux contiennent le marqueur final une seule fois. File vide, aucun signal en attente et contrôle d’intégrité SQLite réussi. Le chronomètre mesure 120,32 s actives avec vidange, 139,24 s continues et 18,93 s de veille cumulée. Débit de 21,1 requêtes par seconde active et 18,2 par seconde continue. Le planificateur a envoyé 2 534 signaux et enregistré 6 542 fins de temporisation de secours, plusieurs clients attendant simultanément.

Sur les quatre tranches de 30 s, le P95 JSON varie de 432 à 453 ms et le P95 SSE complet de 403 à 418 ms. 32 requêtes traversent une anomalie d’horloge. Une réponse SSE atteint néanmoins 2,96 s sans anomalie détectée sur son propre intervalle. Les mesures agrégées ne permettent pas d’attribuer tous les pics à la veille. Décomposer les valeurs extrêmes entre présélection, SQLite et émission SSE avant pilote. 102 tests ciblés et deux essais de charge réussis au Studio. 1 225 tests locaux réussis, 19 ignorés.

## 29 décembre 2026 · Pics et pilote authentifié

[Mesures par phase](cm04-pics-studio.json) sur le Studio, huit clients, deux projets, fournisseur simulé. En 120,33 s sans veille détectée, 2 754 réponses valides et file vide. La première mesure va de l’entrée ASGI à la sélection et inclut le contrôle d’accès. La deuxième inclut l’admission SQLite et la préparation du transport.

| Route | P95 total | Maximum | Avant sélection au maximum | Jusqu’au fournisseur | Fournisseur à fin JSON ou premier SSE | Reste SSE |
|---|---:|---:|---:|---:|---:|---:|
| JSON | 444,86 ms | 475,21 ms | 430,07 ms | 18,15 ms | 27 ms | — |
| SSE | 407,03 ms | 471,40 ms | 415,17 ms | 13,96 ms | 26,16 ms | 16,12 ms |

La file avant sélection domine les deux extrêmes de cet essai. La phase entre sélection et transport plafonne à 23 ms. Le pic antérieur de 2,96 s sans anomalie détectée reste inexpliqué. Conserver les mesures par requête lors du prochain passage en veille naturelle. Le Monitor 1.5 local présente séparément les maxima CM04 et SQLite. Ils peuvent concerner deux demandes différentes.

### Pilote réel isolé

Instance oMLX 0.8.7 sur 127.0.0.1, port temporaire 19876, copie privée de Qwen3-0.6B-4bit, état et file dédiés. Passerelle ASGI intégrée, CortexIdentity et CortexPolicy, deux identités synthétiques pour deux projets d’une même application. Le premier lancement a rejeté un identifiant trop court (400). Le second a utilisé des références conformes.

Catalogue sans clé refusé (401), application sans session refusée (403). Premier JSON à froid en 1 470,6 ms. Doublon refusé (409). Même référence dans la deuxième session en SSE avec fin unique en 33,6 ms. Après révocation de la première session (403), deuxième session toujours active en JSON en 28,6 ms. Trois générations confirmées par le moteur, six tokens chacune, arrêt normal. Trois sélections CM04, maximum de 0,20 ms. File vide, contrôle SQLite réussi.

Instance arrêtée, port fermé, copies des poids et jetons applicatifs temporaires supprimés. Mêmes PID sur 8081, 18787, 18788 et 18789 avant et après. Aucun déploiement. CPU, GPU et mémoire physiques partagés. Ces trois appels séquentiels sur une même question courte ne qualifient ni les grands modèles, ni les clients réseau, ni la charge réelle.
