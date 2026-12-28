# Registre des décisions

[Accueil](README.md) · 124 décisions validées · Mise à jour du 25 décembre 2026

Les questions et les options sont synthétisées. Les citations reproduisent les réponses originales. D01 à D21 ont été reprises de l’entretien précédent sans horodatage individuel fiable. D22 est validée le 14 décembre 2026.

## D01

**Quelle vocation donner au serveur ?** — Option **D** validée

- A · Serveur personnel
- B · Serveur privé multi-utilisateur
- C · Plateforme multi-organisation
- D · Évolution de B vers C

> D, je valide cette approche évolutive

Démarrer sur le Mac Studio en mode privé multi-utilisateur. Prévoir dès la conception plusieurs organisations indépendantes et une distribution future des charges.

**Conséquences** — Les identifiants et autorisations doivent porter un périmètre dès le départ. La commercialisation reste une possibilité.

**Décisions liées** — Orientation initiale · [Critère E01](03-requirements.md#e01)

## D02

**Comment organiser les utilisateurs et les organisations ?** — Option **C** validée

- A · Une organisation par personne
- B · Identité commune à plusieurs organisations
- C · Identité unique, espace personnel et organisations

> oui C

Créer automatiquement un espace personnel avec projets, clés, préférences et consommations. Permettre plusieurs adhésions avec des rôles différents.

**Conséquences** — L’identité est stable dans un serveur. Chaque changement de contexte exige une nouvelle résolution des droits. L’utilisation d’une clé personnelle dans une organisation exige une autorisation explicite.

**Décisions liées** — [D01](#d01) · [Critère E02](03-requirements.md#e02)

## D03

**Qui peut créer une organisation ?** — Option **D** validée

- A · Administrateur serveur
- B · Tous les utilisateurs
- C · Demande soumise à approbation
- D · Politique configurable

> oui D

Désactiver la création libre par défaut. Autoriser les demandes avec validation administrative et la création directe par l’administrateur. Permettre exceptions nominatives et plafonds.

**Conséquences** — Distinguer le droit de demander du droit de créer et tracer les exceptions.

**Décisions liées** — [D01](#d01), [D02](#d02) · [Critère E03](03-requirements.md#e03)

## D04

**Qui peut accéder aux ressources matérielles ?** — Option **D** validée

- A · Accès libre
- B · Allocation par organisation
- C · Droits individuels
- D · Gestion hiérarchique

> oui D

Le serveur accorde des ressources aux organisations et espaces personnels. Les projets, utilisateurs, services, agents et tâches peuvent restreindre ce périmètre.

**Conséquences** — Contrôler modèles, requêtes, tokens, priorité, durée, nombre et résolution des images et plages horaires. Administrer le cloud séparément.

**Décisions liées** — [D01](#d01), [D02](#d02) · [Critère E04](03-requirements.md#e04)

## D05

**Comment arbitrer les demandes en attente ?** — Option **D** validée

- A · Ordre d’arrivée
- B · Priorités fixes
- C · Équité par organisation
- D · Ordonnancement intelligent configurable

> ok pour D

Combiner équité, urgence, ancienneté, mémoire, affinité de modèle, limites des lots et créneaux réservés. Restreindre les urgences exceptionnelles.

**Conséquences** — Laisser par défaut finir l’inférence active. Appliquer la priorité à l’admission suivante. Prévenir les attentes indéfinies.

**Décisions liées** — [D04](#d04), [D17](#d17), [D18](#d18) · [Critère E05](03-requirements.md#e05)

## D06

**Comment gérer plusieurs serveurs d’inférence ?** — Option **D** validée

- A · Une machine
- B · Affectation manuelle
- C · Répartition automatique
- D · Coordination centrale et nœuds distribués

> oui D il manque aussi le type de network (tailscale, thunderbolt)

Commencer par un Studio coordinateur et exécutant. Prévoir des nœuds déclarant matériel, modèles chargés et installés, mémoire, charge, santé, réseaux, appartenance et confidentialité.

**Conséquences** — Le routage manuel ou automatique doit être autorisé. La remarque sur les réseaux est développée en D07. Aucun transfert implicite.

**Décisions liées** — [D04](#d04), [D07](#d07), [D08](#d08) · [Critère E06](03-requirements.md#e06)

## D07

**Comment choisir les connexions réseau ?** — Option **D** validée

- A · Connexion unique
- B · Ordre de priorité fixe
- C · Meilleure connexion mesurée
- D · Sélection par politiques et mesures

> oui D

Distinguer interface physique, réseau virtuel et transport sécurisé. Prévoir loopback, sockets Unix, Thunderbolt Bridge, Ethernet, Wi-Fi, Tailscale, WireGuard, SSH et TLS.

**Conséquences** — Tenir compte des débits, latences, stabilité, volumes, incidents, taille et sensibilité. Un basculement autorisé ne dégrade pas la sécurité et ne rejoue pas un appel incertain.

**Décisions liées** — [D04](#d04), [D06](#d06) · [Critère E07](03-requirements.md#e07)

## D08

**Comment découvrir et ajouter les nœuds ?** — Option **D** validée

- A · Saisie manuelle
- B · Découverte automatique
- C · Agent installé sur chaque machine
- D · Agent dédié, découverte limitée et enrôlement sécurisé

> oui D sachat qu'on peut aussi avoir cortexmux en juste client pour un projet sans "cortexmux server" qui permet aux projet de se connecter à OpenAI juste sans autre ressources.

Identité machine unique, code temporaire à usage unique, approbation administrative et attribution des droits. Prévoir maintenance, suspension, révocation, retrait et remontées de capacités, disque, versions et santé.

**Conséquences** — Limiter la découverte aux réseaux autorisés. Un projet peut utiliser directement OpenAI via le SDK sans serveur, base ou moteur local. D09 précise ce point.

**Décisions liées** — [D06](#d06), [D07](#d07), [D09](#d09) · [Critère E08](03-requirements.md#e08)

## D09

**Comment combiner plusieurs modes d’accès ?** — Option **D** validée

- A · Modes exclusifs
- B · Choix par fournisseur
- C · Choix par tâche
- D · Mode hybride configurable

> ok pour D

Combiner fournisseurs directs, moteurs locaux et plusieurs serveurs par agent, tâche ou modèle. Préserver les modes autonome, client, hybride, nœud, serveur et serveur avec nœud.

**Conséquences** — Les clés directes restent au projet. Les clés centrales restent au coffre. Le suivi central des appels directs dépend de remontées volontaires identifiées comme telles.

**Décisions liées** — [D08](#d08), [D11](#d11), [D12](#d12) · [Critère E09](03-requirements.md#e09)

## D10

**Comment distribuer CortexMux ?** — Option **D** validée

- A · Paquet complet
- B · Paquets indépendants
- C · Cœur avec extensions
- D · Extensions optionnelles et outils indépendants

> oui D

Conserver un SDK, un CLI et un client distant légers. Prévoir des extensions par fournisseur et fonction, notamment serveur, nœud et coffre. Versionner les outils graphiques séparément.

**Conséquences** — Le mode autonome ne doit imposer ni serveur, ni coffre, ni base. Les noms définitifs des extensions futures restent à préciser.

**Décisions liées** — [D08](#d08), [D09](#d09) · [Critère E10](03-requirements.md#e10)

## D11

**Comment configurer les projets ?** — Option **D** validée

- A · Code Python
- B · Fichier TOML
- C · Administration centrale
- D · Configuration hiérarchique combinée

> oui D

Combiner valeurs intégrées, préférences utilisateur, projet, environnement, variables de déploiement, code et politiques centrales.

**Conséquences** — Prévoir cortexmux config inspect pour expliquer origine, conflits, routes, connexions et contraintes en masquant les secrets. Les restrictions centrales restent obligatoires pour les appels centralisés.

**Décisions liées** — [D04](#d04), [D09](#d09), [D10](#d10) · [Critère E11](03-requirements.md#e11)

## D12

**Comment utiliser plusieurs serveurs depuis un projet ?** — Option **D** validée

- A · Un serveur actif
- B · Profils nommés
- C · Serveur associé à une tâche
- D · Registre de serveurs configurable

> oui D

Profils avec identifiant, description, connexions, authentification, organisations, projets, catalogue, version API, confiance, disponibilité et latence. Sélection manuelle ou automatique autorisée.

**Conséquences** — Chaque serveur conserve ses propres identités, clés, budgets et audits. Distinguer une connexion à un serveur indépendant d’un nœud administré par un serveur.

**Décisions liées** — [D06](#d06), [D07](#d07), [D09](#d09), [D11](#d11) · [Critère E12](03-requirements.md#e12)

## Réexamen D13 à D38 du 24 décembre 2026

Le [dossier CM03](07-cm03-identites.md) conserve les 26 choix et précise leur mise en œuvre. Réutiliser les contrôles compatibles de CortexIdentity et CortexPolicy, avec CortexMemory facultatif. Cette orientation ne modifie ni les droits initialement validés ni le décompte des décisions.

## D13

**Comment authentifier les personnes et applications ?** — Option **D** validée

- A · Jetons seuls
- B · Mot de passe et jetons
- C · Fédération
- D · Authentification multiméthode configurable

> oui D

Prévoir mots de passe, passkeys, TOTP, jetons personnels et de service, OpenID Connect, certificats machine et codes d’association à usage unique.

**Conséquences** — Déploiement progressif. Prévoir exigences par rôle, organisation et sensibilité, suivi des appareils et connexions, révocation des sessions, expiration et protection contre les tentatives répétées.

**Décisions liées** — [D02](#d02), [D08](#d08), [D12](#d12) · [Critère E13](03-requirements.md#e13)

## D14

**Comment créer les comptes ?** — Option **D** validée

- A · Administration seule
- B · Inscription libre
- C · Invitation seule
- D · Politique d’inscription configurable

> oui D

Création et invitation par l’administrateur serveur. Invitation par organisation sur autorisation. Inscription libre désactivée, demandes avec approbation manuelle par défaut. Prévoir codes sans courriel, vérification facultative, fédération et profils types.

**Conséquences** — L’espace personnel ne donne aucun droit implicite sur les ressources locales ou cloud. La durée de 48 heures proposée pour les invitations est un réglage initial à confirmer.

**Décisions liées** — [D02](#d02), [D03](#d03), [D13](#d13) · [Critère E14](03-requirements.md#e14)

## D15

**Comment attribuer les permissions ?** — Option **D** validée

- A · Rôles fixes
- B · Rôles personnalisés
- C · Droits individuels
- D · Rôles hiérarchiques, personnalisables et conditionnels

> oui D

Combiner rôles standards et personnalisés, exceptions individuelles et conditions de périmètre, modèle, clé, réseau, horaire, budget, durée, classification et authentification.

**Conséquences** — Refus par défaut. Les interdictions explicites priment. Un administrateur ne délègue que ses droits délégables. Aucun rôle ne donne lecture des clés en clair.

**Décisions liées** — [D02](#d02), [D04](#d04), [D13](#d13), [D14](#d14) · [Critère E15](03-requirements.md#e15)

## D16

**Comment identifier les applications et agents autonomes ?** — Option **D** validée

- A · Compte par projet
- B · Compte par agent
- C · Compte par tâche
- D · Comptes hiérarchiques et identités déléguées

> j'aime bien le D car ça permettrait aussi de dire qu'un projet à moins de poids dans les prioriétés ou qu'un agent est moins important

Identité applicative principale et identités secondaires permanentes ou temporaires par environnement, agent, tâche ou mission. Permettre permissions, budgets, clés déléguées, suspension et audit individuels.

**Conséquences** — Séparer le principal authentifié, l’agent déclaré et l’initiateur humain vérifié. La remarque sur le poids des projets et agents mène à D17.

**Décisions liées** — [D13](#d13), [D15](#d15), [D17](#d17) · [Critère E16](03-requirements.md#e16)

## D17

**Comment définir le poids des projets et agents ?** — Option **D** validée

- A · Niveaux prédéfinis
- B · Poids numérique
- C · Pourcentages réservés
- D · Pondération hiérarchique dynamique

> oui D

Distinguer poids relatif, priorité, quota et garantie minimale. Redistribuer les ressources inutilisées. Mesurer la consommation récente, l’attente, les échéances, le coût estimé et les modèles chargés.

**Conséquences** — Les poids se comparent entre pairs. L’importance interne d’un agent n’augmente pas la part globale du projet. Auditer la justification de chaque admission.

**Décisions liées** — [D04](#d04), [D05](#d05), [D16](#d16) · [Critère E17](03-requirements.md#e17)

## D18

**Qui peut modifier les priorités ?** — Option **D** validée

- A · Administrateur serveur
- B · Délégation par niveau
- C · Applications autonomes
- D · Dérogations temporaires contrôlées

> j'adore le D

Permettre à un coordinateur autorisé de demander une hausse ou une baisse temporaire pour un autre agent. Contrôler bornes, périmètre, justification, durée et approbation éventuelle.

**Conséquences** — Tracer demandeur et décision. Permettre révocation immédiate et expiration automatique avec retour à la politique ordinaire en vigueur.

**Décisions liées** — [D15](#d15), [D16](#d16), [D17](#d17) · [Critère E18](03-requirements.md#e18)

## D19

**Comment organiser les équipes ?** — Option **D** validée

- A · Utilisateurs individuels
- B · Groupes simples
- C · Équipes hiérarchiques
- D · Groupes hiérarchiques et équipes mixtes

> oui D

Réunir humains, services et agents IA avec appartenances multiples et temporaires. Prévoir responsables, projets, permissions, modèles, délégations de clés, budgets, quotas, poids et statistiques.

**Conséquences** — L’équipe ne remplace jamais l’identité authentifiée. Préserver les distinctions de responsabilité humaine et automatisée pour les opérations sensibles.

**Décisions liées** — [D15](#d15), [D16](#d16), [D17](#d17) · [Critère E19](03-requirements.md#e19)

## D20

**Comment imputer la consommation entre équipes ?** — Option **D** validée

- A · Équipe principale
- B · Équipe demandeuse
- C · Répartition en pourcentages
- D · Imputation contextuelle par centre de coûts

> oui D

Identifier initiateur, coordinateur, demandeur, exécutant, équipes exécutante et bénéficiaire, projet, mission ou campagne et centre responsable.

**Conséquences** — Contrôler le droit d’imputation. Ventiler statistiquement les contributions directes et indirectes en comptabilisant chaque dépense une seule fois.

**Décisions liées** — [D16](#d16), [D19](#d19), [D21](#d21) · [Critère E20](03-requirements.md#e20)

## D21

**Jusqu’où suivre les missions multi-agents ?** — Option **D** validée

- A · Reçus indépendants
- B · Identifiant de mission
- C · Arbre parent-enfant
- D · Traçabilité complète, budgets et dépendances

> oui D

Suivre missions, sous-missions, délégations, appels parallèles, dépendances, modèles, délais, erreurs et tentatives. Prévoir budgets, échéances, priorités et limites de profondeur et de nombre d’inférences.

**Conséquences** — Détecter boucles et dépassements et suspendre les nouvelles admissions concernées. L’orchestration métier reste dans le projet appelant.

**Décisions liées** — [D16](#d16), [D17](#d17), [D18](#d18), [D20](#d20) · [Critère E21](03-requirements.md#e21)

## D22

**Comment structurer les projets dans les organisations ?** — Option **D** validée

- A · Projets indépendants
- B · Projets et sous-projets
- C · Espaces de travail
- D · Hiérarchie flexible et héritage configurable

> oui crée les fichiers et enregistre toutes les décisions précédentes puis mets les à jour après chaque réponse. Pour la question 22 je valide D

Espaces de travail et sous-projets facultatifs. Un projet simple reste possible dans un espace personnel. Prévoir les modes hérité, personnalisé et isolé.

**Conséquences** — Membres, équipes, accès, budgets, centres de coûts, modèles, routes, priorités, quotas, confidentialité, conservation et environnements sont configurables dans les limites du parent. Les clés exigent une autorisation explicite. Trois niveaux de sous-projets restent une recommandation à confirmer.

**Décisions liées** — [D02](#d02), [D04](#d04), [D11](#d11), [D15](#d15), [D19](#d19), [D20](#d20) · [Critère E22](03-requirements.md#e22)

## D23

**Comment séparer les environnements d’un projet ?** — Option **D** validée le 14 décembre 2026

- A · Un seul environnement par projet.
- B · Une liste fixe, développement, test et production.
- C · Des environnements librement nommés, configurés séparément.
- D · Des environnements facultatifs et nommés, créés à partir de modèles de politiques. Un projet simple peut commencer avec un seul environnement. Les droits, routes, clés, budgets et audits sont délimités par environnement. La production peut imposer des règles renforcées.

> oui D

Chaque projet peut garder un seul environnement ou en créer plusieurs avec héritage configurable et isolation.

**Conséquences** — Les modèles de configuration ne copient ni secrets ni autorisations d’utiliser les clés. Les modèles IA, budgets et priorités de l’exemple UniversRobot restent illustratifs.

**Décisions liées** — [D15](#d15), [D17](#d17), [D22](#d22) · [Critère E23](03-requirements.md#e23)

## D24

**Comment gérer le passage d’un agent du test à la production ?** — Option **D** validée le 14 décembre 2026

- A · Une identité commune avec les mêmes droits dans les deux environnements.
- B · Deux agents indépendants, configurés séparément.
- C · Un agent commun avec des droits distincts par environnement.
- D · Un agent commun avec une identité d’exécution distincte par environnement. La promotion d’une version est tracée et peut exiger une approbation. Les accès restent propres à la cible.

> oui D

L’agent conserve une identité logique commune. Chaque environnement dispose d’une identité d’exécution indépendante, d’une version suivie et de ses propres autorisations. L’approbation du passage en production est configurable.

**Conséquences** — Une suspension locale laisse les autres environnements opérationnels. Les consommations restent regroupables par agent. Le projet applicatif conserve la responsabilité du code et du comportement métier. Les versions, budgets et priorités de Capucine étaient illustratifs.

**Décisions liées** — [D16](#d16), [D23](#d23) · [Critère E24](03-requirements.md#e24)

## D25

**Que deviennent les demandes déjà acceptées lorsqu’une identité d’exécution est suspendue ?** — Option **D** validée le 14 décembre 2026

- A · Terminer toutes les demandes déjà acceptées, y compris celles en attente.
- B · Annuler les demandes en attente et laisser finir les appels en cours.
- C · Annuler les demandes en attente et tenter d’interrompre tous les appels en cours.
- D · Distinguer une pause temporaire et un arrêt d’urgence. La pause gèle la file de cette identité et laisse finir les appels actifs. La reprise revalide chaque demande. L’urgence annule la file concernée et tente d’interrompre les appels actifs si le fournisseur le permet.

> oui D

Les deux modes refusent les nouvelles demandes de l’identité suspendue et conservent l’historique et l’audit. Après un arrêt d’urgence, la réactivation est explicite et ne restaure pas les demandes annulées.

**Conséquences** — Les autres identités restent opérationnelles. Ne jamais relancer automatiquement une inférence au résultat incertain.

**Décisions liées** — [D16](#d16), [D24](#d24) · [Critère E25](03-requirements.md#e25)

## D26

**Que deviennent les missions déléguées à d’autres agents lorsque l’agent initiateur est suspendu ?** — Option **D** validée le 14 décembre 2026

- A · Laisser toutes les missions déjà déléguées continuer.
- B · Mettre en pause toutes les branches de la mission.
- C · Appliquer le même mode de suspension à toutes les branches de la mission.
- D · Vérifier de quelle autorisation dépend chaque branche. Appliquer le mode de suspension aux travaux dépendant de l’identité suspendue. Laisser continuer les travaux disposant d’une autorisation indépendante encore valide si les résultats requis sont disponibles.

> oui D

Examiner les délégations directes et indirectes et les résultats nécessaires à chaque tâche. Une tâche autorisée qui attend un résultat bloqué reste en attente. Les autres missions indépendantes du même agent continuent.

**Conséquences** — Justifier chaque décision dans l’audit. La propagation cible les travaux concernés et préserve les autres activités des agents sollicités.

**Décisions liées** — [D16](#d16), [D21](#d21), [D25](#d25) · [Critère E26](03-requirements.md#e26)

## D27

**Que faire si une tâche attend un résultat qui ne viendra plus après une annulation définitive ?** — Option **D** validée le 14 décembre 2026

- A · Annuler toute la mission.
- B · Annuler uniquement les tâches qui dépendent du résultat manquant.
- C · Bloquer les tâches concernées jusqu’à une décision humaine.
- D · Laisser le projet déclarer les résultats obligatoires et facultatifs. Bloquer les tâches privées d’un résultat obligatoire et signaler le blocage au projet. Autoriser une sortie partielle uniquement si le projet l’a prévue et identifier les éléments manquants.

> oui D, il faut rester simple et pouvoir évoluer vers un mode personalisé

Prévoir un fonctionnement simple sans configuration détaillée, puis permettre au projet de personnaliser les dépendances. Les branches indépendantes continuent. Une sortie partielle autorisée indique chaque contribution manquante et son motif.

**Conséquences** — Le projet décide de la complétude requise. Le traitement par défaut est précisé en [D28](#d28).

**Décisions liées** — [D21](#d21), [D26](#d26) · [Critère E27](03-requirements.md#e27)

## D28

**En mode simple, que faire si une contribution définitivement indisponible n’a pas été déclarée obligatoire ou facultative ?** — Option **D** validée le 14 décembre 2026

- A · Annuler la tâche qui en dépend.
- B · Suspendre la tâche et demander une décision humaine.
- C · Demander au projet de trancher à chaque incident via l’API.
- D · Considérer toute contribution non qualifiée comme obligatoire. Bloquer uniquement les tâches concernées et prévenir le projet. En mode personnalisé, ne renseigner que les exceptions.

> oui D

Toute contribution est obligatoire sauf exception explicite. Si elle devient définitivement indisponible, CortexMux bloque uniquement les tâches qui en dépendent et prévient le projet.

**Conséquences** — Aucun réglage initial nécessaire. Personnaliser une contribution ne modifie pas les autres. Les sorties partielles restent soumises à D27.

**Décisions liées** — [D26](#d26), [D27](#d27) · [Critère E28](03-requirements.md#e28)

## D29

**Que devient un agent quand la personne qui l’a créé quitte le projet ?** — Option **D** validée le 14 décembre 2026

- A · Suspendre systématiquement l’agent.
- B · Transférer automatiquement sa gestion au responsable du projet.
- C · Exiger un transfert manuel avant de permettre la poursuite de son activité.
- D · Rattacher l’agent au projet par défaut. Au départ du créateur, retirer ses accès et révoquer ses délégations personnelles. L’agent continue avec les autorisations propres au projet. Seuls les travaux privés de droits sont suspendus.

> oui D

L’agent appartient par défaut au projet. Au départ du créateur, révoquer ses accès et ses délégations personnelles dans ce projet. Conserver l’agent, ses autorisations propres au projet, le budget du projet et l’historique identifiant le créateur.

**Conséquences** — Suspendre uniquement les travaux qui perdent les droits nécessaires. Les activités autorisées indépendamment continuent.

**Décisions liées** — [D16](#d16), [D24](#d24), [D26](#d26) · [Critère E29](03-requirements.md#e29)

## D30

**Comment réutiliser un agent dans plusieurs projets ?** — Option **D** validée le 14 décembre 2026

- A · Recréer l’agent dans chaque projet.
- B · Partager un seul agent et une seule identité d’exécution entre les projets.
- C · Copier la configuration dans chaque projet, puis gérer les copies séparément.
- D · Garder l’agent propre à son projet par défaut. Permettre de publier un modèle de configuration versionné pour les projets autorisés. Chaque projet choisit sa version et conserve ses propres identités par environnement, ses droits, ses clés et son budget.

> oui D l'important c'est qu'un projet peut modifier les paramètres via l'accès à cortexmux sans besoin de l'administrateur.

Chaque projet peut modifier directement ses paramètres dans CortexMux sans intervention de l’administrateur du serveur, dans le cadre de ses droits. Cette autonomie vaut aussi pour les agents issus du catalogue facultatif. Le projet choisit ses mises à jour.

**Conséquences** — Une modification locale ne change ni le modèle partagé ni les autres projets. Le catalogue ne transmet aucun secret ni droit d’usage. Le code métier reste géré par les applications.

**Décisions liées** — [D15](#d15), [D23](#d23), [D24](#d24), [D29](#d29) · [Critère E30](03-requirements.md#e30)

## D31

**Au sein du projet, qui peut modifier les paramètres des agents directement dans CortexMux ?** — Option **D** validée le 14 décembre 2026

- A · Le responsable du projet uniquement.
- B · Le responsable et les membres auxquels il délègue ce droit.
- C · Le responsable et l’application du projet via une identité dédiée.
- D · Le responsable par défaut, avec délégation facultative à des membres ou à l’application par groupe de paramètres et par environnement.

> oui D, de toute façon la clé projet permet d'affecter des droit, budget, sous agent si l'administrateur qui a crée la clé a donné les droits

Le responsable gère les réglages par défaut. Il peut déléguer à des membres ou à l’application par groupe de paramètres et par environnement. La clé projet CortexMux permet d’attribuer des droits, de répartir le budget et de gérer des sous-agents selon les permissions explicitement accordées par l’administrateur qui crée la clé.

**Conséquences** — Chaque opération exige la permission correspondante. Un droit d’utilisation ne suffit pas pour déléguer ce droit. Le projet reste autonome dans cette enveloppe via API, SDK et CLI. Le tableau UniversRobot reste illustratif.

**Décisions liées** — [D15](#d15), [D16](#d16), [D30](#d30) · [Critère E31](03-requirements.md#e31)

## D32

**Combien de clés d’accès CortexMux un projet peut-il avoir ?** — Option **D** validée le 14 décembre 2026

- A · Une clé unique pour tout le projet.
- B · Une clé par environnement.
- C · Une clé distincte obligatoire pour chaque application et chaque agent.
- D · Une clé pour démarrer, puis des clés supplémentaires facultatives par application, environnement ou agent. Chaque clé a ses propres permissions et peut être révoquée séparément.

> oui D

Le projet démarre avec une clé principale CortexMux. Les clés supplémentaires sont facultatives et révocables individuellement. Chacune peut avoir ses propres droits, modèles autorisés et limites budgétaires dans l’enveloppe du projet.

**Conséquences** — Créer des clés exige une permission explicite de l’administrateur, distincte de la gestion des sous-agents. Les budgets et modèles de l’exemple UniversRobot restent illustratifs.

**Décisions liées** — [D23](#d23), [D24](#d24), [D31](#d31) · [Critère E32](03-requirements.md#e32)

## D33

**Que deviennent les clés secondaires quand la clé principale est révoquée ?** — Option **D** validée le 14 décembre 2026

- A · Révoquer toutes les clés du projet.
- B · Maintenir les clés secondaires actives.
- C · Suspendre les clés secondaires jusqu’à validation individuelle.
- D · Distinguer le remplacement courant de la clé principale et l’incident de sécurité. Dans le premier cas, conserver les clés secondaires actives. En cas de compromission suspectée, les suspendre jusqu’à vérification et réactivation explicite.

> oui D

Le renouvellement courant de la clé principale préserve les accès secondaires actifs. En cas de compromission suspectée ou de vol confirmé, suspendre les clés secondaires du projet. Vérifier les clés et leurs permissions avant toute réactivation explicite.

**Conséquences** — Remplacer la clé principale après un incident ne suffit pas à réactiver les accès suspendus.

**Décisions liées** — [D31](#d31), [D32](#d32) · [Critère E33](03-requirements.md#e33)

## D34

**Qui peut réactiver les clés secondaires après un incident sur la clé principale ?** — Option **D** validée le 14 décembre 2026

- A · L’administrateur du serveur uniquement.
- B · Le responsable du projet uniquement.
- C · Le responsable du projet et l’administrateur du serveur doivent tous deux approuver.
- D · Le responsable du projet si l’administrateur lui a explicitement délégué ce droit, sinon l’administrateur. La personne utilise un accès indépendant de la clé compromise.

> oui D

L’administrateur du serveur peut déléguer explicitement au responsable du projet la réactivation des clés secondaires après incident. Sans délégation, l’administrateur intervient. Dans les deux cas, utiliser un accès authentifié indépendant de la clé compromise et vérifier les clés et leurs permissions avant réactivation.

**Conséquences** — La permission de créer des clés ne confère pas celle de les réactiver après incident.

**Décisions liées** — [D15](#d15), [D32](#d32), [D33](#d33) · [Critère E34](03-requirements.md#e34)

## D35

**Quand un projet peut créer des clés secondaires, comment définir leurs permissions initiales ?** — Option **D** validée le 14 décembre 2026

- A · Sélectionner chaque permission à la création.
- B · Copier tous les droits délégables de la clé qui crée la nouvelle clé.
- C · Choisir parmi des profils prédéfinis sans personnalisation.
- D · Proposer un profil minimal par défaut, puis permettre au projet de personnaliser et de réutiliser ses profils dans les limites des droits délégables.

> oui D

À la création d’une clé secondaire, sélectionner par défaut le profil minimal qui permet les appels aux modèles autorisés sans droit de gestion. Le projet peut choisir un profil prédéfini, le personnaliser et enregistrer ses propres profils réutilisables.

**Conséquences** — Les permissions attribuées restent limitées aux droits délégables. Les noms et compositions des autres profils proposés restent illustratifs. La récupération après incident exige toujours la délégation prévue en D34 pour le responsable du projet.

**Décisions liées** — [D15](#d15), [D31](#d31), [D32](#d32), [D34](#d34) · [Critère E35](03-requirements.md#e35)

## D36

**Quand un projet modifie un profil de permissions, que deviennent les clés qui l’utilisent déjà ?** — Option **D** validée le 14 décembre 2026

- A · Conserver les permissions initiales de chaque clé. Les changements concernent uniquement les nouvelles clés.
- B · Appliquer immédiatement tous les changements à toutes les clés liées.
- C · Créer une version du profil et laisser le projet choisir les clés à mettre à jour.
- D · Retirer immédiatement les permissions supprimées du profil. Pour les ajouts, demander au projet de confirmer les clés concernées et vérifier les droits délégables avant attribution.

> oui D

Les restrictions prennent effet immédiatement pour toutes les clés liées au profil. Pour étendre les droits, le projet confirme les clés concernées individuellement ou en groupe, sans intervention de l’administrateur du serveur dans son périmètre autorisé.

**Conséquences** — Une modification mixte applique les retraits sans attendre la confirmation des ajouts. Vérifier les droits délégables au moment de l’attribution.

**Décisions liées** — [D31](#d31), [D35](#d35) · [Critère E36](03-requirements.md#e36)

## D37

**Quand une clé perd le droit de déléguer une permission, que deviennent les autorisations déjà accordées par son intermédiaire ?** — Option **D** validée le 14 décembre 2026

- A · Les conserver et bloquer uniquement les nouvelles délégations.
- B · Retirer immédiatement la permission à tous les bénéficiaires concernés.
- C · Suspendre les clés bénéficiaires jusqu’à une revue par le projet.
- D · Retirer immédiatement les droits qui reposent sur cette délégation, y compris en cascade. Conserver les accès accordés indépendamment et les autres permissions.

> oui D

Conserver l’origine et la chaîne de délégation de chaque permission. Lors du retrait du droit de déléguer, invalider immédiatement les autorisations qui en dépendent directement ou indirectement. Préserver les autorisations indépendantes encore valides, y compris le droit d’usage propre du délégant.

**Conséquences** — Réévaluer les droits de chaque bénéficiaire selon les sources restantes. Un droit d’usage indépendant ne suffit pas à maintenir une sous-délégation.

**Décisions liées** — [D15](#d15), [D26](#d26), [D31](#d31), [D36](#d36) · [Critère E37](03-requirements.md#e37)

## D38

**Quelle profondeur de délégation autoriser par défaut ?** — Option **D** validée le 14 décembre 2026

- A · Seule la clé principale peut déléguer.
- B · Autoriser un niveau supplémentaire pour les agents coordinateurs.
- C · Autoriser toute chaîne de délégations explicitement permises, sans limite de profondeur.
- D · Par défaut, seule la clé principale peut déléguer si elle en a le droit. Le projet peut ensuite autoriser certains agents à déléguer à leur tour dans une limite fixée par l’administrateur.

> oui D

L’administrateur fixe le plafond du serveur. Le projet peut choisir une limite plus basse et autoriser certains agents à déléguer sur un nombre limité de niveaux supplémentaires. Par défaut, seule la clé principale peut déléguer si elle en a reçu le droit.

**Conséquences** — Aucun agent ne peut dépasser les limites de sa chaîne de délégation. Les valeurs proposées pour le serveur, les projets et les agents restent illustratives.

**Décisions liées** — [D31](#d31), [D37](#d37) · [Critère E38](03-requirements.md#e38)

## D39

**À qui peut appartenir une clé API fournisseur utilisée par CortexMux Server ?** — Option **D** validée le 14 décembre 2026

- A · Au serveur uniquement, avec accès attribué aux projets.
- B · À chaque projet, qui fournit ses propres clés.
- C · À chaque utilisateur, qui fournit ses clés personnelles.
- D · Au serveur, à une organisation, à un projet ou à un utilisateur. Chaque clé a un propriétaire explicite. Le partage de son usage est facultatif et ne révèle pas le secret.

> oui D

Chaque clé fournisseur chiffrée appartient au serveur, à une organisation, à un projet ou à un utilisateur. Son propriétaire peut autoriser explicitement des utilisateurs, projets ou agents à l’utiliser, fixer des budgets et restrictions, révoquer les accès et consulter les consommations associées.

**Conséquences** — Un projet peut utiliser plusieurs clés de propriétaires différents. Le partage accorde un droit d’usage sans révéler le secret. Les exemples de fournisseurs et d’affectations sont illustratifs.

**Décisions liées** — [D15](#d15), [D23](#d23), [D31](#d31) · [Critère E39](03-requirements.md#e39)

## D40

**Si plusieurs clés sont autorisées pour le même fournisseur et le même modèle, comment choisir celle qui sera facturée ?** — Option **D** validée le 14 décembre 2026

- A · Exiger une référence de clé à chaque demande.
- B · Utiliser uniquement la clé par défaut du projet pour ce fournisseur.
- C · Appliquer un ordre de priorité fixe selon le propriétaire de la clé.
- D · Utiliser la référence explicitement demandée si elle est autorisée. Sinon, en l’absence de référence, utiliser la clé par défaut configurée par le projet pour ce fournisseur et cet environnement. Refuser la demande si la sélection manque ou échoue, sans basculer automatiquement vers une autre clé.

> oui D

Le projet configure une clé par défaut par fournisseur et environnement. Une référence explicite est prioritaire. En son absence uniquement, utiliser la référence par défaut. Refuser si aucune clé ne peut être sélectionnée, si la clé est indisponible ou interdite, ou si le budget est épuisé.

**Conséquences** — Une sélection explicite refusée ne déclenche aucun recours à la clé par défaut. Aucun autre propriétaire ne prend automatiquement en charge la dépense.

**Décisions liées** — [D23](#d23), [D39](#d39) · [Critère E40](03-requirements.md#e40)

## D41

**Quelle clé utiliser si le projet change sa clé par défaut pendant qu’une demande attend dans la file ?** — Option **D** validée le 14 décembre 2026

- A · Utiliser la nouvelle clé par défaut au moment de l’exécution.
- B · Annuler les demandes en attente qui dépendaient de l’ancienne clé par défaut.
- C · Demander au projet de confirmer la clé pour chaque demande concernée.
- D · Conserver la référence sélectionnée à l’admission et revérifier ses droits, sa disponibilité et son budget avant l’appel. Si elle ne passe plus ces contrôles, refuser sans basculement. Le nouveau défaut s’applique aux nouvelles demandes.

> oui D

La file SQLite conserve uniquement la référence de la clé sélectionnée à l’admission, jamais sa valeur secrète. Le changement de clé par défaut concerne les nouvelles demandes sans sélection explicite.

**Conséquences** — Une demande en attente garde sa référence initiale. Avant l’appel, refuser sans basculement si la clé est révoquée ou indisponible, si les droits ont été retirés ou si le budget est épuisé.

**Décisions liées** — [D39](#d39), [D40](#d40) · [Critère E41](03-requirements.md#e41)

## D42

**Lors du renouvellement d’une clé fournisseur pour le même compte de facturation, que deviennent les demandes en attente ?** — Option **D** validée le 14 décembre 2026

- A · Annuler les demandes concernées et les soumettre à nouveau.
- B · Conserver l’ancienne version du secret pour les demandes en attente tant qu’elle reste valide.
- C · Demander au responsable de confirmer la migration des demandes en attente à chaque renouvellement.
- D · Conserver la référence et utiliser la nouvelle version du secret si la continuité du compte de facturation est confirmée. Si elle est incertaine ou si le compte change, créer une référence distincte et appliquer D41 aux demandes existantes.

> oui D

Lorsque le compte de facturation reste le même et que cette continuité est confirmée, conserver la référence logique et activer une nouvelle version du secret chiffré. Les demandes en attente utilisent la version active après les contrôles de D41. Les configurations clientes, permissions et budgets sont conservés.

**Conséquences** — Conserver les métadonnées des versions pour l’audit. Si le compte change ou si sa continuité reste incertaine, créer une référence distincte sans transférer les demandes en attente.

**Décisions liées** — [D39](#d39), [D40](#d40), [D41](#d41) · [Critère E42](03-requirements.md#e42)

## D43

**Comment confirmer que la nouvelle clé dépend du même compte de facturation ?** — Option **D** validée le 14 décembre 2026

- A · Accepter la confirmation du propriétaire de la clé.
- B · Exiger une vérification automatique auprès du fournisseur. Si elle est impossible, créer une nouvelle référence.
- C · Exiger une vérification manuelle par l’administrateur du serveur.
- D · Comparer les identifiants de facturation vérifiables quand ils sont disponibles. Sinon, permettre au propriétaire autorisé de fournir un justificatif vérifiable et tracer la validation. En cas de divergence ou de doute, créer une nouvelle référence.

> oui D, toujours au plus simple , mais possibilité d'évolution et de paramétrage préci

Privilégier la vérification automatique du compte de facturation. Si elle est indisponible, permettre au propriétaire autorisé de fournir un justificatif vérifiable. Tracer la méthode, la date et le responsable de chaque validation. Refuser l’activation d’une clé invalide. En cas de divergence ou de doute, créer une référence distincte.

**Principe transversal** — Prévoir un fonctionnement simple par défaut et permettre un paramétrage précis et progressif selon les besoins.

**Conséquences** — Une réponse positive à un appel ne suffit pas à établir la continuité du compte. Le parcours courant ne nécessite pas d’intervention administrative systématique.

**Décisions liées** — [D27](#d27), [D39](#d39), [D42](#d42) · [Critère E43](03-requirements.md#e43)

## D44

**Après un renouvellement réussi, combien de temps conserver l’ancienne valeur secrète dans le coffre CortexMux ?** — Option **D** validée le 14 décembre 2026

- A · Supprimer immédiatement l’ancien secret dans tous les cas.
- B · Conserver l’ancien secret pendant un délai fixe commun à tous les projets.
- C · Demander au propriétaire de choisir la durée à chaque renouvellement.
- D · Supprimer l’ancien secret par défaut. Permettre une courte période de retour arrière si elle a été configurée et autorisée avant le renouvellement. Exclure les secrets compromis ou révoqués et supprimer automatiquement la copie à l’échéance.

> oui D

Après renouvellement réussi, supprimer par défaut l’ancien secret du coffre CortexMux. Une conservation temporaire pour retour arrière exige une autorisation et une durée configurée avant le renouvellement, dans les limites permises. Supprimer automatiquement le secret à l’échéance et immédiatement en cas de compromission ou de révocation.

**Conséquences** — Conserver les métadonnées des versions. La suppression locale ne vaut pas révocation chez le fournisseur.

**Décisions liées** — [D42](#d42), [D43](#d43) · [Critère E44](03-requirements.md#e44)

## D45

**Quel rôle CortexMux doit-il jouer dans la révocation de l’ancienne clé chez le fournisseur après un renouvellement courant ?** — Option **D** validée le 14 décembre 2026

- A · Laisser le propriétaire gérer la révocation sans suivi dans CortexMux.
- B · Rappeler au propriétaire de révoquer la clé et lui permettre de déclarer l’opération effectuée.
- C · Demander la révocation automatiquement dès que le fournisseur le permet et que les droits nécessaires sont accordés.
- D · Par défaut, rappeler au propriétaire de révoquer la clé. Proposer une automatisation facultative avec autorisation explicite si le fournisseur le permet. Respecter le délai de retour arrière de D44 et distinguer une déclaration manuelle d’une confirmation du fournisseur.

> oui D

Après un renouvellement courant, rappeler par défaut au propriétaire de révoquer l’ancienne clé chez le fournisseur. Automatiser uniquement sur autorisation explicite si le fournisseur le permet. Respecter le délai de retour arrière. En cas d’incompatibilité, conserver la procédure manuelle. Alerter le propriétaire en cas d’échec.

**Conséquences** — Distinguer dans l’historique la déclaration du propriétaire et la confirmation du fournisseur. Le suivi ne prolonge pas la conservation de l’ancien secret.

**Décisions liées** — [D39](#d39), [D42](#d42), [D44](#d44) · [Critère E45](03-requirements.md#e45)

## D46

**Comment réagir si une clé fournisseur partagée est suspectée de compromission ?** — Option **D** validée le 14 décembre 2026

- A · Alerter le propriétaire et lui laisser décider de la suspension.
- B · Bloquer immédiatement la clé dans CortexMux et laisser le propriétaire gérer la révocation chez le fournisseur.
- C · Bloquer immédiatement la clé et demander sa révocation chez le fournisseur dès que les droits techniques le permettent.
- D · Bloquer immédiatement la clé pour tous ses bénéficiaires, alerter le propriétaire et prévenir les projets concernés. Demander la révocation sans délai uniquement si une autorisation explicite couvre les incidents et si le fournisseur le permet. Sinon, guider le propriétaire dans la révocation manuelle.

> oui D

Dès la suspicion, bloquer la clé pour tous ses bénéficiaires, refuser les nouvelles demandes qui la ciblent et bloquer celles en attente. Alerter immédiatement le propriétaire, prévenir automatiquement les projets concernés et conserver l’historique de l’incident.

**Conséquences** — Ne pas attendre la fin du délai de retour arrière. La révocation automatique chez le fournisseur exige une autorisation explicite couvrant les incidents et une prise en charge technique. Sinon, guider le propriétaire dans la procédure manuelle. Les accès indépendants restent disponibles sans basculement automatique.

**Décisions liées** — [D40](#d40), [D41](#d41), [D44](#d44), [D45](#d45) · [Critère E46](03-requirements.md#e46)

## D47

**Après remplacement sécurisé de la clé compromise, que faire des demandes bloquées dans la file ?** — Option **D** validée le 14 décembre 2026

- A · Les annuler et laisser chaque projet soumettre de nouvelles demandes.
- B · Les reprendre automatiquement après vérification des droits et du budget.
- C · Exiger une confirmation individuelle pour chaque demande.
- D · Laisser chaque projet confirmer la reprise de ses demandes en une fois ou par sélection. Revérifier la référence, les droits et le budget avant chaque appel.

> oui D

Après remplacement sécurisé, chaque projet peut confirmer la reprise de toutes ses demandes bloquées ou d’une sélection, en annuler ou les maintenir en attente. Seules les demandes jamais transmises au fournisseur sont admissibles à cette reprise.

**Conséquences** — Vérifier avant chaque appel la référence initiale, les permissions et le budget. Exclure les appels déjà transmis dont le résultat est incertain de toute reprise automatique.

**Décisions liées** — [D41](#d41), [D42](#d42), [D46](#d46) · [Critère E47](03-requirements.md#e47)

## D48

**Comment traiter un appel déjà transmis lorsque le fournisseur ne renvoie pas de résultat et que la facturation reste incertaine ?** — Option **D** validée le 14 décembre 2026

- A · Signaler l’incertitude et laisser le projet effectuer les vérifications.
- B · Demander au responsable du projet de clôturer manuellement chaque cas.
- C · Interroger le fournisseur si possible, puis clôturer les cas non résolus avec le statut « résultat inconnu ».
- D · Vérifier automatiquement le statut si le fournisseur le permet, sans renvoyer la demande. Pour les cas non résolus, laisser le projet clôturer le dossier ou autoriser une nouvelle tentative après avertissement du risque de double facturation.

> oui D

Vérifier automatiquement le statut et récupérer le résultat quand le fournisseur le permet, sans relancer l’inférence. Tracer l’exécution confirmée et imputer la consommation lorsque la facturation est confirmée. Conserver un statut incertain pour les éléments non vérifiés.

**Conséquences** — Le projet peut clôturer le dossier en conservant l’historique ou autoriser explicitement une nouvelle tentative après avertissement du risque de double facturation. Relier chaque tentative à la demande initiale.

**Décisions liées** — [D21](#d21), [D41](#d41), [D47](#d47) · [Critère E48](03-requirements.md#e48)

## D49

**Quand la facturation d’un appel reste incertaine, comment calculer le budget encore disponible ?** — Option **D** validée le 14 décembre 2026

- A · Ne déduire que les frais confirmés.
- B · Réserver le coût estimé jusqu’à confirmation ou résolution manuelle.
- C · Réserver le coût estimé pendant un délai fixe, puis libérer automatiquement la somme.
- D · Réserver le coût estimé par défaut. À la confirmation, remplacer la réserve par le coût réel ou la libérer si aucun frais n’est dû. En cas d’incertitude prolongée, alerter le projet et permettre une décision autorisée selon une politique configurable.

> oui D

Afficher séparément les dépenses confirmées, les montants réservés et le budget disponible. Réserver par défaut le coût estimé de chaque tentative à facturation incertaine. Remplacer la réserve par les frais réels confirmés ou la libérer si le fournisseur confirme qu’aucuns frais ne sont dus.

**Conséquences** — Si l’incertitude persiste, notifier le projet et appliquer sa politique. Toute libération manuelle exige une autorisation et une trace dans l’audit. La clôture de la demande ne prouve pas l’absence de frais. Les montants de l’exemple sont illustratifs.

**Décisions liées** — [D20](#d20), [D48](#d48) · [Critère E49](03-requirements.md#e49)

## D50

**Si un appel au résultat incertain doit être retenté, comment contrôler le budget de la nouvelle tentative ?** — Option **D** validée le 14 décembre 2026

- A · Attendre la résolution de la première facturation avant toute nouvelle tentative.
- B · Réutiliser la réserve initiale pour les deux tentatives.
- C · Exiger une validation budgétaire distincte du responsable pour chaque nouvelle tentative.
- D · Conserver la réserve initiale et vérifier que le budget disponible couvre aussi la nouvelle tentative. Si le budget suffit, l’autorisation explicite prévue en D48 suffit. Sinon, bloquer la nouvelle tentative et indiquer le montant manquant.

> oui D

Chaque tentative physique possède sa propre estimation et sa propre réserve. Conserver la réserve initiale tant que la facturation reste incertaine selon D49. Si le budget disponible est insuffisant, bloquer la nouvelle tentative et indiquer le montant manquant.

**Conséquences** — Imputer séparément chaque tentative facturée. Libérer la réserve d’une tentative confirmée gratuite ou abandonnée avant transmission. Une autorisation explicite selon D48 suffit si le budget le permet.

**Décisions liées** — [D48](#d48), [D49](#d49) · [Critère E50](03-requirements.md#e50)

## D51

**Où CortexMux Server doit-il conserver les clés API fournisseurs sur le Mac Studio ?** — Option **D** validée le 14 décembre 2026

- A · Dans le trousseau macOS, avec les références et métadonnées dans SQLite.
- B · Dans SQLite sous forme chiffrée, avec une clé maîtresse conservée dans le trousseau macOS.
- C · Dans un gestionnaire de secrets externe dès la première installation.
- D · Démarrer avec B et prévoir une interface de coffre permettant de remplacer ultérieurement le stockage des secrets sans modifier les références des projets.

> oui D

Sur le Mac Studio, chiffrer chaque secret fournisseur avant son enregistrement dans SQLite. Conserver la clé maîtresse séparément dans le trousseau macOS. Le coffre local fonctionne sans service externe obligatoire.

**Conséquences** — Une interface de coffre doit permettre une migration ultérieure sans changer les références des projets ni les applications clientes. Les autres coffres cités sont des pistes d’évolution. Le démarrage et la récupération restent à préciser.

**Décisions liées** — [D39](#d39), [D42](#d42), [D44](#d44) · [Critère E51](03-requirements.md#e51)

## D52

**Après un redémarrage du Mac Studio, si CortexMux Server démarre alors que le coffre est verrouillé, quels services doivent rester disponibles ?** — Option **D** validée le 14 décembre 2026

- A · Attendre le déverrouillage du coffre avant d’accepter toute demande.
- B · Autoriser uniquement les contrôles d’état et le déverrouillage.
- C · Accepter les demandes autorisées indépendantes du coffre et mettre en attente celles qui exigent un secret.
- D · Accepter les demandes autorisées indépendantes du coffre. Par défaut, refuser immédiatement celles qui exigent un secret avec un statut explicite. Proposer une attente limitée configurable, suivie d’une revalidation avant exécution.

> il faudrait pouvoir avoir une clé active avec une date d'experation et à la fin de l'expiration c'est une autre clé sur un autre protocole qui prend le relais par exemple. pour la question 52, réponse D

Quand le coffre est verrouillé, maintenir les services indépendants dont les contrôles d’accès fonctionnent. Refuser explicitement par défaut les demandes nécessitant un secret. Permettre une attente limitée configurable, puis revalider avant exécution.

**Besoin complémentaire** — Prévoir une date d’expiration pour la clé active et permettre à une autre clé de prendre automatiquement le relais à l’échéance, éventuellement sur un autre protocole. Le périmètre du relais est précisé en [D53](#d53).

**Décisions liées** — [D41](#d41), [D51](#d51) · [Critère E52](03-requirements.md#e52)

## D53

**Pour le relais à expiration, que désigne « un autre protocole » dans ton exemple ?** — Option **D** validée le 14 décembre 2026

- A · Une autre API fournisseur, par exemple passer d’OpenAI à Anthropic.
- B · Un autre mode d’authentification, par exemple passer d’une clé API à OAuth.
- C · Un autre chemin réseau vers CortexMux, par exemple passer de Thunderbolt à Tailscale avec une autre clé d’accès.
- D · Pouvoir configurer ces trois possibilités indépendamment, avec un simple remplacement de clé par défaut.

> oui D

Programmer les dates et heures d’activation et d’expiration. Par défaut, seule la clé change. Le fournisseur, le modèle, le protocole API, la méthode d’authentification, la connexion réseau et le budget associé peuvent changer indépendamment si ces modifications sont configurées et autorisées avant l’échéance.

**Conséquences** — Distinguer une transition programmée d’un basculement sur erreur. Respecter les sélections explicites et les références déjà admises selon D40 à D42.

**Décisions liées** — [D40](#d40), [D41](#d41), [D42](#d42), [D52](#d52) · [Critère E53](03-requirements.md#e53)

## D54

**Quand le service CortexMux démarre sur le Mac Studio, comment déverrouiller le coffre sans session utilisateur ouverte ?** — Option **D** validée le 14 décembre 2026

- A · Attendre systématiquement une intervention manuelle.
- B · Tenter un déverrouillage automatique pour le service dès le démarrage.
- C · Attendre l’ouverture d’une session macOS autorisée pour tenter le déverrouillage.
- D · Garder le déverrouillage manuel par défaut et proposer un mode automatique explicitement activé pour le service sur le Mac Studio. En cas d’échec, conserver le fonctionnement partiel de D52 et prévenir l’administrateur.

> oui D

Chaque serveur propose un déverrouillage manuel par défaut, à l’ouverture d’une session macOS autorisée ou automatique au démarrage du service après activation explicite. Tracer les déverrouillages. En cas d’échec, prévenir l’administrateur et appliquer D52.

**Conséquences** — Ne pas enregistrer la clé maîtresse en clair. Qualifier séparément le démarrage de macOS après une coupure et l’accès du service au coffre sans session ouverte sur le Mac Studio.

**Décisions liées** — [D51](#d51), [D52](#d52) · [Critère E54](03-requirements.md#e54)

## D55

**Comment préparer la récupération du coffre si le Mac Studio et son trousseau deviennent définitivement inaccessibles ?** — Option **D** validée le 14 décembre 2026

- A · Restaurer les métadonnées et demander aux propriétaires de fournir de nouvelles clés.
- B · Prévoir une sauvegarde chiffrée et un code de récupération hors du Mac, détenu par un responsable.
- C · Exiger plusieurs responsables pour autoriser toute restauration.
- D · Proposer une sauvegarde chiffrée et un code de récupération conservé séparément hors du Mac, avec une option de récupération à plusieurs responsables pour les organisations qui le souhaitent.

> oui D

Prévoir une sauvegarde chiffrée et, par défaut, un code de récupération personnel conservé hors du serveur, séparément de la sauvegarde. Permettre une récupération collective configurable. Vérifier la restauration sur une nouvelle machine, conserver son historique et permettre le renouvellement de la clé maîtresse.

**Conséquences** — La récupération doit fonctionner sans le trousseau d’origine. Le seuil de deux responsables sur trois reste illustratif.

**Décisions liées** — [D51](#d51), [D54](#d54) · [Critère E55](03-requirements.md#e55)

## D56

**Après restauration d’une sauvegarde, quand les clés fournisseurs peuvent-elles redevenir utilisables ?** — Option **D** validée le 14 décembre 2026 En attente de réponse.

- A · Dès que le coffre est déchiffré.
- B · Après validation manuelle de chaque clé par son propriétaire.
- C · Après remplacement systématique de toutes les clés.
- D · Réactiver les clés dont la validité et les autorisations actuelles sont vérifiables. Maintenir les autres en attente de vérification et bloquer celles dont la révocation est connue.

> oui D

Réactiver automatiquement les seuls accès dont la clé est valide et les droits actuels vérifiés. Désactiver les clés expirées et bloquer les clés révoquées. Si le fournisseur est indisponible ou les droits incertains, attendre la vérification. Réexaminer les autorisations en cas de départ du propriétaire.

**Conséquences** — Une sauvegarde ancienne ne suffit jamais à rétablir un droit retiré. Les services locaux indépendants restent disponibles si leurs contrôles d’accès fonctionnent.

**Décisions liées** — [D39](#d39), [D52](#d52), [D55](#d55) · [Critère E56](03-requirements.md#e56)

## D57

**Comment retrouver les changements de droits intervenus depuis la sauvegarde si le serveur d’origine est perdu ?** — Option **D** validée le 14 décembre 2026 En attente de réponse.

- A · Faire revalider manuellement tous les accès restaurés.
- B · Utiliser un journal des changements sauvegardé séparément sur un support local indépendant.
- C · Répliquer les changements vers un second serveur privé.
- D · Prévoir la revalidation manuelle par défaut, avec un journal protégé facultatif sur un support indépendant ou un second serveur. Automatiser seulement les vérifications couvertes par un historique complet et à jour.

> oui D

Par défaut, revalider manuellement les droits après restauration. Permettre un journal de sécurité protégé, sans valeurs secrètes, sur un support indépendant, un NAS ou un second serveur privé CortexMux. Seul un historique complet, vérifié et à jour permet de rétablir automatiquement les changements couverts.

**Conséquences** — Si le journal est absent, incomplet ou trop ancien, maintenir les accès incertains en attente de validation selon D56.

**Décisions liées** — [D55](#d55), [D56](#d56) · [Critère E57](03-requirements.md#e57)

## D58

**Si le journal indépendant est activé et que le NAS ou le second serveur devient indisponible, quelles modifications CortexMux doit-il accepter ?** — Option **D** validée le 14 décembre 2026 En attente de réponse.

- A · Suspendre toutes les modifications de sécurité jusqu’au rétablissement de la synchronisation.
- B · Accepter les modifications localement et les synchroniser au retour du support.
- C · Appliquer immédiatement les restrictions et attendre la synchronisation avant tout élargissement de droits.
- D · Continuer localement par défaut, alerter et synchroniser au retour du support. Proposer un mode strict qui diffère les extensions de droits. Toujours appliquer immédiatement les révocations et suspensions.

> ok pour D

En mode standard, continuer à appliquer localement les modifications autorisées pendant une interruption de synchronisation. En mode strict, différer les extensions de droits et les hausses de budget. Dans les deux modes, maintenir les inférences autorisées et appliquer immédiatement les révocations, suspensions et réductions de droits.

**Conséquences** — Alerter l’administrateur, journaliser localement et resynchroniser automatiquement au retour du support. En cas de perte du serveur avant synchronisation, appliquer D57.

**Décisions liées** — [D36](#d36), [D57](#d57) · [Critère E58](03-requirements.md#e58)

## D59

**En mode strict, que faire des extensions de droits et des hausses de budget différées une fois le journal resynchronisé ?** — Option **D** validée le 14 décembre 2026 En attente de réponse.

- A · Annuler les demandes différées et demander une nouvelle soumission.
- B · Exiger une confirmation individuelle après revalidation.
- C · Revalider les demandes et permettre une confirmation groupée par projet.
- D · Revalider automatiquement chaque demande. Appliquer celles qui restent autorisées, déjà approuvées et sans changement pertinent. Refuser les demandes expirées ou interdites et demander confirmation pour les autres cas.

> ok pour d

Après resynchronisation du journal, revalider chaque modification différée. Appliquer automatiquement les demandes déjà approuvées, toujours valides et sans conflit. Refuser les demandes expirées, interdites ou dépassant le budget disponible. Réexaminer toute politique modifiée et demander confirmation pour les conflits encore admissibles.

**Conséquences** — Ne jamais appliquer deux fois une modification. Produire un rapport par projet indiquant les changements appliqués, refusés ou nécessitant une intervention.

**Décisions liées** — [D36](#d36), [D58](#d58) · [Critère E59](03-requirements.md#e59)

## D60

**Combien de temps une modification différée en mode strict doit-elle rester valable ?** — Option **D** validée le 14 décembre 2026

- A · Jusqu’à la resynchronisation, sans expiration propre à la demande.
- B · Pendant une durée fixe commune à tous les projets.
- C · Pendant une durée choisie par le demandeur à chaque soumission.
- D · Appliquer une durée par défaut définie sur le serveur. Permettre au projet de la raccourcir selon le type de modification, sans prolonger les droits ou approbations nécessaires.

> oui d

Le serveur définit la durée de validité par défaut des modifications différées en mode strict. Chaque projet peut la raccourcir par type de modification. Les durées proposées en exemple restent indicatives.

**Conséquences** — Ne prolonger aucun droit ni aucune approbation. Refuser automatiquement toute demande expirée, historiser le refus et prévenir le demandeur.

**Décisions liées** — [D58](#d58), [D59](#d59) · [Critère E60](03-requirements.md#e60)

## D61

**Comment un projet doit-il désigner le modèle à utiliser pour une demande ?** — Option **D** validée le 14 décembre 2026

- A · Préciser le fournisseur et le modèle à chaque appel.
- B · Utiliser uniquement des alias configurés par le projet.
- C · Décrire les capacités requises et laisser CortexMux choisir parmi les modèles autorisés.
- D · Configurer un modèle par défaut par type de tâche et environnement. Permettre aussi un alias, un choix explicite ou une sélection par capacités sur demande.

> oui D , valeur par défaut le projet choisi comme actuellement

Le projet garde la main sur le choix du modèle par défaut. Il peut conserver son choix actuel et un seul modèle, ou affiner ses réglages par environnement, agent et type de tâche. Permettre aussi une sélection explicite, un alias ou une sélection par capacités à la demande.

**Conséquences** — Ne pas imposer de sélection automatique aux projets existants. Si un choix explicite est indisponible ou interdit, signaler une erreur sans substitution silencieuse. Respecter les restrictions de confidentialité, les autorisations et le budget.

**Décisions liées** — [D23](#d23), [D30](#d30), [D40](#d40), [D53](#d53) · [Critère E61](03-requirements.md#e61)

## D62

**Sans sélection explicite dans la demande, quel réglage doit primer si l’agent et la tâche indiquent deux modèles différents ?** — Option **D** validée le 15 décembre 2026

- A · Toujours privilégier le modèle de l’agent.
- B · Toujours privilégier le modèle de la tâche.
- C · Signaler le conflit et demander au projet de le résoudre.
- D · Privilégier la tâche par défaut et permettre au projet d’inverser cette priorité. En l’absence de réglage spécifique, conserver le choix par défaut du projet.

> ok d

Ordre par défaut de sélection du modèle, du plus prioritaire au moins prioritaire — choix explicite du projet dans la demande, tâche, agent, modèle par défaut du projet. Le projet peut inverser les deux niveaux intermédiaires.

**Conséquences** — Les contraintes d’environnement, de confidentialité, de capacités, de permissions et de budget restent obligatoires. Sans règle spécifique, préserver le choix du projet.

**Décisions liées** — [D23](#d23), [D61](#d61) · [Critère E62](03-requirements.md#e62)

## D63

**Si le modèle choisi par configuration ne possède pas une capacité obligatoire, comme le JSON strict, comment traiter la demande ?** — Option **D** validée le 15 décembre 2026

- A · Refuser la demande en indiquant la capacité manquante.
- B · Proposer des modèles compatibles et attendre le choix du projet.
- C · Choisir automatiquement parmi les modèles compatibles autorisés par le projet.
- D · Refuser par défaut avec un diagnostic. Permettre au projet de définir une liste ordonnée de remplaçants autorisés pour cette tâche, vérifiés avant tout appel.

> oui D, il est logique que si un agent utilisé openai gpt 5,2 et qu'il n'est plus supporté qu'une alternative peut être configuré sans devoir toucher à l'agent

Si un modèle configuré est incompatible ou retiré par son fournisseur, refuser par défaut avec un diagnostic. Le projet peut définir dans CortexMux une liste ordonnée de remplaçants sans modifier l’agent. Le retrait de GPT-5.2 est un exemple hypothétique.

**Conséquences** — Vérifier chaque alternative avant tout appel. Respecter les capacités obligatoires, la confidentialité, l’environnement, les permissions, le budget et la sélection de clé. Le cas d’un identifiant physique explicitement envoyé par l’agent est précisé en [D64](#d64).

**Décisions liées** — [D40](#d40), [D61](#d61), [D62](#d62) · [Critère E63](03-requirements.md#e63)

## D64

**Si un agent envoie explicitement un identifiant de modèle retiré, comment permettre au projet de le remplacer sans modifier l’agent ?** — Option **D** validée le 15 décembre 2026

- A · Maintenir le refus strict et modifier l’agent.
- B · Exiger une migration unique de l’agent vers un alias stable.
- C · Demander au projet de confirmer chaque substitution.
- D · Conserver le refus par défaut et autoriser une règle de migration explicite du projet pour cet ancien identifiant. Limiter sa portée aux agents et environnements désignés. Indiquer le modèle demandé et le modèle réellement utilisé dans la réponse et l’audit.

> oui D, il faut permettre de défnir ça au niveau serveur également

Permettre de définir les redirections au niveau du serveur et de chaque projet. Pour un modèle dont le retrait est confirmé, une règle autorisée permet de conserver l’identifiant envoyé par l’agent. Sans règle applicable, maintenir le refus. La règle peut préciser les agents, les environnements, la date d’activation, les capacités requises, la cible et les limites budgétaires.

**Conséquences** — Indiquer dans la réponse et l’audit les modèles demandé et réellement utilisé. Exclure les pannes temporaires et les refus d’autorisation. La priorité entre les deux niveaux est définie en [D65](#d65).

**Décisions liées** — [D61](#d61), [D63](#d63) · [Critère E64](03-requirements.md#e64)

## D65

**Si le serveur et le projet prévoient deux remplaçants différents pour un même modèle retiré, quelle règle doit primer ?** — Option **D** validée le 15 décembre 2026

- A · Toujours appliquer la règle du serveur.
- B · Toujours appliquer la règle du projet quand elle existe.
- C · Bloquer la demande jusqu’à résolution du conflit.
- D · Proposer la règle serveur comme valeur commune. Chaque projet peut accepter cet héritage, choisir son propre remplaçant ou désactiver la redirection pour cet identifiant.

> oui D, attention au sur paramétrage , il faut que tout ça reste simple et compréhensible au niveau des héritage et configuration

Le serveur définit les redirections communes. Pour un identifiant retiré, le projet peut hériter de la règle serveur, choisir sa propre cible ou désactiver la redirection. Les restrictions obligatoires restent applicables dans les trois cas.

**Principe transversal** — Limiter les réglages nécessaires. Rendre compréhensibles le résultat de l’héritage et l’origine de la configuration appliquée.

**Conséquences** — Une règle désactivée ne revient pas à l’héritage. Si la cible personnalisée est interdite, refuser sans essayer la cible serveur.

**Décisions liées** — [D43](#d43), [D61](#d61), [D64](#d64) · [Critère E65](03-requirements.md#e65)

## D66

**Afficher la valeur effective et son origine dans toute l’interface de configuration de CortexMux Server ?** — Proposition validée le 15 décembre 2026

> oui mets en lumière "origine de la valeur"

Mettre en évidence **Origine de la valeur** à côté de la valeur effective dès la vue principale. Nommer la source et préciser si elle définit, transmet ou impose le réglage. Réserver les détails techniques à la vue avancée facultative.

**Conséquences** — Afficher les actions Modifier et Rétablir selon les droits et les exceptions existantes. Identifier les contraintes imposées par un cadenas accompagné d’un libellé explicite. Aucun réglage supplémentaire pour accepter les valeurs héritées.

**Décisions liées** — [D43](#d43), [D65](#d65) · [Critère E66](03-requirements.md#e66)

## D67

**Simuler le routage depuis l’interface, la CLI et l’API ?** — Proposition validée et complétée le 15 décembre 2026

> oui je valide la simulation du routage depuis l'interface, la CLI et l'API. par contre dans l'administration, quand va sur un projet ou une tache on peut directement voir cette liste également, on ajoute des records pour les exceptions et le serveur de base possède les configurations défini, on peut donc écraser les valeurs au plus bas niveau mais on aura que ce record pour l'exception et pas une réplication de chaque record défini dans les parents vers les enfants car sinon ça devient immaintenable

Les fiches projet et tâche affichent directement la configuration effective et l’origine de chaque valeur. Le serveur définit le socle commun. Aux niveaux descendants, enregistrer uniquement les exceptions explicites au niveau où elles sont définies. Aucun enregistrement hérité ne doit être recopié.

**Conséquences** — Une modification du parent se répercute sur les valeurs héritées sans écriture chez les descendants. Rétablir supprime l’exception locale. La simulation utilise les mêmes règles et ne déclenche aucune inférence.

**Décisions liées** — [D22](#d22), [D62](#d62), [D66](#d66) · [Critère E67](03-requirements.md#e67)

## D68

**Conserver une exception qui devient identique à la valeur du parent ?** — Oui, validé le 15 décembre 2026

> **Je recommande de conserver l’exception tant que l’utilisateur ne clique pas sur « Rétablir ».** Les agents sont testé avec de la donnée et un modèle le changer peut donner des problèmes

Conserver l’exception et son origine locale jusqu’à l’action explicite « Rétablir ». L’égalité temporaire avec une valeur héritée ne supprime pas l’enregistrement. Un agent testé sur des données avec un modèle donné peut se comporter différemment après un changement de modèle.

**Conséquences** — Une modification ultérieure du parent ne doit pas changer la valeur explicitement choisie. Rétablir supprime l’exception et reprend la valeur actuelle du parent. La conservation de la configuration ne dispense pas des contrôles d’autorisation.

**Décisions liées** — [D62](#d62), [D66](#d66), [D67](#d67) · [Critère E68](03-requirements.md#e68)

## D69

**Verrouiller le modèle qualifié d’un agent ou d’une tâche et signaler les changements au tableau de bord ?** — Oui, validé le 15 décembre 2026

> oui il faudrait avoir un tableau de bord qui affiche des "led" orange pour dire attention le parent a changé de modèle et rouge quand le modèle n'existe plus de sorte d'aller voir dans ce projet comment fixer ça, mais lorsqu'il sagit de prompt on peut changer de modèle lorsqu'il s'agit d'une tache hyper specifique il faut pouvoir vérrouiller un agent ou une tache d'un agent sur un modèle

Les prompts ordinaires gardent le choix du modèle par défaut. Le projet peut verrouiller un agent entier ou une seule de ses tâches sur le modèle et la version qualifiés. Aucun alias ou remplacement ne peut modifier cette cible sans validation explicite du projet.

**Conséquences** — Afficher un voyant orange quand le parent change de modèle et rouge quand le modèle utilisé n’existe plus. Donner accès au réglage concerné dans le projet. Un verrouillage de tâche ne contraint pas les autres tâches de l’agent.

**Décisions liées** — [D64](#d64), [D66](#d66), [D68](#d68) · [Critère E69](03-requirements.md#e69)

## D70

**Comment acquitter le voyant orange après un changement de modèle parent ?** — Validé le 15 décembre 2026

> oui j'accepte

« Conserver le modèle actuel » acquitte uniquement le changement examiné et maintient le verrouillage. « Examiner le nouveau modèle » ouvre la comparaison sans changer de modèle. « Reporter » conserve le voyant orange.

**Conséquences** — Conserver l’historique. Un nouveau changement du parent réactive le voyant orange. Un retrait confirmé reste signalé en rouge jusqu’à résolution.

**Décisions liées** — [D68](#d68), [D69](#d69) · [Critère E70](03-requirements.md#e70)

## D71

**Comment identifier la clé et rendre le tunnel compréhensible pour le projet appelant ?** — Validé le 15 décembre 2026.

> il faudrait que chaque clé identifiant un projet, un agent, un job soit identifiable avec du charactère unique. exemple "macstudio_uno_universrobot_blaise_verification_code"

Chaque clé associée à un projet, un agent ou un job doit avoir un identifiant unique et lisible.

> oui je valide, cette clé permet l'exchange clair entre les taches et le serveur mais cette identifiant doit être stocké de façon plus unique avec un GUID, cette clé permet juste de comprendre plus simplement dans les projets appelant quel tunnel il emprunte

Stocker un GUID permanent comme identifiant de référence de la clé. Générer un nom lisible unique pour que le projet appelant reconnaisse le tunnel de la tâche vers le serveur. Ajouter un suffixe en cas de collision. Conserver un secret d’authentification distinct et un identifiant par exécution.

**Conséquences** — Les relations internes reposent sur le GUID. Le nom lisible sert à la compréhension du trajet. Ni le nom ni le GUID ne confèrent de droit d’accès.

**Décisions liées** — [D24](#d24), [D32](#d32), [D53](#d53) · [Critère E71](03-requirements.md#e71)

## D72

**Que faire si le serveur du modèle est temporairement indisponible avant tout envoi ?** — Option **D** validée le 15 décembre 2026

- A · Refuser immédiatement.
- B · Attendre le retour du modèle dans la limite du délai de la demande.
- C · Basculer immédiatement vers une alternative autorisée.
- D · Attendre par défaut et permettre un basculement configuré après un délai plus court.

> D

Conserver la demande dans la file SQLite. Reprendre automatiquement si le modèle revient avant expiration. À l’échéance, refuser explicitement toute demande encore en attente. La stratégie est héritée du serveur avec possibilité d’exception locale.

**Conséquences** — Une alternative exige une autorisation préalable et un délai configuré. Ne jamais remplacer une cible verrouillée ou explicitement imposée, ni envoyer au cloud des données réservées au local. Cette stratégie concerne uniquement les demandes jamais transmises.

**Décisions liées** — [D41](#d41), [D48](#d48), [D63](#d63), [D67](#d67), [D69](#d69) · [Critère E72](03-requirements.md#e72)

## D73

**Que faire si la file locale est saturée alors que le modèle reste disponible ?** — Option **D** validée le 15 décembre 2026

- A · Attendre la cible initiale.
- B · Présenter des alternatives au projet.
- C · Choisir la cible autorisée la plus rapidement disponible.
- D · Attendre par défaut et permettre un délestage configurable après un délai distinct de celui des pannes.

> pour D ok, mais attention qu'aucun projet de noeud n'est prévu pour le moment, le délestage pourrait juste permettre de demander à OpenAI d'etre interrogé à la place de Qwen4 par exemple.

Le périmètre actuel repose sur le Mac Studio seul. Aucun projet de nœuds distribués n’est prévu à ce stade. Le délestage peut simplement utiliser un fournisseur déjà configuré, par exemple OpenAI à la place de Qwen4 local.

**Conséquences** — Délestage désactivé par défaut. Hériter de la politique serveur avec exceptions locales. Exiger une alternative préautorisée, compatible et conforme aux contraintes de D72. Les seuils et coûts cités restent illustratifs.

**Décisions liées** — [D06](#d06), [D40](#d40), [D41](#d41), [D67](#d67), [D72](#d72) · [Critère E73](03-requirements.md#e73)

## D74

**Fixer la référence de facturation du délestage cloud dès l’entrée en file ?** — Oui, validé le 15 décembre 2026

> oui

Lorsque le délestage est activé, déterminer à l’admission la référence autorisée de la clé de l’alternative cloud selon D40. La file SQLite conserve la référence sans le secret. Un changement ultérieur de clé par défaut ne modifie pas cette sélection.

**Conséquences** — Avant tout envoi externe, revalider la référence, les permissions, la disponibilité, le budget et le plafond de coût applicable. Si le délestage est impossible, conserver la demande pour exécution locale jusqu’à son expiration, sans substituer une autre clé. Aucun changement de l’agent n’est requis. Les seuils cités restent illustratifs.

**Décisions liées** — [D40](#d40), [D41](#d41), [D42](#d42), [D73](#d73) · [Critère E74](03-requirements.md#e74)

## D75

**Comment arbitrer plusieurs délestages simultanés lorsque le budget est insuffisant ?** — Proposition validée le 15 décembre 2026

> je valide

Réutiliser les priorités de la file SQLite. Ne réserver aucun budget cloud pendant l’attente locale initiale. Au moment du délestage, vérifier le disponible et réserver le coût estimé de la première demande admissible dans une même transaction SQLite. Les demandes non financées conservent leur place dans la file locale.

**Conséquences** — Régulariser chaque réservation selon le coût réel ou appliquer D49 en cas d’incertitude. Les montants et priorités de l’exemple sont illustratifs.

**Décisions liées** — [D17](#d17), [D49](#d49), [D50](#d50), [D74](#d74) · [Critère E75](03-requirements.md#e75)

## D76

**Une demande moins prioritaire peut-elle être déléguée si la première dépasse le budget disponible ?** — Oui, validé le 15 décembre 2026

> oui au plus simple

Examiner les demandes dans l’ordre de priorité existant. Délester la première demande admissible dont le coût estimé ne dépasse pas le solde. Les autres conservent leur place et leur priorité dans la file locale. Aucun réglage supplémentaire.

**Décisions liées** — [D73](#d73), [D75](#d75) · [Critère E76](03-requirements.md#e76)

## D77

**Afficher systématiquement le motif de la décision de routage ?** — Oui, validé le 15 décembre 2026

> oui

Présenter le modèle demandé, la destination retenue et un motif court dans le tableau de bord, la CLI, l’API et l’historique de chaque demande. Aucun réglage supplémentaire.

**Décisions liées** — [D66](#d66), [D67](#d67), [D76](#d76) · [Critère E77](03-requirements.md#e77)

## D78

**Afficher une estimation dynamique du temps d’attente sur le Mac Studio ?** — Oui, validé le 15 décembre 2026

> oui

Afficher la position, le temps écoulé et une fourchette actualisée du temps restant avant exécution dans l’administration, la CLI et l’API, sans configuration supplémentaire. Afficher « Estimation indisponible » faute de données comparables.

**Conséquences** — Distinguer la prévision du délai de délestage. Les temps de l’exemple ne constituent pas des engagements de performance.

**Décisions liées** — [D17](#d17), [D73](#d73), [D77](#d77) · [Critère E78](03-requirements.md#e78)

## D79

**Comment gérer les exécutions simultanées sur le Mac Studio ?** — Option **D** validée le 15 décembre 2026

- A · Une seule inférence locale à la fois.
- B · Une file indépendante par fournisseur.
- C · Autoriser le parallélisme selon les ressources disponibles.
- D · Exécuter séquentiellement par défaut les tâches partageant les mêmes ressources. Autoriser le parallélisme pour les combinaisons qualifiées si les ressources disponibles le permettent.

> oui ok pour D

Le serveur gère le parallélisme sans réglage supplémentaire des projets. Les appels cloud indépendants peuvent continuer pendant les traitements locaux.

**Conséquences** — La mémoire unifiée disponible, la pression mémoire, les modèles chargés et les performances historiques peuvent éclairer la décision. Les combinaisons citées sont des exemples à qualifier sur le Mac Studio.

**Décisions liées** — [D17](#d17), [D73](#d73), [D78](#d78) · [Critère E79](03-requirements.md#e79)

## D80

**Intégrer la qualification du parallélisme à l’administration de CortexMux Server ?** — Oui, validé le 15 décembre 2026

> oui

L’administrateur sélectionne deux modèles et lance explicitement une comparaison des exécutions séquentielles et simultanées sur données synthétiques. Le rapport présente la durée totale, la mémoire maximale, la pression mémoire, les erreurs et le gain ou la perte de temps.

**Conséquences** — Afficher les états « Compatible », « Sous conditions », « Incompatible » et « Non testé ». Conserver dans SQLite les résultats et la décision de l’administrateur. Une recommandation favorable ne vaut pas autorisation. Les chiffres présentés étaient fictifs.

**Décisions liées** — [D79](#d79) · [Critère E80](03-requirements.md#e80)

## D81

**Suspendre automatiquement le parallélisme uniquement pour les combinaisons dont un modèle a changé ?** — Oui, validé le 15 décembre 2026

> oui

Conserver les caractéristiques exactes des modèles qualifiés. Lors d’un changement de version ou de quantification, signaler « À requalifier » en orange pour chaque combinaison concernée. Maintenir les exécutions séquentielles et les autorisations des autres combinaisons valides.

**Conséquences** — Conserver les rapports précédents dans l’historique. Aucun test automatique en production. La nouvelle qualification et l’autorisation suivent D80.

**Décisions liées** — [D79](#d79), [D80](#d80) · [Critère E81](03-requirements.md#e81)

## D82

**Intégrer les versions des moteurs d’inférence aux qualifications ?** — Oui, avec ajout du redémarrage administratif le 15 décembre 2026

> oui c'est une bonne idée de pouvoir faire redémarrer les service depuis l'interface du serveur cortexmux avec les droits admin bien entendu

Conserver la version des moteurs dans les rapports. Après une mise à jour, requalifier uniquement les combinaisons utilisant le moteur modifié. Conserver les rapports précédents et ne lancer aucun test automatiquement. Un redémarrage à configuration inchangée ou un changement d’affichage conserve les qualifications.

Permettre aux administrateurs de redémarrer les services depuis l’interface de CortexMux Server. Le traitement des demandes en cours suit [D83](#d83).

**Décisions liées** — [D15](#d15), [D80](#d80), [D81](#d81) · [Critère E82](03-requirements.md#e82)

## D83

**Attendre la fin des inférences actives avant de redémarrer un moteur occupé ?** — Oui, validé le 15 décembre 2026

> oui

Par défaut, placer le moteur en maintenance, suspendre les nouveaux départs vers lui et conserver les demandes en file SQLite. Attendre la fin des inférences actives avant de redémarrer. Vérifier la disponibilité, la version et les modèles, puis reprendre automatiquement les demandes après revalidation.

**Conséquences** — Si une inférence reste bloquée, alerter l’administrateur sans arrêt forcé automatique. Les services indépendants restent disponibles.

**Décisions liées** — [D41](#d41), [D48](#d48), [D82](#d82) · [Critère E83](03-requirements.md#e83)

## D84

**Comment réagir si un service ne revient pas après un redémarrage ?** — Proposition validée le 15 décembre 2026

> oui

Après un délai de récupération, effectuer une seule tentative automatique supplémentaire si le service est confirmé à l’arrêt. Pendant le démarrage ou si son état reste incertain, poursuivre les contrôles sans nouvelle commande de redémarrage. En cas d’échec persistant, maintenir la maintenance et alerter l’administrateur.

**Conséquences** — Préserver la file SQLite sous réserve des expirations et maintenir les autres services opérationnels. Afficher la date et l’heure de l’incident, le dernier état connu, le diagnostic, les journaux expurgés des secrets, le nombre de demandes concernées et l’action de redémarrage manuel réservée aux administrateurs.

**Décisions liées** — [D82](#d82), [D83](#d83) · [Critère E84](03-requirements.md#e84)

## D85

**Vérifier systématiquement l’activité réelle du moteur avant toute maintenance ?** — Oui, validé le 15 décembre 2026

> oui

Différer la maintenance pendant une inférence interne ou externe, un chargement de modèle ou une période d’incertitude sur l’état du moteur. Une file SQLite vide ne suffit pas à confirmer l’inactivité. Un modèle chargé mais inactif ne bloque pas la maintenance.

**Conséquences** — Afficher le voyant orange « Activité externe détectée — Redémarrage différé » en cas d’activité externe confirmée. Alerter l’administrateur si l’attente se prolonge. Reprendre automatiquement la procédure autorisée dès confirmation de l’inactivité, sans interruption forcée.

**Décisions liées** — [D83](#d83), [D84](#d84) · [Critère E85](03-requirements.md#e85)

## D86

**Gérer automatiquement les activités externes en fonctionnement normal et reprendre sans intervention administrative ?** — Oui, validé le 15 décembre 2026

> oui

Pendant une inférence ou un chargement externe, suspendre les nouveaux départs concernés. Conserver les demandes et leurs priorités dans SQLite sous réserve de leur expiration. Maintenir les services indépendants et reprendre automatiquement dès confirmation de l’inactivité.

**Conséquences** — Afficher la durée de l’activité, le modèle si identifiable, le nombre de demandes en attente et l’état de la reprise. Alerter l’administrateur si l’activité se prolonge. La détection seule ne déclenche aucun appel cloud. Les règles de délestage déjà autorisées restent applicables.

**Décisions liées** — [D73](#d73), [D85](#d85) · [Critère E86](03-requirements.md#e86)

## D87

**Confirmer deux fois l’inactivité avant la reprise de la file ou une maintenance ?** — Oui, validé le 15 décembre 2026

> oui

Exiger deux contrôles consécutifs du moteur confirmant l’absence d’inférence et de chargement, séparés par un court délai. Toute nouvelle activité ou indisponibilité des statistiques remet le compteur à zéro.

**Conséquences** — Appliquer la même règle à tous les projets du serveur. Déterminer le délai entre contrôles lors de la qualification du Mac Studio.

**Décisions liées** — [D85](#d85), [D86](#d86) · [Critère E87](03-requirements.md#e87)

## D88

**Qui gère l’inactivité des modèles et la mémoire oMLX ?** — Validé avec précision le 16 décembre 2026

> oui c est dans omlx qu'on va gerer le idle des modeles et memoire d'ailleurs il faut mettre les requêtes en attente si omlx veut pas décharger un modele pour le moment je sais pas encore le pouvoir que peut avoir correxmux sur omlx

oMLX gère les délais d’inactivité, le déchargement des modèles et la mémoire. Si oMLX conserve un modèle et que la capacité manque, CortexMux maintient les demandes concernées en attente. Aucun déchargement forcé. Une éventuelle commande de déchargement reste à qualifier avant toute décision d’activation.

**Décisions liées** — [D48](#d48), [D72](#d72), [D87](#d87) · [Critère E88](03-requirements.md#e88)

## D89

**Comment réessayer après un refus mémoire explicite avant exécution sans mesure fiable de mémoire disponible ?** — B + D validées le 18 décembre 2026, D sous réserve des capacités d’oMLX.

> oui je valide B + D si oMLX le permet avec les intervalles configurables dans l’administration. On passe à la question suivante.

A proposait un intervalle fixe, B des délais progressifs, C une intervention manuelle et D une réévaluation sur changement d’état avec un contrôle périodique de secours.

Conserver la demande en file jusqu’à son échéance et espacer les tentatives autorisées. Les intervalles sont configurables dans l’administration. La séquence proposée de 10, 30, 60 puis 120 secondes illustre la progression. Si oMLX signale de manière fiable un changement susceptible de libérer de la mémoire, réévaluer la demande plus tôt. Le calendrier reste actif en l’absence de signal exploitable.

Afficher le motif et la prochaine tentative prévue. Respecter les priorités, les échéances et les restrictions de rejeu. Ne jamais relancer automatiquement une inférence commencée ou au résultat incertain.

**Décisions liées** — [D87](#d87), [D88](#d88) · [Critère E89](03-requirements.md#e89)

## D90

**Quel délai appliquer après un nouveau refus mémoire explicite avant exécution lors d’une tentative anticipée ?** — Option C validée le 18 décembre 2026

> oui je valide l’option C. On passe à la question suivante.

A revenait au délai minimal, B conservait le temps restant, C passait au palier suivant et D recommençait le palier courant.

Si un signal fiable d’oMLX déclenche une tentative anticipée et que celle-ci reçoit un nouveau refus mémoire explicite avant exécution, calculer le prochain contrôle à partir de ce refus avec le délai du palier suivant. Un signal sans tentative laisse le calendrier inchangé. Le dernier palier fait ensuite l’objet de [D91](#d91).

**Décision liée** — [D89](#d89) · [Critère E90](03-requirements.md#e90)

## D91

**Que faire après un nouveau refus mémoire explicite avant exécution au dernier palier ?** — Option A validée le 18 décembre 2026

> oui je valide l’option A. On passe à la question suivante.

A maintenait le dernier intervalle, B augmentait encore les délais, C attendait uniquement un signal d’oMLX et D plaçait la demande en erreur avec alerte administrative.

Après chaque nouveau refus admissible au dernier palier, réutiliser le dernier intervalle configuré à compter du refus. Un signal fiable d’oMLX peut toujours avancer la réévaluation. Conserver l’échéance initiale et interdire toute tentative dès qu’elle est atteinte. Les 120 secondes de l’exemple restent configurables.

**Décisions liées** — [D89](#d89), [D90](#d90) · [Critère E91](03-requirements.md#e91)

## D92

**Comment limiter les tentatives anticipées pour une même demande lorsque les signaux oMLX se succèdent ?** — Option B validée le 18 décembre 2026

> oui je valide l’option B. On passe à la question suivante.

A proposait une tentative par signal, B le premier intervalle configuré comme délai minimal, C un réglage indépendant et D une seule tentative anticipée par palier.

Après chaque refus mémoire explicite avant exécution, appliquer à la demande un délai minimal égal au premier intervalle configuré. Regrouper les signaux fiables reçus pendant ce délai en une seule réévaluation à son terme. Les signaux successifs ne repoussent ni ce terme ni le contrôle périodique. Sans tentative, le palier reste inchangé.

**Décisions liées** — [D89](#d89), [D90](#d90), [D91](#d91) · [Critère E92](03-requirements.md#e92)

## D93

**Comment départager plusieurs demandes après un même signal oMLX si la mémoire disponible reste inconnue ?** — Option B validée le 18 décembre 2026

> oui je valide l’option B. On passe à la question suivante.

A proposait un départ simultané, B des admissions successives par priorité, C la préférence aux besoins mémoire les plus faibles et D une limite configurable de tentatives simultanées.

Présenter d’abord la demande admissible la plus prioritaire. Attendre la confirmation de son admission ou son refus avant de réévaluer les suivantes. Dès que l’admission est confirmée, les règles de parallélisme peuvent autoriser une autre exécution avant la fin de la première. Les demandes sans tentative conservent leur priorité et leur calendrier.

**Décisions liées** — [D79](#d79), [D89](#d89), [D92](#d92) · [Critère E93](03-requirements.md#e93)

## D94

**Si oMLX ne confirme pas séparément l’admission, quand peut-on présenter la demande suivante après un même signal mémoire ?** — Option B validée le 24 décembre 2026

> oui je valide l’option B. On passe à la question suivante.

A proposait d’attendre systématiquement la fin. B accepte une preuve fiable de démarrage liée à la tentative.

Réévaluer la file dès qu’oMLX confirme explicitement le démarrage ou qu’un premier fragment SSE de contenu produit par le moteur est vérifié et corrélé à la tentative. Faute de preuve, attendre la réponse finale ou un refus explicite. Une coupure ambiguë laisse le résultat incertain et interdit tout rejeu automatique.

**Conséquences** — Conserver le bail actif. Revérifier les droits, la priorité, la capacité et la qualification du parallélisme avant un autre départ. Une entrée SQLite, HTTP 200, le rôle assistant, une pulsation SSE, un délai ou l’activité globale ne suffisent pas.

**Décisions liées** — [D79](#d79), [D86](#d86), [D93](#d93) · [Critère E94](03-requirements.md#e94)

## D95

**Combien de niveaux de priorité CM04 doit-il distinguer pour départager les demandes admissibles ?** — Option B validée le 24 décembre 2026

> oui je valide l’option B. On passe à la question suivante.

A conservait trois rangs. C regroupait cinq catégories en trois rangs. B retient cinq rangs distincts.

| Rang | Usage |
|---|---|
| P0 | Urgence expressément autorisée |
| P1 | Conversation humaine ou développement interactif |
| P2 | Agent interactif |
| P3 | Tâche planifiée |
| P4 | Traitement différé |

**Conséquences** — Conserver les anciens libellés, avec traduction côté serveur définie en [D96](#d96). Appliquer les plafonds administrés par projet, application et agent. Maintenir équité et vieillissement sans interrompre une inférence active. Les seuils et poids restent ouverts.

**Décisions liées** — [D05](#d05), [D17](#d17), [D18](#d18) · [Critère E95](03-requirements.md#e95)

## D96

**Comment traduire les anciennes priorités pour les clients existants ?** — Option B validée le 24 décembre 2026

> oui je valide l’option B. On passe à la question suivante.

A appliquait une correspondance fixe. C réservait P1 au nouveau format. B adapte la conversion au profil vérifié par CM03.

| Ancien libellé | Rang avant application des plafonds |
|---|---|
| Interactive | P1 pour un usage humain identifié, P2 sinon |
| Normale | P3 pour une tâche planifiée identifiée, P2 sinon |
| Arrière-plan | P4 dans tous les cas |

**Conséquences** — Convertir côté serveur sans modification obligatoire des clients. Appliquer les plafonds hérités. Aucune conversion automatique vers P0. Un nom déclaré ou le contenu de la demande ne prouve aucun droit.

**Décisions liées** — [D17](#d17), [D95](#d95) · [Critère E96](03-requirements.md#e96)

## D97

**Comment éviter qu’une demande admissible attende indéfiniment sous charge continue ?** — Option B validée le 24 décembre 2026

> oui je valide l’option B. On passe à la question suivante.

A proposait un intervalle commun, B des intervalles par rang et C des départs réservés. L’administration règle séparément les délais P4 → P3, P3 → P2 et P2 → P1. Les exemples de 5, 3 et 1 minutes restent à qualifier.

**Conséquences** — Respecter les plafonds et les contrôles d’admission, sans promotion automatique à P0 ni interruption d’une inférence. Afficher dans CM09 le rang initial, le rang effectif et le temps d’attente. La promotion seule ne garantit pas la progression au plafond.

**Décisions liées** — [D05](#d05), [D17](#d17), [D95](#d95), [D96](#d96) · [Critère E97](03-requirements.md#e97)

## D98

**Comment faire progresser une demande au plafond de priorité si des demandes plus prioritaires arrivent en continu ?** — Option B validée le 24 décembre 2026

> oui je valide l’option B. On passe à la question suivante.

A limitait l’ancienneté aux égalités de rang. C réservait un départ périodique. B réserve le prochain départ admissible hors P0 à la plus ancienne demande ayant atteint le seuil d’attente au plafond. L’administration règle ce seuil. Dix minutes reste un exemple.

**Conséquences** — Afficher la protection dans CM09. Préserver le rang, les droits, les garanties entre projets et les contrôles de capacité. Ne pas interrompre une inférence. Une urgence P0 ou un blocage mémoire peut retarder le départ. Voir [D99](#d99) pour le décompte.

**Décisions liées** — [D17](#d17), [D88](#d88), [D93](#d93), [D97](#d97) · [Critère E98](03-requirements.md#e98)

## D99

**Le temps passé au plafond en attente de mémoire oMLX doit-il compter pour la protection D98 ?** — Option A validée le 24 décembre 2026

> oui je valide l’option A. On passe à la question suivante.

A inclut toute l’attente mémoire au plafond. B suspendait le compteur et C limitait le crédit. Sur dix minutes au plafond dont huit en attente mémoire, les dix minutes comptent. Cet exemple ne fixe aucun seuil.

**Conséquences** — La protection peut s’activer pendant le blocage. Les autres demandes admissibles continuent à passer. Respecter les délais de nouvelle tentative et vérifier la capacité et les droits avant tout départ.

**Décisions liées** — [D89](#d89), [D92](#d92), [D98](#d98) · [Critère E99](03-requirements.md#e99)

## D100

**À priorité égale, quelle mesure de consommation récente privilégier pour répartir la capacité du Studio entre projets ?** — Option B validée le 24 décembre 2026

> oui je valide l’option B. On passe à la question suivante.

A comptait les requêtes et C pondérait les tokens. B retient le temps réel d’occupation du moteur attribuable à chaque projet, hors file et attente mémoire avant exécution. À poids et conditions égaux, favoriser le projet ayant le moins mobilisé le moteur.

**Conséquences** — Préserver les poids, les garanties minimales et les départs protégés. La période de mesure est précisée en [D101](#d101). Le partage des durées simultanées suit [D102](#d102).

**Décisions liées** — [D17](#d17), [D79](#d79), [D98](#d98), [D99](#d99) · [Critère E100](03-requirements.md#e100)

## D101

**Sur quelle période comparer le temps moteur consommé par les projets ?** — Option B validée le 24 décembre 2026

> oui je valide l’option B. On passe à la question suivante.

A fixait la période à cinq minutes. C réduisait progressivement le poids des secondes anciennes. B retient une fenêtre glissante configurable dans l’administration, commune aux projets qui partagent le même moteur. La valeur initiale de 15 minutes reste à qualifier sur le Studio.

**Conséquences** — Comparer les projets au même instant en comptant uniquement la portion de chaque exécution comprise dans la fenêtre. L’affichage des parts par projet dans CM09 reste une suggestion.

**Décisions liées** — [D17](#d17), [D100](#d100) · [Critère E101](03-requirements.md#e101)

## D102

**Comment répartir le temps d’un même moteur entre les projets lors d’exécutions simultanées qualifiées selon D79 ?** — Option B validée le 24 décembre 2026

> oui je valide l’option B. On passe à la question suivante.

A comptait chaque durée intégralement. C utilisait la charge individuelle mesurée. B partage chaque intervalle à parts égales entre les inférences actives sur le moteur, puis additionne les parts par projet.

**Conséquences** — Une seconde occupée représente au total une seconde attribuée. Cette estimation conserve le fonctionnement séquentiel par défaut. Une évolution vers C nécessiterait une nouvelle décision.

**Décisions liées** — [D79](#d79), [D100](#d100), [D101](#d101) · [Critère E102](03-requirements.md#e102)

## D103

**À priorité égale, quand favoriser une demande dont le modèle est déjà chargé ?** — Option B validée le 24 décembre 2026

> oui je valide l’option B. On passe à la question suivante.

A exigeait une égalité stricte de consommation. C privilégiait les lots même en cas d’écart important. B autorise une préférence pour le modèle chargé dans une marge configurable sur la consommation pondérée. Au-delà, suivre l’ordre d’équité. Voir [D105](#d105) pour les premiers essais.

**Conséquences** — Préserver les urgences, les garanties minimales, les départs protégés et les limites de lot. Sans information fiable sur le modèle chargé, conserver l’ordre d’équité. La formule est précisée en [D104](#d104).

**Décisions liées** — [D05](#d05), [D98](#d98), [D100](#d100) · [Critère E103](03-requirements.md#e103)

## D104

**Comment calculer la marge de tolérance ?** — Option B validée le 25 décembre 2026

> je valide B à la question

A appliquait un pourcentage sans plafond. C accordait une durée fixe même aux projets sans consommation. B retient un pourcentage plafonné. L’administration permet de régler séparément le pourcentage et le plafond en secondes pondérées.

**Conséquences** — Pour la consommation pondérée R du projet qui passerait en premier selon l’équité, la marge vaut `min(R × pourcentage / 100, plafond)`. Si R vaut zéro, seule une égalité est admise. Les garanties de D103 restent prioritaires. Les valeurs de 15 % et 30 s restent à qualifier.

**Décisions liées** — [D103](#d103) · [Critère E104](03-requirements.md#e104)

## D105

**Quels réglages tester en premier pour la marge plafonnée ?** — Option B validée le 25 décembre 2026

> Je valide l’option B. On passe à la question suivante.

Pour les premiers essais sur le Mac Studio, retenir 15 % avec un plafond de 30 secondes pondérées. A proposait 10 % et 15 s, C proposait 20 % et 45 s.

**Conséquences** — Comparer les temps d’attente par projet et les changements de modèle à charge identique avant de fixer les valeurs par défaut. Les deux paramètres restent modifiables dans l’administration.

**Décisions liées** — [D104](#d104) · [Critère E105](03-requirements.md#e105)

## D106

**À quel niveau régler la marge dans l’administration ?** — Option B validée le 25 décembre 2026

> Je valide l’option B. On passe à la question suivante.

Le serveur définit un pourcentage et un plafond communs. L’administration permet une dérogation facultative par ressource physique. A imposait les mêmes valeurs partout. C exigeait un réglage pour chaque ressource.

**Conséquences** — Sans dérogation, la ressource suit les réglages du serveur. Tous les projets en concurrence sur une même ressource suivent les mêmes paramètres et conservent les garanties de D103. [D107](#d107) précise la portée de chaque dérogation.

**Décisions liées** — [D104](#d104), [D105](#d105) · [Critère E106](03-requirements.md#e106)

## D107

**Une ressource peut-elle déroger à un seul des deux paramètres de la marge ?** — Option B validée le 25 décembre 2026

> Je valide l’option B. On passe à la question suivante.

A imposait de fixer les deux valeurs ensemble. B permet de personnaliser indépendamment le pourcentage et le plafond. Chaque paramètre sans dérogation suit la valeur globale du serveur.

**Conséquences** — L’administration affiche pour chaque paramètre sa valeur effective et son origine, globale ou propre à la ressource. Retirer une dérogation rétablit la valeur globale courante du seul paramètre concerné.

**Décisions liées** — [D106](#d106) · [Critère E107](03-requirements.md#e107)

## D108

**Quand appliquer une modification de la marge de tolérance ?** — Option B validée le 25 décembre 2026

> Je valide l’option B. On passe à la question suivante.

A conservait pour chaque demande les réglages de son arrivée. Avec B, dès la prochaine admission, CM04 applique les réglages effectifs de la ressource à toutes les demandes en attente, quelle que soit leur date d’arrivée.

**Conséquences** — Une modification globale ou locale ne réinitialise pas l’ancienneté des demandes et n’interrompt aucune inférence en cours. Les garanties de D103 restent prioritaires.

**Décisions liées** — [D103](#d103), [D107](#d107) · [Critère E108](03-requirements.md#e108)

## D109

**Comment limiter un lot de demandes successives favorisées parce que leur modèle est déjà chargé ?** — Option B validée le 25 décembre 2026

> Je valide l’option B. On passe à la question suivante.

A limitait uniquement le nombre de demandes et C uniquement le temps moteur cumulé. B combine ces deux seuils configurables dans l’administration. Dès que l’un des deux est atteint, CM04 suspend la préférence à la prochaine sélection.

**Conséquences** — L’inférence en cours se termine normalement. L’ordre d’équité peut désigner le même modèle. [D110](#d110) fixe les seuils des premiers essais.

**Décisions liées** — [D100](#d100), [D103](#d103) · [Critère E109](03-requirements.md#e109)

## D110

**Quels seuils de lot tester en premier sur le Mac Studio ?** — Option B validée le 25 décembre 2026

> Je valide l’option B. On passe à la question suivante.

Retenir 5 demandes consécutives favorisées pour le même modèle ou 120 secondes de temps moteur cumulé, au premier seuil atteint. A proposait 3 demandes ou 60 s et C proposait 10 demandes ou 180 s.

**Conséquences** — Les deux seuils restent configurables dans l’administration. Comparer les temps d’attente par projet et les changements de modèle avant de fixer les valeurs de production.

**Décisions liées** — [D109](#d109) · [Critère E110](03-requirements.md#e110)

## D111

**Après la fin d’un lot, quand réautoriser la préférence pour le modèle chargé ?** — Option B validée le 25 décembre 2026

> Je valide l’option B. On passe à la question suivante.

A autorisait la reprise après une seule admission selon l’ordre d’équité. Avec B, dès qu’un seuil de D109 est atteint, la préférence reste suspendue jusqu’à l’admission de l’une des demandes écartées par cette préférence pendant le lot. Si aucune ne reste admissible, une seule sélection sans préférence suffit.

**Conséquences** — L’ordre d’équité continue de respecter les priorités et les départs protégés. Aucun changement de modèle n’est imposé. La préférence redevient possible à la sélection suivante, sous réserve de D103. [D112](#d112) définit les demandes écartées.

**Décisions liées** — [D103](#d103), [D109](#d109) · [Critère E111](03-requirements.md#e111)

## D112

**À chaque admission favorisant le modèle chargé, quelles demandes compter comme écartées pour D111 ?** — Option A validée le 25 décembre 2026

> Je valide l’option A. On passe à la question suivante.

Pour chaque admission, retenir uniquement la demande qui aurait obtenu la place selon l’ordre d’équité sans préférence. B aurait retenu toutes les demandes dépassées. Si la préférence ne change pas le choix, aucune demande n’est écartée.

**Conséquences** — Si C passe devant A et B classées dans cet ordre, seule A est écartée à cette sélection. B peut aussi être retenue si elle perd elle-même une autre admission pendant le lot.

**Décisions liées** — [D103](#d103), [D111](#d111) · [Critère E112](03-requirements.md#e112)

## D113

**Faut-il limiter les reports d’une même demande pendant un lot ?** — Option B validée le 25 décembre 2026

> Je valide l’option B. On passe à la question suivante.

A conservait uniquement les limites collectives. B ajoute un plafond configurable par demande et par lot. Chaque fois que la préférence écarte une demande au sens de D112, cette demande cumule un report.

**Conséquences** — Une fois le plafond atteint, la préférence ne peut plus écarter cette demande lorsqu’elle revient en tête pendant le même lot. Les urgences, les départs protégés et les limites collectives restent applicables. [D114](#d114) fixe la valeur à tester.

**Décisions liées** — [D109](#d109), [D112](#d112) · [Critère E113](03-requirements.md#e113)

## D114

**Quel plafond de reports par demande et par lot tester en premier sur le Mac Studio ?** — Option B validée le 25 décembre 2026

> Je valide l’option B. On passe à la question suivante.

Retenir deux reports par demande et par lot pour les premiers essais. A proposait un report et C en proposait trois. Après deux reports, la préférence pour le modèle chargé ne peut plus écarter cette demande lorsqu’elle revient en tête dans le même lot.

**Conséquences** — Ce plafond reste configurable dans l’administration. Le tester avec les limites collectives de D110 avant de fixer les valeurs de production.

**Décisions liées** — [D110](#d110), [D113](#d113) · [Critère E114](03-requirements.md#e114)

## D115

**Les trois limites de lot doivent-elles pouvoir varier selon la ressource physique ?** — Option B validée le 25 décembre 2026

> ok pour b

A imposait les trois valeurs du serveur à toutes les ressources. B permet à chaque ressource physique de déroger séparément au nombre de demandes consécutives, au temps moteur cumulé et au plafond de reports par demande et par lot.

**Conséquences** — Chaque limite sans dérogation suit la valeur globale du serveur. Tous les projets en concurrence sur une même ressource partagent les mêmes limites. [D116](#d116) précise la prise d’effet en cours de lot.

**Décisions liées** — [D107](#d107), [D109](#d109), [D113](#d113) · [Critère E115](03-requirements.md#e115)

## D116

**Quand appliquer une modification des limites à un lot en cours ?** — Option B validée le 25 décembre 2026

> Je valide l’option B. On passe à la question suivante.

A conservait les anciennes limites jusqu’au lot suivant. B applique les trois limites effectives dès la prochaine admission, sans remettre à zéro le nombre de demandes, le temps moteur cumulé ni les reports individuels.

**Conséquences** — Une modification ne coupe aucune inférence en cours. Un seuil collectif atteint ou dépassé suspend la préférence selon D109. Le plafond de reports protège uniquement la demande concernée selon D113. Relever une limite ne lève pas une suspension déjà engagée selon D111.

**Décisions liées** — [D111](#d111), [D113](#d113), [D115](#d115) · [Critère E116](03-requirements.md#e116)

## D117

**Faut-il prévoir une réserve de mémoire pour macOS et les autres services avant une inférence parallèle sur le Mac Studio ?** — Option B validée le 25 décembre 2026

> Je valide l’option B. On passe à la question suivante.

A conservait les contrôles existants. B ajoute une réserve configurable dans l’administration. Avant un départ en parallèle, CortexMux vérifie que la mémoire disponible estimée après le lancement reste au moins égale à cette réserve.

**Conséquences** — Si la réserve est insuffisante ou si les mesures ne permettent pas de la vérifier, conserver une exécution séquentielle sans interrompre le travail actif. Ce contrôle complète la qualification et les contrôles de capacité. oMLX conserve la gestion mémoire des modèles. [D118](#d118) définit le calcul du seuil.

**Décisions liées** — [D79](#d79), [D80](#d80), [D88](#d88) · [Critère E117](03-requirements.md#e117)

## D118

**Comment calculer la réserve de mémoire du Mac Studio ?** — Option C validée le 25 décembre 2026

> Je valide l’option C. On passe à la question suivante. possible que 8 soit un paramètre

A proposait une quantité fixe et B un pourcentage seul. C retient la plus grande des deux valeurs. L’administration permet de modifier indépendamment le plancher en Gio et le pourcentage de mémoire unifiée totale.

**Conséquences** — La réserve en Gio vaut `max(plancher en Gio, mémoire totale en Gio × pourcentage / 100)`. [D119](#d119) fixe les réglages des premiers essais.

**Décisions liées** — [D117](#d117) · [Critère E118](03-requirements.md#e118)

## D119

**Quels réglages de réserve tester en premier sur le Mac Studio ?** — Option B validée le 25 décembre 2026

À 10 % de la mémoire unifiée totale, retenir un plancher de 8 Gio pour les essais. A et C proposaient respectivement 4 et 12 Gio. Les deux paramètres restent configurables indépendamment.

**Conséquences** — Sur le Studio de 64 Gio, la réserve CortexMux vaut 8 Gio. Cette décision ne modifie aucun réglage d’oMLX et ne qualifie aucune combinaison pour le parallélisme.

**Décisions liées** — [D118](#d118) · [Critère E119](03-requirements.md#e119)

## D120

**Comment coordonner la réserve CortexMux avec les protections mémoire d’oMLX ?** — Option B validée le 25 décembre 2026

> ok pour B

A laissait oMLX contrôler seul son plafond à réception. Avec B, avant un départ parallèle impliquant oMLX, CortexMux vérifie à la fois la réserve système de D117 et le respect du plafond effectif du moteur par la charge prévue. Les réserves ne s’additionnent pas.

**Conséquences** — Si une contrainte échoue ou ne peut pas être vérifiée de façon fiable, conserver le mode séquentiel. Les qualifications, les limites de concurrence et les protections internes d’oMLX restent applicables. Le [relevé du Studio](06-inference-partagee.md#relevé-omlx-du-25-décembre-2026) ne fournit pas un plafond instantané.

**Décisions liées** — [D79](#d79), [D88](#d88), [D117](#d117) · [Critère E120](03-requirements.md#e120)

## D121

**Quand actualiser les mesures mémoire d’oMLX avant un départ parallèle ?** — Option B validée le 25 décembre 2026

> Je valide l’option B. On passe à la question suivante.

A prévoyait une interrogation systématique. B permet de réutiliser une mesure fiable pendant une durée maximale configurable. Invalider la mesure dès l’expiration du délai ou dès qu’un changement connu affecte la mémoire, notamment un chargement ou déchargement de modèle, une admission ou un refus mémoire.

**Conséquences** — Obtenir une nouvelle mesure avant toute décision de parallélisme qui en dépend. Une réponse récente ne prouve pas à elle seule que la mesure est récente. Si sa fraîcheur reste incertaine, conserver le mode séquentiel. [D122](#d122) fixe la durée à tester.

**Décisions liées** — [D120](#d120) · [Critère E121](03-requirements.md#e121)

## D122

**Quelle durée maximale de validité des mesures mémoire d’oMLX tester en premier sur le Mac Studio ?** — Option B validée le 25 décembre 2026

> ok pour B

Retenir une seconde pour les premiers essais. A proposait 250 ms et C proposait deux secondes. La durée reste configurable dans l’administration. Une mesure expire dès que son âge atteint une seconde, sauf invalidation antérieure selon D121.

**Conséquences** — Cette durée limite la réutilisation des mesures. La cadence réelle de mise à jour par oMLX reste à qualifier avant de fixer la valeur de production.

**Décisions liées** — [D120](#d120), [D121](#d121) · [Critère E122](03-requirements.md#e122)

## D123

**Quand demander une nouvelle mesure à oMLX après expiration ou invalidation ?** — Option A validée le 25 décembre 2026

> Je valide l’option A. On passe à la question suivante.

CM04 attend qu’une décision de parallélisme exige une mesure valide avant de consulter oMLX. B aurait anticipé la lecture dès l’invalidation en présence d’une demande potentiellement admissible.

**Conséquences** — L’expiration seule ne déclenche aucune interrogation. Si les autres contrôles excluent déjà le parallélisme, aucune lecture supplémentaire n’est nécessaire pour cette décision. Conserver le mode séquentiel si la fraîcheur reste incertaine.

**Décisions liées** — [D120](#d120), [D121](#d121), [D122](#d122) · [Critère E123](03-requirements.md#e123)

## D124

**Quel périmètre retenir pour la prochaine étape de développement ?** — Option A validée le 25 décembre 2026

> oui on commence comme A

Commencer CM03 en environnement isolé avec deux clients simulés, le refus des accès croisés et la révocation. Traiter les arbitrages au fil des lots. Poursuivre la qualification CM01–02 avant l’intégration de CM04. Aucun déploiement ni changement sur le Studio.

**Suivi** — [Critères CM03](07-cm03-identites.md#critères-de-sortie-cm03) · [Bilan](bilan-1.5.md)
