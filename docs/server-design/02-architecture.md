# Architecture cible

[Accueil](README.md) · Synthèse des décisions D01 à D124 · 25 décembre 2026

## Point de départ

Le [serveur actuel](../server.md) utilise le contrat v2, un jeton partagé et des reçus en mémoire. La [file SQLite](../inference-queue.md) coordonne les modèles locaux et [MFLUX](../mflux.md). Le [connecteur Grok](../grok.md) existe dans la bibliothèque. Son introduction sur le serveur multi-utilisateur reste à concevoir.

**Périmètre actuel — D73.** Le Mac Studio héberge le serveur, la file locale et les moteurs locaux. Il peut contacter un fournisseur externe autorisé. Les modes distribués de D06 restent une évolution éventuelle sans chantier de nœuds prévu.

## Modes et frontières de confiance — D01, D06 à D12

```mermaid
flowchart TD
    P[Projet appelant] --> C[SDK ou CLI]
    C -->|Autonome ou hybride| F[Fournisseur direct ou moteur local]
    C -->|Client ou hybride| R[Registre de serveurs]
    R --> A[Serveur A · Mac Studio]
    A --> I[Identités, politiques et audit]
    I --> L[File SQLite locale]
    L --> S[oMLX et MFLUX sur le Studio]
    I --> E[Route cloud autorisée et coffre]
```

| Mode | Responsabilité |
|---|---|
| Standalone | Un projet peut appeler directement OpenAI sans serveur, base ou moteur local. |
| Client | Utiliser un ou plusieurs serveurs indépendants. |
| Hybrid | Combiner routes locales, directes et centrales explicitement autorisées. |
| Node (évolution éventuelle) | Exécuter les travaux attribués par son coordinateur. |
| Server | Coordonner sans exécuter localement. |
| Server + Node | Cumuler les deux fonctions sur le Mac Studio initial. |

Chaque serveur possède sa propre autorité. Les accès directs relèvent du projet. Les déclarations de consommation remontées par le client doivent être distinguées des appels observés par le serveur. Le SDK reste léger, les extensions facultatives et les outils indépendants.

Une interface physique (Thunderbolt Bridge, Ethernet, Wi-Fi), un réseau virtuel (Tailscale, WireGuard) et une sécurisation de transport (SSH, TLS) peuvent se combiner. Déclarer les chemins autorisés et leur état. Vérifier la destination et la confidentialité avant de comparer les performances. Une machine découverte doit être enrôlée et approuvée séparément.

## CM03 et services facultatifs

La [répartition des responsabilités](07-cm03-identites.md#frontières-de-confiance) distingue session, autorisation métier et autorisation d’inférence. Le serveur authentifie les clients techniques sans exiger une personne. Quand la route exige une session, son absence ou l’indisponibilité du contrôle entraîne un refus. Le service métier prépare le contexte autorisé avant routage. CortexMemory reste facultatif et le routeur ne recherche aucun souvenir.

Le [parcours CM03](07-cm03-identites.md#parcours-proposé) prévoit une nouvelle vérification après attente et avant restitution. Le flux SSE de développement authentifie actuellement le client à l’entrée. Le contrôle continu des droits individuels reste à réaliser.

## Identités et périmètres — D02 à D04, D13 à D16, D19 et D22

Une personne dispose d’une identité par serveur, d’un espace personnel et de plusieurs adhésions possibles. La création d’un compte, la création d’une organisation et l’allocation de ressources sont trois décisions différentes.

```text
Serveur
├── Espace personnel → projet simple
└── Organisation
    └── Espace de travail facultatif
        └── Projet
            └── Sous-projet facultatif
```

Les équipes mixtes traversent les projets autorisés. Les appartenances multiples ne fusionnent pas les droits de projets distincts. Un agent déclaré doit correspondre à un principal ou à une délégation vérifiée. Un initiateur humain ne se déduit jamais d’un simple champ libre.

| Mode D22 | Application |
|---|---|
| Hérité | Reprendre les paramètres transmissibles du parent. |
| Personnalisé | Définir des valeurs locales dans les bornes imposées par les parents. |
| Isolé | Attribuer explicitement les accès et ressources propres. Les interdictions et limites obligatoires restent applicables. |

L’héritage couvre notamment équipes, membres, budgets, centres de coûts, modèles, routes, quotas, priorités, confidentialité, conservation et environnements. Aucun de ces modes ne transmet automatiquement une clé ou son droit d’usage. Une interdiction explicite prévaut. La profondeur maximale des sous-projets reste à fixer.

## Environnements — D23

Un projet peut commencer avec un seul environnement. Des environnements nommés peuvent ensuite reprendre un modèle de politiques dans les limites imposées par le projet. Chaque environnement délimite les accès, les routes, les modèles IA, les autorisations de clés, les priorités, les budgets et l’audit. La production peut renforcer ces règles. Créer un environnement depuis un modèle ne transfère aucun secret ni droit d’usage.

## Versions et identités des agents — D24

L’audit associe chaque exécution à l’agent logique, à son identité d’exécution, à son environnement et à sa version. Lors du passage en production, CortexMux applique la politique d’approbation de la cible et trace le changement de version. Les permissions et les clés restent liées à leur environnement. Chaque identité peut être suspendue séparément. Le projet applicatif gère le code de l’agent.

## Suspension d’une identité d’exécution — D25

Les deux modes bloquent les nouvelles demandes et tout nouveau départ de la file pour cette identité uniquement. La pause conserve les demandes en attente et laisse finir les appels actifs. À la reprise, chaque demande gelée repasse les contrôles d’admission avant exécution.

L’arrêt d’urgence annule les demandes en attente et tente d’interrompre les appels actifs lorsque le fournisseur le permet. L’audit distingue la tentative d’interruption de son résultat. Un résultat incertain interdit toute relance automatique. La réactivation explicite ne remet aucune demande annulée en file. Les deux modes préservent l’historique et la trace des opérations.

## Propagation aux missions déléguées — D26

Pour chaque branche, vérifier la chaîne de délégation. Si les droits dépendent directement ou indirectement de l’identité suspendue, appliquer le mode de D25 aux travaux concernés. Si les droits restent valides indépendamment, vérifier les résultats requis. Une tâche dont un résultat nécessaire est bloqué attend. Les tâches autonomes prêtes continuent, y compris les autres missions du même agent. Consigner dans l’audit la décision et son motif pour chaque branche.

## Résultats définitivement indisponibles — D27 et D28

Sans configuration, toute contribution est obligatoire. En mode personnalisé, le projet déclare uniquement les exceptions. Toutes les autres contributions restent obligatoires.

Après annulation définitive, si un résultat obligatoire manque, CortexMux bloque la tâche concernée et en informe le projet. Si seules des contributions facultatives manquent, une sortie partielle exige l’autorisation du projet et indique les contributions absentes et leurs motifs. Les branches indépendantes continuent. Le projet évalue si la sortie est exploitable.

## Propriété des agents — D29

Le projet est propriétaire de l’agent par défaut. L’audit conserve l’identité du créateur après son départ. Retirer au créateur ses accès au projet et révoquer ses délégations personnelles dans ce périmètre. Réévaluer les droits de chaque branche selon D26 et suspendre les travaux qui perdent une autorisation nécessaire. L’agent conserve les droits accordés par le projet. Le budget du projet reste inchangé.

## Configuration autonome et catalogue facultatif — D30

Un projet gère directement ses paramètres via CortexMux sans intervention de l’administrateur du serveur. CortexMux vérifie les droits et les limites du projet à chaque modification. Les règles de délégation et les éventuelles approbations de mise en production restent applicables.

Par défaut, la configuration reste propre au projet. Un projet peut publier un modèle de configuration versionné pour les projets autorisés. Chaque projet utilisateur choisit sa version, ses mises à jour et ses réglages locaux. Ses identités par environnement, ses clés, ses droits, son budget et son historique restent séparés. Une modification locale ne se propage ni au catalogue ni aux autres projets.

## Délégation par clé projet — D31

À la création de la clé projet CortexMux, l’administrateur détermine quelles opérations elle autorise. Distinguer cette clé d’accès à CortexMux des clés des fournisseurs IA. Le responsable du projet peut gérer seul les réglages ou déléguer à des membres et à l’application par groupe de paramètres et par environnement.

Pour les opérations effectuées avec la clé, vérifier séparément la permission d’attribuer des droits, de répartir le budget ou de gérer des sous-agents. Autoriser uniquement les droits délégables et respecter les plafonds et les environnements autorisés. Appliquer les mêmes contrôles via API, SDK et CLI sans nouvelle intervention de l’administrateur pour les opérations autorisées.

## Clés d’accès CortexMux du projet — D32

Une clé principale suffit au démarrage. Le projet peut ensuite isoler les accès par application, environnement ou agent. La gestion des sous-agents ne confère pas le droit de créer des clés. L’administrateur doit accorder cette permission explicitement.

Chaque clé est révocable individuellement. Ses droits et modèles autorisés restent dans le périmètre délégable. Les dépenses des clés secondaires sont imputées au budget global du projet. Ajouter une clé n’augmente pas ce budget.

## Révocation de la clé principale — D33

Le renouvellement périodique ou volontaire laisse les clés secondaires dans leur état antérieur. En cas de compromission suspectée ou de vol confirmé, la révocation de la clé principale suspend les clés secondaires actives du projet. Leur réactivation exige une vérification des clés et de leurs permissions, puis une décision explicite.

## Autorité de récupération — D34

Par défaut, l’administrateur du serveur réactive les clés secondaires après incident. Il peut déléguer explicitement cette opération au responsable du projet concerné. Le droit de création de clés seul ne suffit pas. La personne qui intervient doit s’authentifier indépendamment de la clé compromise et effectuer les vérifications de D33.

## Profils de permissions des clés secondaires — D35

À la création, le profil minimal est présélectionné. Il autorise les appels aux modèles permis sans accorder de droits de gestion. Le projet peut adapter les profils prédéfinis et enregistrer des profils réutilisables. À chaque attribution, CortexMux vérifie les permissions demandées au regard des droits délégables actuels.

## Modification des profils — D36

Toute restriction du profil s’applique immédiatement à toutes les clés liées, même si la même modification ajoute des permissions. Pour chaque extension, le projet sélectionne et confirme les clés bénéficiaires, individuellement ou en groupe. CortexMux vérifie alors les droits délégables. Les clés non sélectionnées ne reçoivent aucun droit supplémentaire.

## Origine et retrait des droits délégués — D37

Pour chaque autorisation, conserver sa source et sa chaîne de délégation. Le retrait du droit de déléguer invalide immédiatement les autorisations qui en dépendent à tous les niveaux. Pour chaque bénéficiaire, réévaluer séparément le droit d’usage et le droit de déléguer à partir des sources encore valides, dans leurs périmètres respectifs. Les autres permissions restent inchangées.

## Profondeur des délégations — D38

La clé principale se situe au niveau zéro. Chaque transmission d’une permission ajoute un niveau. Par défaut, seule la clé principale peut déléguer, sous réserve d’une autorisation explicite. Le projet peut habiliter certains agents à déléguer à leur tour et limiter le nombre de niveaux supplémentaires par agent.

Pour chaque transmission, vérifier le droit de déléguer et respecter simultanément le plafond du serveur, la limite du projet et les niveaux encore disponibles sur la chaîne concernée. La profondeur des sous-projets est indépendante de ce calcul.

## Propriété et partage des clés fournisseurs — D39

Chaque clé fournisseur chiffrée possède un propriétaire explicite parmi quatre niveaux possibles, le serveur, une organisation, un projet ou un utilisateur. Le propriétaire gère les autorisations d’usage, leurs restrictions et les budgets associés. Il peut consulter les consommations et révoquer les autorisations.

Un projet peut disposer de plusieurs références autorisées de propriétaires différents. L’authentification à CortexMux ne suffit pas à autoriser l’usage d’une clé fournisseur. Le bénéficiaire utilise une référence sans recevoir le secret.

## Sélection de la clé fournisseur — D40

Si la demande précise une référence, examiner uniquement celle-ci. Sinon, rechercher la référence par défaut du projet pour le fournisseur et l’environnement concernés. Vérifier l’autorisation, la disponibilité et le budget de la clé retenue. Si la référence manque ou si un contrôle échoue, refuser la demande sans essayer une autre clé.

## Référence de clé dans la file SQLite — D41

À l’admission, appliquer D40 et enregistrer dans la file uniquement la référence sélectionnée, sans le secret. Un changement de clé par défaut ne modifie pas les demandes en attente. Juste avant l’appel fournisseur, contrôler à nouveau la validité de la référence initiale, les droits actuels, la disponibilité et le budget. En cas d’échec, refuser sans sélectionner une autre référence.

## Renouvellement des secrets fournisseurs — D42

Une référence logique désigne une clé dont le secret chiffré peut avoir plusieurs versions. Si la continuité du compte de facturation est confirmée, activer la nouvelle version sous la même référence. Les clients conservent leur configuration. À l’exécution, appliquer D41 et utiliser la version active. Conserver les métadonnées des versions dans l’historique sans y inscrire le secret.

Si le compte change ou reste incertain, attribuer une nouvelle référence. Les demandes déjà admises restent liées à leur référence initiale.

## Confirmation du compte de facturation — D43

Privilégier la comparaison automatique des identifiants de facturation vérifiables. Si le fournisseur ne permet pas cette comparaison, le propriétaire autorisé peut fournir un justificatif vérifiable. Une divergence ou un doute persistant impose une référence distincte conformément à D42. Refuser l’activation d’une clé invalide. Consigner la méthode, la date et le responsable de chaque validation sans exposer de secret.

## Conservation des anciens secrets — D44

Après activation réussie de la nouvelle version, supprimer par défaut la valeur précédente du coffre. Si une période de retour arrière a été autorisée et configurée au préalable, conserver temporairement l’ancienne valeur chiffrée hors de l’usage courant. La supprimer automatiquement à l’échéance. Toute compromission ou révocation connue impose sa suppression immédiate, même pendant ce délai.

Conserver les métadonnées des versions sans leur valeur secrète. Distinguer dans le suivi la suppression locale et la révocation chez le fournisseur.

## Révocation chez le fournisseur après renouvellement courant — D45

Par défaut, rappeler au propriétaire de révoquer l’ancienne clé à l’issue du délai de retour arrière éventuel. La révocation automatique exige une autorisation explicite et une prise en charge par le fournisseur. Si elle est indisponible, maintenir le parcours manuel. En cas d’échec, alerter le propriétaire.

Suivre la version concernée à partir de ses métadonnées sans prolonger la conservation du secret. Distinguer la suppression locale, la déclaration manuelle et la confirmation reçue du fournisseur.

## Suspicion de compromission d’une clé fournisseur partagée — D46

Bloquer immédiatement la clé dans tous les projets bénéficiaires, indépendamment de la réponse du fournisseur. Refuser les nouvelles demandes qui la ciblent et empêcher le départ des demandes en attente liées à cette référence. Conserver les accès indépendants sans rediriger les demandes bloquées.

Alerter immédiatement le propriétaire, notifier automatiquement les projets concernés et historiser les actions sans exposer le secret. Sans attendre le délai de retour arrière, demander la révocation si le fournisseur le permet et si une autorisation explicite couvre les incidents. À défaut, guider le propriétaire dans la procédure manuelle. L’autorisation limitée aux renouvellements courants ne suffit pas.

## Reprise après incident sur une clé fournisseur — D47

Le remplacement sécurisé de la clé ne relance pas la file. Chaque projet décide indépendamment de reprendre toutes ses demandes bloquées ou une sélection, de les annuler ou de les laisser en attente. Seules les demandes dont l’absence de transmission est établie peuvent rejoindre cette reprise. Un appel déjà transmis au résultat incertain ne doit jamais être rejoué automatiquement.

Avant chaque départ, appliquer D41 à la référence initiale. La confirmation collective ne dispense pas de contrôler les droits et le budget de chaque demande.

## Appels transmis au résultat incertain — D48

Après une interruption, consulter le statut de la tentative et récupérer le résultat existant si le fournisseur le permet, sans soumettre à nouveau la demande. Distinguer dans l’audit l’exécution, la disponibilité du résultat et la facturation. Imputer les frais confirmés une seule fois par tentative. Une réponse manquante ne prouve ni l’échec ni l’absence de frais.

Si l’incertitude persiste, conserver l’historique et proposer au projet de clôturer le dossier ou d’autoriser une nouvelle tentative après avertissement du risque de double facturation. Chaque tentative reste identifiable séparément et liée à la même demande logique. Aucun rejeu automatique.

## Réserves pour facturation incertaine — D49

Pour une même enveloppe et une même période, le budget disponible correspond au budget alloué diminué des dépenses confirmées et des réserves actives. Présenter ces montants séparément. Associer la réserve à la tentative concernée. À confirmation, remplacer la réserve par le coût réel sans double déduction ou la libérer si le fournisseur confirme la gratuité de l’appel.

Si l’incertitude persiste, prévenir le projet et appliquer sa politique de gestion des réserves. Tracer toute libération manuelle par une personne autorisée. Une telle libération ne modifie pas à elle seule le statut de facturation.

## Budget des nouvelles tentatives — D50

Chaque tentative physique rattachée à une même demande logique possède sa propre estimation et sa propre réserve. Après autorisation explicite selon D48, vérifier le disponible en tenant compte des réserves existantes. Si le solde suffit, réserver séparément le coût estimé de la nouvelle tentative. Sinon, bloquer son départ et indiquer le montant manquant.

Libérer la réserve d’une tentative abandonnée avant transmission. Après transmission, appliquer D49 à chaque tentative indépendamment et imputer chaque dépense confirmée une seule fois.

## Coffre local et évolution du stockage — D51

Le premier coffre chiffre les valeurs secrètes avant leur écriture dans SQLite. La clé maîtresse réside séparément dans le trousseau macOS. Cette décision porte sur le chiffrement des secrets et ne présume pas du chiffrement intégral de la base.

Une interface de coffre sépare les références logiques et les versions utilisées par CortexMux du stockage physique. Le déploiement local ne requiert aucun gestionnaire externe. Une migration future doit préserver les références, les droits et la configuration des clients. Le déverrouillage est décrit en D54. La récupération est décrite en D55.

## Démarrage avec coffre verrouillé — D52

Servir les demandes indépendantes du coffre uniquement si leurs dépendances et contrôles d’accès sont opérationnels. Refuser explicitement les demandes nécessitant un secret, sauf attente limitée configurée. Après déverrouillage, revalider les demandes encore admissibles avant de les exécuter. Le mode de déverrouillage dépend de la configuration du serveur selon D54.

## Relais planifié à expiration — D53

Définir les dates et heures d’activation et d’expiration de la clé et désigner sa relève. Le mode simple conserve les autres paramètres. Le mode personnalisé permet de programmer séparément le fournisseur, le modèle, le protocole API, la méthode d’authentification, le chemin réseau et le budget associé. Chaque modification exige une autorisation préalable. Une erreur ou le verrouillage du coffre ne déclenche pas la relève avant l’échéance.

Pour les nouvelles demandes, appliquer la configuration active en respectant les sélections explicites de D40. Les demandes déjà admises gardent leur référence fournisseur selon D41. Une rotation sous la même référence suit D42. Si l’ancienne référence a expiré, refuser son utilisation sans rediriger la demande vers une autre référence.

## Déverrouillage du coffre au démarrage — D54

Le serveur attend une intervention manuelle par défaut. Deux autres modes sont configurables, à l’ouverture d’une session macOS autorisée ou au démarrage du service. Le démarrage automatique du coffre exige une activation explicite. Ne pas conserver la clé maîtresse en clair. Historiser les tentatives et leur résultat sans secret. En cas d’échec, maintenir le coffre verrouillé, prévenir l’administrateur et appliquer D52.

La qualification sur le Mac Studio doit distinguer le démarrage de macOS et du service après coupure de la capacité du service à déverrouiller le coffre sans session utilisateur.

## Récupération du coffre sur une autre machine — D55

La sauvegarde chiffrée doit être restaurable sans accès au Mac ni au trousseau d’origine. Par défaut, le responsable conserve un code personnel hors du serveur et séparément de la sauvegarde. Une organisation peut exiger la participation de plusieurs responsables selon un seuil configurable.

Vérifier la restauration sur la machine cible, permettre le renouvellement de la clé maîtresse et historiser les opérations sans inscrire de secret ni de code de récupération dans les journaux.

## Réactivation des accès après restauration — D56

Après restauration, vérifier séparément la validité de la clé fournisseur et les droits actuels de chaque bénéficiaire. Un accès ne redevient actif automatiquement que si les deux vérifications aboutissent. Une ancienne autorisation dans la sauvegarde ou un appel réussi au fournisseur ne suffit pas. Si le propriétaire a quitté le projet, réexaminer les autorisations concernées.

Bloquer les clés révoquées et désactiver les clés expirées. Garder les accès non vérifiables en attente, notamment si le fournisseur est indisponible. Maintenir les services locaux indépendants selon D52. La récupération des changements postérieurs à la sauvegarde suit D57.

## Journal de sécurité indépendant — D57

Sans journal indépendant, revalider manuellement les droits restaurés. En option, conserver un journal protégé sur un support indépendant, un NAS ou un second serveur privé CortexMux. Les événements peuvent couvrir la création et la révocation de clés, les permissions, les suspensions, les budgets, les propriétaires et les politiques de sécurité. Exclure les valeurs secrètes.

Avant toute réactivation automatique, vérifier l’intégrité, la continuité et l’actualité du journal depuis la sauvegarde. Appliquer les changements vérifiés avant les contrôles de D56. Si un intervalle manque ou si l’état final est incertain, les accès concernés restent en attente de validation. En cas d’interruption de synchronisation, appliquer D58.

## Interruption de synchronisation du journal — D58

Lorsque le support indépendant devient indisponible, alerter l’administrateur et conserver localement les événements à transmettre. Les inférences autorisées continuent. Les révocations, suspensions et restrictions prennent effet immédiatement dans les deux modes.

Le mode standard applique localement les changements autorisés. Le mode strict laisse en attente les extensions de droits et les augmentations de budget. Au retour du support, resynchroniser automatiquement le journal. Les demandes différées suivent D59.

## Reprise des modifications différées en mode strict — D59

Après resynchronisation, vérifier si chaque modification a déjà été appliquée. Pour les autres, contrôler l’expiration, les droits actuels du demandeur, les politiques en vigueur, les approbations et le budget disponible. Refuser les demandes devenues inadmissibles. Appliquer automatiquement les changements approuvés toujours valides sans conflit. Demander confirmation si une modification récente crée un conflit encore admissible. Une demande différée ne doit pas annuler automatiquement une restriction plus récente.

Présenter à chaque projet un rapport de ses modifications appliquées, refusées ou en attente d’intervention. Signaler les doublons sans répéter leurs effets.

## Durée de validité des modifications différées — D60

En mode strict, appliquer la durée par défaut du serveur sauf si le projet a fixé une durée plus courte pour le type de modification concerné. La demande ne peut rester valable au-delà de l’échéance des droits et approbations nécessaires. À expiration, refuser automatiquement la demande, consigner le motif et prévenir le demandeur. La resynchronisation ne réactive pas une demande expirée.

## Choix du modèle par le projet — D61

Préserver les choix explicites et les configurations existantes du projet. Sans sélection particulière, utiliser le modèle par défaut choisi par le projet. Un projet peut affiner ce choix par environnement, agent ou type de tâche. Il peut également demander un modèle précis, un alias ou une sélection par capacités. La priorité entre réglages suit D62.

Vérifier la confidentialité, les permissions, le budget et la sélection de clé avant l’appel. Un modèle explicitement demandé mais interdit ou indisponible entraîne une erreur sans substitution silencieuse.

## Priorité des réglages de modèle — D62

Retenir le premier choix renseigné dans cet ordre — demande explicite, tâche, agent, projet. Seuls les niveaux tâche et agent peuvent être inversés par le projet. Toujours vérifier les contraintes de l’environnement, les capacités obligatoires et les règles de D61. Cet ordre résout les réglages absents. Il ne constitue pas une autorisation de changer de modèle en cas d’erreur.

## Remplacement configurable des modèles — D63

Le projet gère dans CortexMux les alternatives à un modèle configuré retiré ou incompatible. Avant l’inférence, parcourir la liste dans l’ordre et retenir le premier candidat compatible et autorisé. Si la liste est vide ou épuisée, refuser avec un diagnostic. Un modèle de remplacement reste soumis aux contrôles de D61 et D40. Cette règle ne déclenche aucun rejeu d’une inférence déjà transmise.

Un agent utilisant un alias stable ou le modèle configuré par le projet peut ainsi conserver son code et ses réglages. Pour une requête qui impose un identifiant physique, appliquer D61 sous réserve de l’exception D64.

## Redirection des identifiants retirés — D64

Le serveur et les projets peuvent chacun définir des règles de migration. Lorsqu’un agent demande explicitement un modèle dont le retrait est confirmé, rechercher une règle active applicable à son projet, à son identité et à son environnement. Contrôler les capacités, les droits, la confidentialité, le budget et la clé de la cible selon D63. Une règle de serveur ne confère aucun droit supplémentaire. Sans règle applicable et autorisée, refuser la substitution. Une panne temporaire ou une interdiction ne déclenche jamais cette migration.

Conserver l’identifiant demandé et indiquer le modèle réellement utilisé dans la réponse et l’audit. La priorité entre des règles concurrentes suit D65.

## Héritage des redirections — D65

Le serveur fournit la règle commune. Pour chaque ancien identifiant, le mode hérité suit cette règle, le mode personnalisé utilise la cible du projet et le mode désactivé interdit la redirection. Ne pas essayer la règle serveur si une cible personnalisée échoue aux contrôles. Les contraintes obligatoires s’appliquent dans tous les cas.

Garder le fonctionnement courant simple et rendre lisible la provenance du choix effectif. La présentation des exceptions suit D66.

## Origine de la valeur — D66

Dans toute l’interface de configuration, présenter ensemble le paramètre, la valeur effective et **Origine de la valeur**. Afficher cette origine sans clic ni survol. Exemples illustratifs pour UniversRobot.

| Paramètre | Valeur effective | Origine de la valeur |
|---|---|---|
| Modèle principal | Qwen | **Défini par le projet UniversRobot** |
| Modèle de remplacement | Gemma | **Hérité du serveur** |
| Confidentialité | Locale uniquement | 🔒 **Imposée par le serveur** |

Modifier crée ou ajuste une exception autorisée. Rétablir supprime l’exception et affiche la valeur héritée actuelle avec son origine. Une contrainte imposée reste en lecture seule. La vue avancée peut détailler la chaîne d’héritage. Pour les secrets, afficher uniquement une référence autorisée.

## Configuration par exceptions et simulation — D67

Le serveur conserve les valeurs de base. Pour chaque paramètre personnalisable, un descendant ne conserve qu’une éventuelle exception locale. L’absence d’enregistrement signifie hériter selon les règles applicables. Une désactivation explicite reste une exception. Modifier une valeur locale met à jour son enregistrement. Rétablir le supprime. Ne copier les réglages parents ni lors de la création d’un enfant, ni lors de la consultation, ni lors des mises à jour.

À la lecture, résoudre chaque paramètre en tenant compte des périmètres autorisés, du mode d’héritage D22, des contraintes imposées et de la priorité D62 entre agent et tâche. Retenir la valeur applicable la plus spécifique et sa source réelle. Une exception de tâche ne change ni son projet ni les autres tâches.

Dès l’ouverture d’une fiche projet ou tâche, afficher la liste effective et la colonne **Origine de la valeur** sans lancer de simulation. Signaler les éléments dépendant d’une demande encore inconnue. La simulation dans l’interface, la CLI et l’API complète ce contexte et explique le routage prévu ou le refus. Utiliser les mêmes règles de résolution que pour l’exécution, sans transmission de contenu, appel fournisseur, mise en file d’inférence ni consommation de tokens. Revalider à l’exécution.

## Conservation des exceptions explicites — D68

La présence de l’enregistrement local détermine l’existence de l’exception, même quand sa valeur est identique à celle du parent. Ne jamais déduire l’héritage d’une comparaison de valeurs. Conserver l’origine locale et l’action « Rétablir » pendant toute la période d’égalité. Rétablir supprime l’exception même si la valeur affichée reste identique à cet instant.

Ce mécanisme préserve les choix testés face aux changements du parent. Le traitement des migrations explicites de modèles retirés relève de D64 et D65.

## Verrouillage facultatif et tableau de bord — D69

Le choix du modèle reste libre pour les prompts hors verrouillage, dans les limites du projet. Enregistrer le verrouillage uniquement au niveau choisi, agent entier ou tâche précise d’un agent. Identifier la cible réellement qualifiée, version comprise, indépendamment de son alias. Vérifier la cible avant l’inférence. Bloquer toute substitution non validée, y compris via D64, et signaler toute impossibilité de vérifier ou d’utiliser la cible. Un verrouillage ne confère aucun droit supplémentaire.

Le tableau de bord affiche le projet, l’agent, la tâche éventuelle, le modèle utilisé, le modèle parent et l’origine de la valeur. Chaque voyant porte un libellé et ouvre le réglage concerné dans le projet.

- 🟠 **Modèle parent modifié** — Signaler le changement sans modifier la cible verrouillée. Si elle reste disponible, vérifiable et autorisée, la tâche continue.
- 🔴 **Modèle retiré** — Signaler une disparition confirmée. Bloquer la tâche verrouillée jusqu’à validation d’un remplacement. Une indisponibilité temporaire ne prouve pas un retrait.

## Acquittement du voyant orange — D70

Associer l’acquittement au changement précis du parent et au périmètre concerné. Conserver le modèle actuel masque cette alerte sans modifier le verrouillage ni effacer l’historique. Examiner permet de comparer les configurations. Reporter laisse le voyant visible. Un changement ultérieur déclenche une nouvelle alerte. Un modèle retiré reste signalé en rouge jusqu’à résolution.

## Identité de la clé et lisibilité du tunnel — D71

Conserver dans SQLite le GUID permanent de chaque clé de projet, d’agent ou de job. Utiliser ce GUID pour les relations internes. Chaque exécution du job possède son propre identifiant et peut réutiliser la même clé. Le secret d’authentification est indépendant du GUID et du nom.

Générer un nom lisible tel que `macstudio_uno_universrobot_blaise_verification_code`, avec suffixe en cas de collision. L’afficher dans le projet appelant, l’administration, la CLI, l’API et les traces autorisées pour identifier le tunnel logique. Conserver les relations séparément sans découper ce nom pour déterminer les droits ou le routage. Distinguer le chemin réseau prévu en simulation du chemin réellement utilisé à l’exécution, notamment après un relais D53.

## Indisponibilité temporaire avant envoi — D72

Pour une demande jamais transmise, conserver la cible dans la file SQLite et attendre son retour jusqu’à l’échéance de la demande. Reprendre automatiquement si elle redevient disponible à temps. À expiration, refuser explicitement sans départ tardif. Un appel déjà transmis au résultat incertain relève de D48.

La politique serveur s’applique sauf exception locale selon D67. Un délai de basculement configuré avant l’échéance permet de considérer une alternative préautorisée uniquement pour une cible non verrouillée et non imposée explicitement. Avant tout départ, revérifier les capacités, les droits, la confidentialité, la clé et le budget. Préserver la référence de facturation selon D41. Si aucune alternative admissible ne reste, continuer à attendre la cible initiale jusqu’à expiration.

## Délestage pour saturation — D73

Le Mac Studio peut choisir une route fournisseur déjà autorisée pour une demande locale encore en attente. Aucun autre serveur CortexMux ni mécanisme d’enrôlement n’est requis. La saturation dispose de son propre délai, indépendant de la politique de panne. Sans activation, attendre la cible locale jusqu’à l’échéance.

Exemple — Si Qwen4 est occupé, envisager OpenAI après le seuil configuré, uniquement avant tout envoi. Respecter les verrous, les choix explicites, la confidentialité, les capacités et les limites de coût. Ne jamais substituer une clé à une référence déjà sélectionnée. La sélection de la clé de la route cloud suit D74. Si la route est inadmissible, conserver la demande locale jusqu’à son échéance.

## Référence de facturation du délestage — D74

Pour une demande locale avec délestage autorisé, résoudre la référence de la clé de l’alternative dès l’admission selon D40. Conserver uniquement cette référence dans la file SQLite. Appliquer D41 et D42 même si la clé par défaut change pendant l’attente.

Au seuil de délestage, vérifier la disponibilité du fournisseur, les droits, la référence retenue, le budget et le plafond de coût. Si une condition manque avant tout envoi, conserver la demande en file locale, sans choisir une autre clé. L’exécution locale reste possible jusqu’à expiration. Après une transmission au résultat incertain, appliquer D48 pour éviter un doublon.

## Arbitrage des délestages simultanés — D75

La sélection d’une référence à l’admission ne réserve aucun budget cloud. Au seuil de délestage, utiliser l’ordre de priorité existant. Vérifier le budget encore disponible et réserver le coût estimé dans une même transaction SQLite avant l’envoi. Les réservations concurrentes doivent tenir compte des sommes déjà engagées. Les demandes sans budget suffisant conservent leur place locale. Après exécution, remplacer la réserve par les frais réels confirmés ou appliquer D49 en cas d’incertitude.

## Priorité et budget insuffisant — D76

Si le solde ne couvre pas une demande, poursuivre l’examen des suivantes dans l’ordre existant, sans modifier la file locale. Retenir la première demande admissible dont le coût estimé tient dans le solde, même si une autre est moins chère. Appliquer la réservation transactionnelle de D75. Cette règle est commune à tous les projets sans option supplémentaire.

## Motif de la décision de routage — D77

Afficher systématiquement le modèle demandé, la destination retenue et la raison du choix dans le tableau de bord, la CLI, l’API et l’historique. Distinguer l’origine d’un réglage du motif de son application à une demande. Par exemple, une règle de délestage peut provenir du projet alors que le maintien en local résulte d’un budget insuffisant. Distinguer la prévision de D67 de la décision effectivement prise.

## Temps d’attente sur le Mac Studio — D78

Présenter la position courante, le temps écoulé et une fourchette du temps restant avant le début de l’exécution. Actualiser la prévision selon les mesures historiques comparables, le volume de tokens, le chargement des modèles, les priorités, les ressources disponibles et les générations d’images en cours. Si les données sont insuffisantes, conserver le temps écoulé et afficher « Estimation indisponible ».

L’administration, la CLI et l’API exposent les mêmes informations sans réglage supplémentaire. La prévision ne modifie ni la priorité ni le seuil de délestage, qui dépend du temps réellement écoulé.

## Exécutions simultanées sur le Mac Studio — D79

Coordonner les demandes locales partageant des ressources dans la file SQLite. Avant un départ en parallèle, vérifier que la combinaison a été qualifiée sur le Studio et que les ressources disponibles le permettent encore. À défaut, maintenir la nouvelle demande en file sans interrompre le travail actif. Deux fournisseurs distincts peuvent partager les mêmes ressources.

Le serveur peut prendre en compte la mémoire unifiée disponible, la pression mémoire, les modèles chargés et les performances historiques. Aucun réglage supplémentaire par projet. Les appels cloud indépendants restent admissibles selon leurs propres contrôles. La qualification suit D80.

### Réserve de mémoire avant un départ en parallèle — D117

Pour une combinaison qualifiée et autorisée sur le Mac Studio, CM04 compare la mémoire disponible estimée après le départ à la réserve configurée pour macOS et les autres services. Si cette estimation est inférieure au seuil ou insuffisamment fiable, maintenir la demande en file pour une exécution séquentielle. Ce contrôle ne bloque pas à lui seul un départ séquentiel et ne déclenche aucun déchargement forcé de modèle ([D117](01-decisions.md#d117)).

Selon [D118](01-decisions.md#d118), CM04 applique le pourcentage configuré à la mémoire unifiée totale du Studio, puis retient le maximum entre ce résultat et le plancher en Gio. L’administration expose les deux paramètres séparément. La mémoire disponible estimée après lancement sert à vérifier que cette réserve sera respectée.

Pour les essais, [D119](01-decisions.md#d119) retient 10 % avec un plancher de 8 Gio. Sur 64 Gio, le plancher dépasse les 6,4 Gio calculés. Voir le [relevé oMLX](06-inference-partagee.md#relevé-omlx-du-25-décembre-2026).

### Coordination avec oMLX — D120

Avant une admission parallèle impliquant oMLX, CM04 vérifie séparément que la mémoire disponible estimée après lancement couvre la réserve système et que la consommation projetée du moteur reste sous son plafond effectif ou l’égale. Comparer des valeurs de même unité et de même périmètre. Ne pas additionner les réserves ni déduire le plafond dynamique du seul profil mémoire.

Si une mesure manque, est périmée ou ne permet pas la comparaison, conserver l’exécution séquentielle. Même si les deux contrôles réussissent, respecter les limites de concurrence et les qualifications de D79 et D80. Les protections propres au moteur restent actives ([D120](01-decisions.md#d120)).

### Validité des mesures mémoire — D121

CM04 peut réutiliser une mesure d’oMLX tant que son âge est inférieur à la durée configurée et qu’aucun événement connu ne l’a invalidée. Une lecture du cache ne prolonge pas cette durée. Invalider la mesure à échéance, au chargement ou déchargement d’un modèle, à l’admission d’une inférence ou après un refus mémoire sur la ressource concernée.

Avant de décider d’un nouveau départ parallèle, renouveler toute mesure invalidée. Vérifier que la mesure tient compte du dernier événement connu. Si cette vérification échoue, appliquer le repli séquentiel de D120 ([D121](01-decisions.md#d121)).

Pour les premiers essais, [D122](01-decisions.md#d122) fixe à une seconde la durée maximale configurable dans l’administration. CM04 évalue l’âge de la mesure à la source. À partir de 1 000 ms, il faut une nouvelle mesure avant tout départ parallèle qui en dépend.

Selon [D123](01-decisions.md#d123), l’expiration ou l’invalidation ne déclenche pas de lecture anticipée. CM04 sollicite oMLX uniquement si un départ parallèle reste envisageable et qu’aucune mesure valide ne permet de statuer.

## Test de compatibilité des modèles — D80

Dans l’administration, proposer « Tester la compatibilité des modèles ». Seul un lancement explicite de l’administrateur déclenche la comparaison pour les deux modèles sélectionnés. Utiliser les mêmes données synthétiques dans les deux modes. Présenter les durées, leur écart relatif, la mémoire maximale, la pression mémoire et les erreurs.

Afficher le statut avec son libellé et son voyant. Vert pour « Compatible », orange pour « Sous conditions », rouge pour « Incompatible » et gris pour « Non testé ». Conserver dans SQLite le rapport et, séparément, la décision de l’administrateur. Pour les demandes courantes, conserver l’exécution séquentielle des travaux partageant des ressources tant que la combinaison ne dispose pas d’une qualification favorable et d’une autorisation explicite. Réutiliser ces informations lors de l’admission sans omettre les contrôles de ressources de D79.

## Validité des qualifications après modification d’un modèle — D81

Associer chaque rapport aux caractéristiques des deux modèles testés, notamment leur version et leur quantification. Si l’un des modèles change de version ou de quantification, conserver le rapport historique et signaler en orange « À requalifier » pour les combinaisons touchées. Suspendre les nouveaux départs simultanés pour ces seules combinaisons. Maintenir les départs séquentiels et les autorisations des paires inchangées.

Ne lancer aucun test automatiquement en production. Pour rétablir le parallélisme, appliquer la procédure de D80 aux nouvelles caractéristiques.

## Versions des moteurs et redémarrage administratif — D82

Enregistrer dans chaque rapport les moteurs utilisés et leurs versions. Lorsqu’une version change, appliquer D81 aux seules combinaisons utilisant ce moteur. Maintenir le mode séquentiel pour ces combinaisons jusqu’à requalification, sans lancement automatique de tests. Un simple redémarrage sans changement ou une modification d’affichage préserve les qualifications.

L’interface d’administration permet de demander le redémarrage d’un service géré. Vérifier côté serveur les droits d’administration du serveur avant toute action. Le rôle de responsable de projet seul ne suffit pas. Le périmètre des services pilotables reste à préciser. Pour les moteurs occupés, appliquer D83.

## Redémarrage progressif d’un moteur — D83

À la demande d’un administrateur du serveur, placer le moteur ciblé en maintenance et suspendre les nouveaux départs vers lui. Conserver les demandes en attente dans SQLite. Laisser les inférences actives se terminer et maintenir les autres services indépendants disponibles. Si une inférence reste bloquée, alerter l’administrateur sans forcer l’arrêt.

Après confirmation de l’inactivité selon D85, le redémarrer puis contrôler sa disponibilité, sa version et ses modèles. Appliquer D81 et D82 aux qualifications concernées. Reprendre automatiquement les demandes encore admissibles après revalidation, sans rejouer les appels au résultat incertain.

## Échec du redémarrage — D84

Tant que le moteur démarre ou que son état reste incertain, contrôler périodiquement sa disponibilité sans renvoyer de commande de redémarrage. Après le délai de récupération, seul un arrêt confirmé permet une tentative automatique supplémentaire, limitée à une par incident. Si le service redevient opérationnel, appliquer les contrôles de reprise de D83.

En cas d’échec persistant, conserver le service en maintenance et avertir l’administrateur. Maintenir les demandes non expirées dans SQLite et laisser les autres services fonctionner. Présenter l’horodatage, le dernier état connu, le diagnostic, les journaux expurgés des secrets, le nombre de demandes touchées et une action manuelle soumise à D82.

## Activité hors file avant maintenance — D85

Avant toute maintenance, compléter l’état de la file SQLite par un contrôle de l’activité réelle du moteur. Attendre la fin des inférences et des chargements, y compris ceux lancés directement par d’autres applications. Distinguer un chargement en cours d’un modèle simplement présent en mémoire.

En cas d’activité externe confirmée, afficher le voyant orange « Activité externe détectée — Redémarrage différé ». Si l’état est incertain, poursuivre le diagnostic et différer l’intervention. Alerter l’administrateur si l’attente se prolonge, sans interrompre le travail externe. Dès confirmation de l’inactivité, reprendre automatiquement la maintenance demandée selon D83.

## Activité externe en fonctionnement normal — D86

Lorsqu’une autre application lance une inférence ou un chargement sur oMLX, suspendre les nouveaux départs vers le moteur concerné. Préserver la file SQLite et les priorités, respecter les expirations et maintenir les services indépendants. La détection ne déclenche aucun basculement cloud à elle seule. Appliquer les règles de délestage préautorisées selon D73 à D76.

Afficher « oMLX occupé par une application externe » avec la durée observée, le modèle si identifiable, le nombre de demandes en attente et l’état de la reprise automatique. Alerter l’administrateur si l’activité se prolonge. Si l’état devient incertain, attendre la confirmation de l’inactivité avant de reprendre automatiquement les demandes encore admissibles sans intervention administrative.

## Double confirmation de l’inactivité — D87

Pour la maintenance de D85 et la reprise de D86, vérifier deux fois consécutivement que le moteur concerné ne réalise aucune inférence ni aucun chargement. Après le premier constat, maintenir la suspension pendant le délai de confirmation. Une activité détectée ou des statistiques indisponibles annulent le premier constat. Recommencer alors les deux contrôles. Après la seconde confirmation, poursuivre la procédure concernée en respectant les autres contrôles applicables.

La règle est commune au serveur, sans réglage par projet. Le délai reste à mesurer et à valider sur le Mac Studio.

## Attente de mémoire oMLX — D88 à D94

Après un refus explicite avant exécution, la file programme une réévaluation selon les intervalles progressifs définis dans l’administration. Si oMLX fournit un signal fiable, celui-ci peut avancer la réévaluation. Les deux déclencheurs passent par le même contrôle d’admission pour éviter un double départ. Vérifier la priorité, l’échéance et le droit de réessayer avant chaque tentative. Présenter le motif et le prochain contrôle prévu. La disponibilité des signaux reste à qualifier sur le Studio.

Selon [D90](01-decisions.md#d90), un nouveau refus mémoire explicite avant exécution après une tentative anticipée remplace le contrôle prévu par celui du palier suivant, calculé depuis le refus. Sans tentative, conserver le palier et la date du contrôle. Au dernier palier, [D91](01-decisions.md#d91) maintient le même intervalle après chaque refus, y compris lors d’une tentative anticipée. Un signal fiable peut avancer le contrôle. Selon [D92](01-decisions.md#d92), chaque demande attend au minimum le premier intervalle configuré après son dernier refus mémoire. Si plusieurs signaux arrivent dans cet intervalle, la file réévalue la demande une seule fois à son terme, y compris si le contrôle périodique tombe au même instant. Sans signal, le calendrier périodique reste inchangé. Aucun déclencheur ne prolonge l’échéance ni ne permet un départ à compter de celle-ci.

oMLX conserve la gestion des délais d’inactivité et de la mémoire. Si la capacité requise reste indisponible, maintenir les demandes concernées dans SQLite jusqu’à une nouvelle admission ou leur expiration. Un modèle présent en mémoire ne suffit pas à conclure à un manque de capacité. Inversement, les contrôles d’inactivité de D87 ne prouvent pas que la mémoire nécessaire est disponible. Ne pas forcer de déchargement ou de redémarrage. Respecter D48 en cas d’appel déjà transmis au résultat incertain.

Selon [D93](01-decisions.md#d93), si la mémoire disponible reste inconnue, un même signal ne déclenche qu’une tentative anticipée à la fois, par ordre de priorité des demandes admissibles. Après admission confirmée ou refus, réévaluer les suivantes selon les règles de parallélisme. Préserver la priorité et le calendrier des demandes sans tentative.

Selon [D94](01-decisions.md#d94), associer à la tentative le premier accusé explicite de démarrage ou le premier fragment de contenu SSE dont le modèle et la corrélation sont vérifiés. Déclencher une seule réévaluation pour ce démarrage. Sans preuve, attendre la réponse finale ou un refus explicite. Ne conserver que le type et l’heure de la preuve. Le bail demeure actif. CM04 revérifie les droits et les ressources selon D79. La file actuelle reste séquentielle. Un accusé distinct fourni par oMLX reste à qualifier.

État du dépôt au 16 décembre 2026 — La télémétrie MLX et la file disposent de mesures conditionnelles et de reprises limitées pour certains refus mémoire. Aucune commande de déchargement oMLX identifiée dans le code examiné. Les capacités de l’installation du Studio restent à vérifier.

## Priorités à l’admission — D95

CM03 vérifie la priorité demandée au regard des droits hérités du projet, de l’application et de l’agent. P0 exige un droit explicite. CM04 départage les demandes admissibles selon les [cinq rangs](01-decisions.md#d95), l’ancienneté et l’équité entre projets. CM09 affiche les priorités demandée et effective et explique les écarts sans exposer le contenu. La décision vaut pour le prochain départ.

### Compatibilité des clients existants — D96

Après authentification, CM03 s’appuie sur CortexIdentity pour identifier le principal et sur CortexPolicy pour contrôler ses droits. Traduire les anciens libellés selon [D96](01-decisions.md#d96), puis appliquer les plafonds avant admission par CM04. Le cas « sinon » couvre un usage non précisé pour un client autorisé. Il ne permet pas de contourner un refus d’accès. Conserver le libellé reçu et le rang effectif pour CM09.

### Vieillissement des demandes — D97

CM04 applique au rang initial autorisé les [trois délais administrables](01-decisions.md#d97), successivement et dans les limites vérifiées par CM03. L’ancienneté ne modifie ni les droits ni la capacité disponible. CM09 indique le rang initial, le rang effectif et l’attente.

### Protection au plafond — D98

À chaque admission, CM04 traite les urgences P0 admissibles, puis réserve le prochain départ à la plus ancienne demande admissible protégée selon [D98](01-decisions.md#d98), avant le classement ordinaire. Une demande protégée bloquée en mémoire laisse les autres avancer. Respecter les délais de nouvelle tentative D89 à D92. CM09 distingue la protection du rang effectif et du motif de blocage. Selon [D99](01-decisions.md#d99), compter toute l’attente mémoire depuis l’arrivée au plafond, sans remettre le compteur à zéro après un refus mémoire explicite avant exécution. Le franchissement du seuil active la protection sans déclencher de tentative.

### Équité entre projets — D100

CM04 agrège par projet le temps d’exécution attribuable au moteur. À priorité égale, utiliser cette consommation récente selon [D100](01-decisions.md#d100) avec les poids et garanties D17. Distinguer les deux compteurs. Une attente mémoire avant exécution compte pour la protection D99 au plafond et ajoute zéro seconde d’occupation. Selon [D101](01-decisions.md#d101), CM04 applique à tous les projets du moteur la même fenêtre glissante administrable (15 minutes par défaut à qualifier). À chaque comparaison, couper les intervalles aux bornes de la fenêtre, y compris pour les exécutions en cours.

### Exécutions simultanées — D102

Pour chaque moteur, découper la fenêtre aux débuts et fins des inférences. Selon [D102](01-decisions.md#d102), diviser chaque intervalle occupé par le nombre d’inférences actives pendant cet intervalle. Additionner les parts par projet avant tout arrondi. Exclure les périodes inactives. Les poids D17 interviennent ensuite dans l’arbitrage. Les conditions de parallélisme D79 restent inchangées.

### Préférence pour un modèle chargé — D103

À rang égal, CM04 identifie le projet que désigne l’ordre d’équité. Comparer à cette référence la consommation pondérée de chaque candidat dont le modèle est confirmé chargé. Appliquer [D103](01-decisions.md#d103) dans la marge administrée et les limites de lot, après les garanties et départs protégés. Le dernier modèle utilisé ne suffit pas à confirmer sa présence en mémoire. Selon [D104](01-decisions.md#d104), la préférence est permise si l’écart ne dépasse pas le minimum entre le pourcentage de la consommation de référence et le plafond en secondes pondérées. Les deux paramètres sont configurables dans l’administration. [D105](01-decisions.md#d105) fixe les premiers essais à 15 % et 30 s pondérées, sans fixer les valeurs de production.

Selon [D106](01-decisions.md#d106), CM04 utilise les réglages du serveur sauf dérogation pour la ressource physique concernée. Les paramètres effectifs sont communs à tous les projets qui y sont en concurrence. Selon [D107](01-decisions.md#d107), CM04 détermine séparément le pourcentage et le plafond. Pour chacun, la valeur propre à la ressource prime si elle est définie. Sinon, la valeur globale courante s’applique. L’administration affiche chaque valeur effective et son origine.

À chaque admission, CM04 détermine les réglages effectifs de la ressource pour l’ensemble des demandes en attente, y compris celles arrivées avant la dernière modification. Leur ancienneté est conservée et les inférences en cours se poursuivent sans interruption ([D108](01-decisions.md#d108)).

### Limites des lots — D109

Avant chaque admission, CM04 compare le nombre de demandes consécutives favorisées pour le même modèle et le temps moteur cumulé du lot aux deux seuils configurés dans l’administration. Si l’un des seuils est atteint ou dépassé, CM04 applique l’ordre d’équité sans préférence pour le modèle chargé. Un dépassement en cours d’inférence ne provoque aucune interruption. L’ordre d’équité peut sélectionner à nouveau le même modèle ([D109](01-decisions.md#d109)). Pour les premiers essais sur le Mac Studio, [D110](01-decisions.md#d110) fixe les seuils à 5 demandes ou 120 s de temps moteur cumulé.

Après le premier seuil atteint, CM04 applique l’ordre d’équité jusqu’à l’admission d’une des demandes écartées par la préférence pendant le lot. Si aucune ne reste admissible, une sélection sans préférence suffit. Dès la sélection suivante, CM04 peut à nouveau appliquer D103. La reprise dépend de l’admission, sans attendre la fin de l’inférence ni imposer un changement de modèle ([D111](01-decisions.md#d111)).

À chaque admission, CM04 compare la demande choisie à celle qui aurait été admise sans préférence, à conditions identiques. Si elles diffèrent du fait de la préférence, seule la première de l’ordre d’équité rejoint les demandes écartées du lot. Si elles coïncident, CM04 n’ajoute aucune demande ([D112](01-decisions.md#d112)).

Selon [D113](01-decisions.md#d113), CM04 compte séparément les reports de chaque demande dans le lot. Avant de favoriser le modèle chargé, CM04 vérifie que la demande en tête de l’ordre d’équité reste sous le plafond configurable. Si elle a atteint ce plafond, elle conserve sa place. Seuls les reports effectivement causés par la préférence comptent. Chaque nouveau lot commence avec des compteurs à zéro. Pour les premiers essais sur le Mac Studio, [D114](01-decisions.md#d114) fixe le plafond à deux reports par demande et par lot.

Selon [D115](01-decisions.md#d115), CM04 détermine séparément les trois limites de lot pour chaque ressource physique. Pour le nombre de demandes, le temps moteur cumulé et le plafond de reports individuels, la valeur propre à la ressource prime si elle est définie. Supprimer une dérogation rétablit la valeur globale de ce seul paramètre. Tous les projets utilisant la même ressource partagent ces limites.

À chaque admission, CM04 compare les compteurs existants aux limites effectives de la ressource, y compris après une modification globale ou locale en cours de lot. Les limites collectives régissent la suspension de la préférence et le plafond individuel protège la demande en tête. Aucun changement ne réinitialise les compteurs, n’interrompt une inférence ou ne lève une suspension en cours selon D111 ([D116](01-decisions.md#d116)).

## Admission et responsabilité — D05, D17 à D21

1. Identifier le principal, vérifier sa délégation et le périmètre de la demande.
2. Contrôler la route, la classification et les droits sur les ressources et le centre de coûts.
3. Déterminer les routes locales et fournisseurs autorisées, puis arbitrer entre les travaux admissibles.
4. Distinguer poids relatif entre pairs, urgence, plafond et garantie minimale. Considérer ancienneté, mémoire, affinité du modèle et consommation récente. Redistribuer la capacité inutilisée.
5. Tracer les dérogations temporaires et leur expiration. Expliquer l’admission. Laisser finir l’inférence active par défaut.
6. Rattacher chaque tentative à la demande logique et à sa mission. Les dépendances peuvent former plusieurs branches parallèles. Contrôler les limites avant d’admettre les travaux suivants.

**Exemple** — Capucine sollicite Ariane pour une campagne. L’équipe Recherche exécute, Communication bénéficie du résultat. Si l’imputation à Communication est autorisée, la dépense figure une seule fois dans le total financier. Les statistiques peuvent aussi la montrer par agent, équipe et mission. UniversRobot conserve les décisions métier.
