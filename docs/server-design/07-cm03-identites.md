# CM03 · Identités et autorisations de la plateforme 1.5

[Accueil](README.md) · [Feuille de route](05-roadmap.md) · Réexamen du 24 décembre 2026

**Orientation retenue.** Réutiliser CortexIdentity pour les sessions humaines et les appareils compatibles, et CortexPolicy pour les décisions qu’il sait déjà rendre. CortexMux garde la responsabilité des permissions d’inférence et du cloisonnement des projets. CortexMemory reste facultatif. Les 26 décisions D13 à D38 conservent leur portée. Ce document précise leur mise en œuvre envisagée. Le [bilan local CM03](bilan-1.5.md) présente le premier adaptateur testé depuis ce réexamen.

## Frontières de confiance

| Composant observé | Capacité actuelle | Limite pour CM03 |
|---|---|---|
| CortexIdentity 0.16.0 | `Authority.resolve(device, token)` résout la session. `SessionGuard.check()` vérifie la liaison et les droits. `SessionGuard.stream()` encadre une restitution synchrone. | `Principal` contient un appareil, un site et une personne facultative. Une session anonyme est possible. Il manque la représentation des organisations, comptes de service, projets et identités d’exécution. |
| CortexPolicy 0.1.0.dev0 | `Policy.decide()` fournit un verdict motivé. `allows()` contrôle les actions sur une portée domestique. | Le chat public peut être anonyme. Cette autorisation seule ne donne aucun droit d’inférence. Les règles actuelles ne couvrent ni les clés de modèles ni la délégation multi-projets. |
| CortexMux 1.5.0.dev0 | La passerelle vérifie un jeton client, remplace l’identité client fournie et sépare les reçus par client. Le serveur traite le chat JSON et SSE. | Un nom d’agent déclaré reste une indication. Deux personnes derrière le même jeton ne sont pas isolées par session. Le flux ne revérifie pas encore leurs droits à chaque fragment. |
| CortexMemory 0.1.0.dev0 | Le service métier recherche et relit les notes autorisées. L’hôte contrôle portée, provenance et version. | Ni source d’identité ni base de reçus. La mémoire personnelle est indépendante de la télémétrie de mémoire matérielle CM02. |

L’intégration existante vit dans l’hôte CortexIdentity, dans `integration/household.py`. Elle appelle la bibliothèque CortexMux avec Ollama local et une réponse complète. Le passage par le Studio, la file partagée et le SSE ne sont pas acquis pour cet hôte. Un droit de lecture locale ne permet jamais à lui seul d’envoyer des données au Studio.

Le noyau CortexMux prend en charge Python 3.11. Les bibliothèques Identity et Policy déclarent Python 3.12 au minimum et Policy dépend d’Identity. Prévoir des adaptateurs côté hôte, injectés par instance. Ne pas importer ces bibliothèques au chargement du noyau. Maintenir les clients techniques sans session humaine et sans dépendance à CortexMemory.

## Parcours proposé

1. **Authentifier.** Résoudre le jeton applicatif côté passerelle. Pour une opération déléguée, le serveur de confiance vérifie aussi la session d’origine avec CortexIdentity. Lier cette session au client autorisé. Ignorer toute prétention de rôle, d’identité ou de priorité dans les en-têtes libres ou le texte.
2. **Autoriser.** Résoudre l’organisation, le projet, l’environnement et l’identité d’exécution à partir de références vérifiées. Vérifier l’action, l’API, le modèle, la destination, le budget et la chaîne de délégation. Exiger tous les accords applicables, y compris le verdict de CortexPolicy sur les ressources qu’il protège. Un refus, une portée inconnue ou une vérification obligatoire indisponible bloque l’action. Aucun droit implicite par correspondance entre site et organisation.
3. **Préparer le contexte.** Sans demande de mémoire, ne pas interroger CortexMemory. Si une contribution est demandée, filtrer avant recherche et avant transmission. Revérifier les versions et les droits sur les éléments retenus. En cas d’indisponibilité, bloquer la contribution obligatoire. Une contribution explicitement facultative peut être omise avec indication de l’absence, sans révéler l’existence d’une donnée interdite.
4. **Admettre.** CM04 reçoit une priorité bornée et une référence opaque à l’autorisation. Revérifier l’état de la session, des droits et du budget après attente et avant chaque transmission autorisée. Un changement de session exige une nouvelle résolution. Interdire toute substitution automatique par le dernier utilisateur connecté.
5. **Restituer.** Contrôler à nouveau avant le résultat JSON et avant chaque fragment SSE visible, y compris après une attente réseau. En cas de révocation, bloquer les fragments suivants et arrêter le flux sans signal de réussite. Les fragments livrés ne peuvent être rappelés. Ne libérer le moteur que sur preuve de fin ou d’arrêt. Sinon, conserver l’incertitude sans rejeu. Appliquer le même contrôle aux reçus et à toute récupération.
6. **Auditer.** CM05 et CM09 conservent des références pseudonymes limitées au périmètre, la version de politique, le motif normalisé, l’opération et les compteurs. Exclure les jetons, données personnelles brutes, souvenirs, prompts et sorties. Limiter les consultations par organisation, projet, environnement et session selon le droit d’audit.

## Relecture des 26 décisions

Chaque ligne renvoie au choix initial. Les responsabilités indiquées sont des cibles pour la plateforme.

| Décision | Réutilisation et travail restant |
|---|---|
| [D13](01-decisions.md#d13) | Réutiliser les sessions, l’association d’appareils et les passkeys compatibles. Prévoir séparément les méthodes manquantes, la fédération et les jetons de service. |
| [D14](01-decisions.md#d14) | Lier le compte vérifié aux invitations et approbations gérées par la plateforme. Une inscription ne donne aucun accès automatique aux modèles. |
| [D15](01-decisions.md#d15) | Cumuler les contrôles métier de Policy et les permissions de plateforme. Un refus explicite prime, y compris pour un administrateur. |
| [D16](01-decisions.md#d16) | Distinguer application authentifiée, identité d’exécution, agent déclaré et initiateur humain vérifié. Accepter un service autonome dans son seul périmètre. |
| [D17](01-decisions.md#d17) | CM03 borne les droits de priorité. CM04 compare les poids entre pairs et sépare quotas, garanties et échéances. |
| [D18](01-decisions.md#d18) | Vérifier le mandat du coordinateur et tracer bénéficiaire, justification et expiration. Révoquer la dérogation sans modifier les poids permanents. |
| [D19](01-decisions.md#d19) | Modéliser les appartenances temporaires aux équipes sans substituer une équipe au principal authentifié. |
| [D20](01-decisions.md#d20) | Autoriser l’imputation au centre de coûts choisi. CM05 compte une seule dépense et distingue exécutant et bénéficiaire. |
| [D21](01-decisions.md#d21) | Lier mission, parents et tentatives. Refuser les cycles et borner profondeur, nombre d’appels et coût. Le client orchestre le métier. |
| [D22](01-decisions.md#d22) | Créer les périmètres organisation, espace et projet. Appliquer héritage, personnalisation ou isolation sans dépasser le parent. |
| [D23](01-decisions.md#d23) | Isoler les environnements, même avec un agent commun. Les modèles de configuration ne copient ni secrets ni droits d’usage. |
| [D24](01-decisions.md#d24) | Séparer l’agent logique et ses identités d’exécution versionnées par environnement. Contrôler les promotions indépendamment. |
| [D25](01-decisions.md#d25) | En pause, geler la file et laisser finir une opération encore autorisée. En urgence, annuler l’attente, interrompre la restitution et exiger une réactivation explicite. |
| [D26](01-decisions.md#d26) | Propager la perte d’autorisation aux délégations dépendantes. Une tâche encore autorisée peut attendre un résultat bloqué. |
| [D27](01-decisions.md#d27) | Laisser au projet la définition des dépendances et signaler les contributions manquantes dans un résultat partiel permis. |
| [D28](01-decisions.md#d28) | Toute contribution demandée est obligatoire par défaut, même si le connecteur mémoire est facultatif à l’installation. |
| [D29](01-decisions.md#d29) | Au départ du créateur, retirer ses accès et délégations personnelles. Préserver les droits propres à l’agent du projet et l’historique. |
| [D30](01-decisions.md#d30) | Autoriser les réglages locaux dans l’enveloppe du projet. Les mises à jour du catalogue ne transfèrent aucun droit. |
| [D31](01-decisions.md#d31) | Contrôler la gestion par groupe de paramètres et environnement. Séparer utilisation, administration et délégation. |
| [D32](01-decisions.md#d32) | Conserver une clé principale et des clés secondaires révocables individuellement. Créer une clé exige un droit spécifique. |
| [D33](01-decisions.md#d33) | Lors d’une rotation normale, préserver les clés secondaires. En cas de compromission, les suspendre jusqu’à examen individuel. |
| [D34](01-decisions.md#d34) | Réactiver par une authentification indépendante avec mandat explicite de récupération. Ne jamais utiliser la clé compromise. |
| [D35](01-decisions.md#d35) | Limiter le profil initial aux appels autorisés. Les profils personnalisés restent bornés par les droits délégables. |
| [D36](01-decisions.md#d36) | Appliquer les restrictions immédiatement. Les extensions nécessitent confirmation pour les bénéficiaires concernés. |
| [D37](01-decisions.md#d37) | Conserver les sources de chaque permission. Invalider les délégations dépendantes et préserver les autres autorisations valides. |
| [D38](01-decisions.md#d38) | Borner la profondeur par le serveur puis le projet. Par défaut, seule la clé principale peut déléguer sur autorisation explicite. |

## Qualification et limites

Les 55 contrôles hors ligne de l’intégration domestique ont réussi avec CortexMux 1.4.1, 1.4.2rc1 et 1.5.0.dev0 dans des environnements distincts. Les 134 tests de la distribution CortexMemory reconstruite ont réussi. Ces essais utilisent des données fictives et un fournisseur simulé.

La livraison Identity 0.16.0 référence CortexMux 1.4.1. Le contrôle de ses modules installés passe. La vérification incluant les sources détecte des écarts dans CortexMux et CortexMemory. La recette de l’hôte compte 77 réussites sur 78, avec échec de `test_release_drift`. Avant une migration, rapprocher les sources, les ressources non Python et les distributions, puis qualifier un nouveau manifeste sans contourner la vérification existante.

## Critères de sortie CM03

Ces scénarios complémentaires restent à exécuter. Ils s’ajoutent aux [critères E13 à E38](03-requirements.md#e13).

| Test | Résultat requis |
|---|---|
| A · Installation minimale | Sans les trois bibliothèques facultatives, un client technique autorisé fonctionne. Une route exigeant une session vérifiée reste fermée. |
| B · Isolation | Deux sessions sous un même jeton et deux projets réutilisent le même identifiant de corrélation. Aucun accès croisé aux résultats, aux reçus ou aux statistiques. |
| C · Usurpation | Un agent déclaré, une session anonyme ou un droit de chat public ne permettent ni élévation de priorité ni accès à un modèle restreint. |
| D · Révocation | Révoquer pendant l’attente puis entre deux fragments SSE. Dans le premier cas, zéro transmission. Dans le second, aucun fragment suivant ni rejeu. Les autres sessions continuent. |
| E · Mémoire | Simuler une panne, une note modifiée et un refus d’export. Vérifier le blocage des contributions obligatoires, l’omission explicite des facultatives et l’absence de contenu interdit dans le transport et les journaux. |
| F · Délégation | Retirer un droit parent et distinguer usage indépendant, sous-délégation, tâche en attente et opération facturée. Aucun double débit. |
| G · Livraison | Vérifier les dépendances depuis les distributions en environnement isolé. Montrer le refus d’un manifeste altéré puis la conformité du candidat approuvé. |

[D94](01-decisions.md#d94) conserve le contrôle des droits à chaque admission. [D96](01-decisions.md#d96) utilise le profil vérifié pour convertir les anciennes priorités. Voir le [bilan du développement local](bilan-1.5.md).
