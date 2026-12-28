# Exigences et critères d’acceptation

[Accueil](README.md) · 25 décembre 2026

Ces contrôles sont à prévoir. Ils n’ont pas été exécutés dans le cadre de l’étude. Les scénarios doivent d’abord utiliser des identités et des secrets fictifs, avec des fournisseurs simulés.

## E01

[D01](01-decisions.md#d01) · **Évolution de B vers C**

Deux organisations peuvent employer les mêmes noms de projets sans partager leurs données.

## E02

[D02](01-decisions.md#d02) · **Identité unique, espace personnel et organisations**

Un administrateur de A qui est observateur de B ne peut modifier ni B ni ses clés.

## E03

[D03](01-decisions.md#d03) · **Politique configurable**

Une demande ordinaire attend une approbation. Un utilisateur autorisé peut créer dans la limite de son plafond.

## E04

[D04](01-decisions.md#d04) · **Gestion hiérarchique**

Une tâche ne peut obtenir un modèle ou une résolution interdits par un parent.

## E05

[D05](01-decisions.md#d05) · **Ordonnancement intelligent configurable**

Face à un lot massif et des demandes interactives, une ancienne demande admissible progresse et le calcul actif reste intact.

## E06

[D06](01-decisions.md#d06) · **Coordination centrale et nœuds distribués**

Une tâche restreinte au Studio ne part pas sur un autre nœud lorsque le Studio est indisponible.

## E07

[D07](01-decisions.md#d07) · **Sélection par politiques et mesures**

La perte du lien préféré bloque la demande si aucun autre chemin approuvé ne satisfait la politique.

## E08

[D08](01-decisions.md#d08) · **Agent dédié, découverte limitée et enrôlement sécurisé**

Un code consommé ne peut être réutilisé. Un nœud non approuvé ne reçoit aucune tâche. Un projet autonome fonctionne sans enrôlement.

## E09

[D09](01-decisions.md#d09) · **Mode hybride configurable**

Un projet utilise un fournisseur direct et une route centralisée simulés sans échange de clés ni repli implicite.

## E10

[D10](01-decisions.md#d10) · **Extensions optionnelles et outils indépendants**

L’installation minimale fonctionne sans dépendances serveur. Les outils graphiques se construisent séparément.

## E11

[D11](01-decisions.md#d11) · **Configuration hiérarchique combinée**

Une surcharge locale ne contourne pas une restriction centrale. Le diagnostic explique le refus sans révéler de secret.

## E12

[D12](01-decisions.md#d12) · **Registre de serveurs configurable**

Deux profils utilisant le même alias conservent leurs authentifications, catalogues et décisions séparés.

## Vérifications transversales CM03

Les [scénarios A à G](07-cm03-identites.md#critères-de-sortie-cm03) complètent E13 à E38 pour les installations minimales, l’isolation des sessions, la révocation en file et en flux, la mémoire facultative et la conformité de livraison. Tester les refus avant tout pilote avec des données personnelles.

## E13

[D13](01-decisions.md#d13) · **Authentification multiméthode configurable**

Un jeton révoqué et une session insuffisamment authentifiée ne permettent aucune opération protégée.

## E14

[D14](01-decisions.md#d14) · **Politique d’inscription configurable**

Une invitation expirée ou déjà utilisée échoue. Un nouveau compte ne peut lancer aucune inférence sans attribution.

## E15

[D15](01-decisions.md#d15) · **Rôles hiérarchiques, personnalisables et conditionnels**

Un refus explicite résiste à une autorisation de groupe. Une délégation excessive échoue.

## E16

[D16](01-decisions.md#d16) · **Comptes hiérarchiques et identités déléguées**

Déclarer un autre agent ne confère pas ses droits. Suspendre un agent ne bloque pas ses pairs indépendants.

## E17

[D17](01-decisions.md#d17) · **Pondération hiérarchique dynamique**

Un projet seul utilise la capacité libre puis retrouve sa part relative sous concurrence. Aucune valeur illustrative ne devient un plafond par défaut.

## E18

[D18](01-decisions.md#d18) · **Dérogations temporaires contrôlées**

Après expiration ou révocation, la dérogation ne participe plus à la prochaine admission.

## E19

[D19](01-decisions.md#d19) · **Groupes hiérarchiques et équipes mixtes**

Une adhésion expirée ne donne plus de droits. Une équipe mixte ne confère pas automatiquement les pouvoirs d’un responsable à un agent.

## E20

[D20](01-decisions.md#d20) · **Imputation contextuelle par centre de coûts**

Une recherche effectuée pour une autre équipe apparaît dans les deux vues mais une seule fois dans le total financier.

## E21

[D21](01-decisions.md#d21) · **Traçabilité complète, budgets et dépendances**

Une mission ayant atteint sa limite ne peut lancer une sous-mission pour la contourner. Un appel déjà envoyé reste traçable.

## E22

[D22](01-decisions.md#d22) · **Hiérarchie flexible et héritage configurable**

Un sous-projet isolé ne récupère pas les clés ni les permissions ordinaires de son parent et ne peut assouplir les restrictions obligatoires.

## E23

[D23](01-decisions.md#d23) · **Isolation des environnements**

Faire fonctionner un projet avec un seul environnement, puis créer un environnement de test à partir du même modèle que la production. Vérifier qu’aucun secret ni droit d’usage n’est copié. Refuser à un agent limité au test une demande visant la production avant tout appel fournisseur. Une demande de test autorisée utilise sa propre route et apparaît dans le budget et l’audit du test sans débiter la production.

## E24

[D24](01-decisions.md#d24) · **Passage en production et suspension indépendante**

Configurer deux versions de Capucine en test et en production. Avec approbation obligatoire, vérifier que la version de production reste inchangée avant accord. Après accord, retrouver le changement dans l’audit et vérifier que les droits de test ne suivent pas la version. Suspendre l’identité de test et vérifier qu’une nouvelle demande de test est refusée tandis que la production reste opérationnelle. Le total de l’agent doit correspondre à la somme des consommations des deux environnements.

## E25

[D25](01-decisions.md#d25) · **Pause et arrêt d’urgence**

- Dans les deux modes, refuser les nouvelles demandes de l’identité suspendue, vérifier que les autres identités continuent et retrouver les opérations dans l’audit.
- En pause, laisser finir un appel actif, geler deux demandes et retirer les droits nécessaires à l’une d’elles. À la reprise, seule la demande encore autorisée doit partir.
- En urgence, annuler les demandes en attente. Simuler une interruption confirmée, une interruption impossible et une réponse incertaine. Vérifier la distinction dans l’historique, le blocage jusqu’à réactivation explicite et l’absence de relance automatique des appels incertains ou annulés.

## E26

[D26](01-decisions.md#d26) · **Propagation sélective aux travaux délégués**

Tester séparément la pause et l’arrêt d’urgence de Capucine. Vérifier que la tâche déléguée à Ariane et sa sous-tâche utilisant les mêmes droits suivent D25. Une autre mission autonome d’Ariane continue. Avec ses propres droits, Blaise poursuit une analyse indépendante mais attend pour la synthèse qui exige le résultat bloqué d’Ariane. Vérifier que l’audit explique chaque décision et distingue la dépendance à une autorisation de la dépendance à un résultat.

## E27

[D27](01-decisions.md#d27) · **Complétude et personnalisation progressive**

- Exécuter une mission dont toutes les contributions arrivent sans configurer chaque dépendance. Pour la mission suivante du même projet, personnaliser la règle applicable à l’analyse financière.
- Annuler définitivement cette analyse. Si elle est obligatoire, vérifier le blocage de la synthèse, la notification au projet et la poursuite des branches indépendantes.
- Si elle est facultative, vérifier qu’aucune sortie partielle ne paraît sans autorisation. Avec autorisation, vérifier que la synthèse signale l’analyse financière manquante et son annulation.

## E28

[D28](01-decisions.md#d28) · **Contributions obligatoires par défaut**

Sans configuration, annuler définitivement une contribution et vérifier que seules les tâches dépendantes sont bloquées et que le projet est prévenu. Dans une nouvelle mission, rendre uniquement l’illustration facultative et autoriser une sortie sans illustration. Vérifier que l’absence de l’illustration seule permet une sortie partielle signalée, puis que l’absence supplémentaire de l’analyse technique bloque la synthèse et déclenche une notification.

## E29

[D29](01-decisions.md#d29) · **Départ du créateur d’un agent**

Faire quitter le projet au créateur d’un agent ayant deux tâches en attente. Vérifier que ses accès et délégations personnelles au projet sont révoqués. La tâche qui exige sa délégation est suspendue et celle autorisée par le projet continue. Vérifier que l’agent existe toujours, que le budget alloué est inchangé et que l’audit conserve l’identité du créateur et la trace des révocations.

## E30

[D30](01-decisions.md#d30) · **Configuration autonome des agents**

- Sans catalogue, modifier le modèle IA d’un agent avec un accès autorisé du projet. Vérifier la prise en compte sans action ni validation de l’administrateur du serveur.
- Dans deux projets, utiliser la même version du catalogue. Vérifier qu’aucun secret ou droit n’est copié. Personnaliser le premier projet et vérifier que le second et le catalogue restent inchangés. Publier une nouvelle version et vérifier que chaque projet décide indépendamment de son adoption.
- Avec le même accès, tenter de modifier la configuration de l’autre projet ou de dépasser un plafond imposé. Vérifier le refus et la conservation des réglages précédents.

## E31

[D31](01-decisions.md#d31) · **Permissions de la clé projet**

- Avec une clé autorisée à gérer les sous-agents en test uniquement, créer un sous-agent en test. Refuser sa création en production, une attribution de droits et une répartition de budget sans les permissions correspondantes.
- Avec une clé autorisant aussi la délégation et la répartition, accorder au sous-agent un droit délégable et une part du budget sans intervention administrative. Refuser un droit utilisable mais non délégable et tout dépassement du budget du projet.
- Vérifier les mêmes décisions via API, SDK et CLI. Après chaque refus, les droits et allocations existants restent inchangés.

## E32

[D32](01-decisions.md#d32) · **Clés supplémentaires facultatives**

- Faire fonctionner un projet avec sa seule clé principale. Vérifier que la permission de gérer les sous-agents seule ne permet pas de créer une clé.
- Avec la permission explicite de création, émettre deux clés aux modèles autorisés différents. Vérifier leurs restrictions respectives et révoquer une clé secondaire sans interrompre l’autre.
- Vérifier que les dépenses des deux clés sont comptabilisées dans le budget du projet. Une fois ce budget épuisé, un solde individuel disponible ne permet pas de le dépasser.

## E33

[D33](01-decisions.md#d33) · **Révocation selon le motif**

- Lors d’un renouvellement courant, vérifier que l’ancienne clé principale est refusée, que les clés secondaires actives continuent de fonctionner et qu’une clé déjà suspendue le reste.
- Simuler une compromission suspectée puis, séparément, un vol confirmé. Vérifier que les clés secondaires du projet ne permettent plus de nouvelles demandes, même après remplacement de la clé principale. Vérifier leurs permissions, réactiver explicitement une clé et confirmer que les autres restent suspendues.

## E34

[D34](01-decisions.md#d34) · **Délégation de la récupération**

- Après incident, refuser la réactivation à un responsable disposant seulement du droit de créer des clés. Vérifier que l’administrateur peut intervenir après authentification indépendante et vérification des permissions.
- Avec délégation explicite, vérifier que le responsable peut réactiver une clé vérifiée de son projet sans intervention administrative. Refuser une tentative fondée uniquement sur la clé compromise ou visant un autre projet sans délégation. Les clés concernées par les refus restent suspendues.

## E35

[D35](01-decisions.md#d35) · **Profil minimal et personnalisation**

- Créer une clé secondaire sans choisir de profil. Vérifier qu’elle permet un appel à un modèle autorisé et refuse un modèle interdit, la création de clés et la modification du budget.
- Personnaliser un profil prédéfini, enregistrer la variante puis la réutiliser pour deux clés. Vérifier que le profil prédéfini reste intact.
- Retirer au créateur le droit de déléguer une permission du profil enregistré. Vérifier qu’une nouvelle clé ne peut pas obtenir cette permission via ce profil.

## E36

[D36](01-decisions.md#d36) · **Retrait immédiat et extension sélective**

- Associer trois clés à un profil. Dans une seule modification, retirer le modèle A et ajouter le modèle B. Avant toute confirmation, vérifier que les trois clés ne peuvent plus appeler A et ne peuvent pas encore appeler B.
- Confirmer l’ajout de B pour deux clés en groupe. Vérifier que seules ces deux clés peuvent appeler B. Retirer au responsable le droit de déléguer B avant la confirmation individuelle de la troisième clé. Vérifier que celle-ci reste sans accès à B.

## E37

[D37](01-decisions.md#d37) · **Révocation selon l’origine des droits**

Capucine délègue à Ariane et Blaise l’accès à un modèle simulé. Blaise peut le déléguer à un sous-agent via cette chaîne et possède aussi un droit direct limité à l’usage. Retirer à Capucine le seul droit de déléguer. Vérifier immédiatement que Capucine et Blaise conservent leur droit d’usage, que Blaise ne peut plus déléguer et qu’Ariane et le sous-agent perdent leur accès à ce modèle. Vérifier qu’Ariane conserve son accès indépendant à un autre modèle.

## E38

[D38](01-decisions.md#d38) · **Profondeur configurable**

- Sans permission de déléguer, vérifier que la clé principale ne peut transmettre aucun droit. Une fois autorisée, vérifier qu’elle peut déléguer à un agent qui, par défaut, ne peut pas déléguer à son tour.
- Pour ce test uniquement, fixer le plafond serveur à trois niveaux. Refuser une limite projet de quatre. Avec une limite projet de deux, autoriser la transmission du niveau un au niveau deux par un agent habilité et refuser le niveau trois.
- Porter la limite du projet à trois. Restreindre l’agent du niveau un à un seul niveau supplémentaire. Vérifier que la branche reste limitée au niveau deux, même si le bénéficiaire demande à déléguer à son tour.

## E39

[D39](01-decisions.md#d39) · **Propriété et partage sans révélation du secret**

- Enregistrer une clé fictive chiffrée pour chacun des quatre niveaux de propriété. Autoriser un même projet à utiliser plusieurs clés et vérifier que chaque propriétaire peut consulter les consommations associées à sa clé.
- Avec un fournisseur simulé, vérifier qu’un agent autorisé obtient le résultat via une référence et que le secret fictif est absent des réponses au bénéficiaire, des journaux, de la file et des reçus.
- Vérifier le refus en cas de restriction de modèle ou de budget épuisé. Révoquer un partage et vérifier que les nouveaux appels avec cette référence sont refusés avant tout contact fournisseur. Les autres autorisations indépendantes restent valides.

## E40

[D40](01-decisions.md#d40) · **Sélection de la clé et maîtrise de la facturation**

- Pour un fournisseur simulé, configurer des clés par défaut distinctes en test et en production. Sans référence explicite, vérifier que chaque environnement utilise uniquement sa clé. Avec une référence autorisée différente, vérifier que seule cette clé est utilisée et imputée.
- Garder une clé par défaut valide et demander explicitement une clé interdite, indisponible ou sans budget. Vérifier le refus sans appel avec la clé par défaut.
- Sans référence explicite, retirer la clé par défaut puis tester un défaut dont le budget est épuisé. Vérifier que la présence d’une autre clé autorisée ne déclenche aucun basculement.

## E41

[D41](01-decisions.md#d41) · **Changement de clé pendant l’attente**

- Enregistrer une demande avec la clé par défaut A, remplacer le défaut par B puis enregistrer une deuxième demande. Avec un fournisseur simulé, vérifier que la première utilise A et la seconde B. Vérifier que la file SQLite contient les références sans les secrets fictifs.
- Répéter en révoquant A avant exécution puis, séparément, en retirant les droits, en rendant A indisponible et en épuisant son budget. Pour chaque cas, vérifier le refus de la première demande avant tout appel et l’absence de transfert de sa dépense vers B.

## E42

[D42](01-decisions.md#d42) · **Rotation sans changement de compte**

- Avec un fournisseur simulé, mettre une demande en file sous la version 1. Confirmer le même compte et activer la version 2. Vérifier que la demande utilise la version 2 sans changement de référence, de configuration cliente ou de budget. Vérifier que les métadonnées permettent de retrouver la version utilisée sans exposer de secret.
- Retirer une permission avant l’exécution et vérifier le refus malgré la rotation réussie.
- Simuler un compte différent puis un compte indéterminé. Vérifier la création d’une référence distincte et l’absence de transfert des demandes en attente, même si leur ancienne référence est devenue inutilisable.

## E43

[D43](01-decisions.md#d43) · **Vérification du compte de facturation**

- Simuler deux identifiants de facturation identiques. Vérifier que le renouvellement courant aboutit sans réglage avancé ni intervention administrative.
- Simuler une vérification automatique indisponible. Vérifier qu’un justificatif vérifié fourni par un propriétaire autorisé permet de confirmer le compte et qu’un simple appel réussi ne suffit pas.
- En cas de doute persistant ou de divergence, vérifier que la référence initiale reste inchangée et qu’une nouvelle référence est créée. Refuser toute activation d’une clé invalide.
- Vérifier que l’audit de chaque validation contient la méthode, la date et le responsable sans révéler la clé.

## E44

[D44](01-decisions.md#d44) · **Suppression des anciennes valeurs secrètes**

- Simuler un renouvellement réussi sans option de conservation. Vérifier que l’ancienne valeur est supprimée du coffre, que la nouvelle reste active et que les métadonnées subsistent sans secret. La seule suppression locale ne doit pas produire de confirmation de révocation chez le fournisseur.
- Avec une durée autorisée et configurée avant le renouvellement, vérifier que l’ancienne valeur reste chiffrée et inutilisée pour les demandes courantes. Avancer l’horloge de test et vérifier sa suppression automatique à l’échéance.
- Répéter avec une compromission puis une révocation pendant la période de conservation. Dans les deux cas, vérifier la suppression immédiate de l’ancienne valeur sans attendre l’échéance.

## E45

[D45](01-decisions.md#d45) · **Suivi de la révocation chez le fournisseur**

- Sans autorisation explicite ou avec un fournisseur simulé incompatible, vérifier le rappel au propriétaire et l’absence de demande automatique. Enregistrer une déclaration manuelle et vérifier qu’elle ne vaut pas confirmation du fournisseur.
- Avec autorisation et fournisseur simulé compatible, vérifier qu’aucune révocation ne part avant la fin du délai de retour arrière. Vérifier ensuite que la demande cible l’ancienne version et que la confirmation du fournisseur est historisée.
- Simuler un échec. Vérifier que le propriétaire reçoit une alerte, que la révocation reste non confirmée et que la durée de conservation de l’ancien secret ne change pas.

## E46

[D46](01-decisions.md#d46) · **Blocage partagé en cas de suspicion**

- Simuler deux projets partageant une clé et disposant chacun d’une autre clé indépendante. Signaler une suspicion. Vérifier le refus des nouvelles demandes ciblant la clé, le blocage des demandes en attente et l’absence de basculement. Vérifier que les demandes distinctes visant les autres clés continuent.
- Vérifier l’alerte immédiate du propriétaire, la notification des deux projets et la trace de l’incident sans secret.
- Avec un fournisseur simulé compatible et une autorisation couvrant les incidents, vérifier la demande de révocation sans attendre la fin du délai de retour arrière. Si le fournisseur est incompatible ou si l’autorisation couvre uniquement les renouvellements, vérifier la procédure manuelle et le maintien du blocage local.

## E47

[D47](01-decisions.md#d47) · **Reprise indépendante par projet**

- Après remplacement sécurisé de la clé partagée par deux projets, vérifier qu’aucune demande ne repart spontanément. Dans le premier projet, reprendre une sélection, annuler une demande et en maintenir une autre en attente. Vérifier que le second projet reste bloqué jusqu’à sa propre confirmation.
- Dans le second projet, confirmer une reprise globale. Vérifier que les demandes jamais transmises et toujours autorisées partent une seule fois. Exclure un appel déjà transmis au résultat incertain et vérifier qu’il n’est pas rejoué.
- Après confirmation et avant départ, simuler séparément une référence invalidée, un droit retiré et un budget épuisé. Vérifier le refus de chaque demande concernée sans basculement.

## E48

[D48](01-decisions.md#d48) · **Vérification sans rejeu et résolution contrôlée**

- Simuler une coupure après transmission. Récupérer le résultat existant auprès du fournisseur simulé et vérifier qu’une seule inférence a été soumise.
- Simuler une facturation confirmée sans résultat récupérable. Répéter la vérification et contrôler que la dépense est imputée une seule fois et que l’absence de résultat reste visible.
- Si la vérification est impossible, vérifier que le statut reste incertain et qu’aucun rejeu automatique ne se produit. Tester la clôture avec conservation de l’historique puis, sur un autre dossier, l’avertissement suivi d’une autorisation explicite. Vérifier que les deux tentatives sont distinctes et liées à la même demande.

## E49

[D49](01-decisions.md#d49) · **Budget disponible et facturation incertaine**

- Pour un budget fictif de 100 €, avec 70 € confirmés et 10 € réservés, vérifier que le disponible est de 20 €. La clôture de la demande seule ne libère pas la réserve.
- Depuis cet état initial, confirmer 8 € de frais. Vérifier 78 € confirmés, aucune réserve et 22 € disponibles, même après réception répétée de la confirmation. Dans un scénario distinct, confirmer l’absence de frais et vérifier 30 € disponibles.
- Simuler une incertitude prolongée. Vérifier la notification et la politique du projet. Refuser une libération manuelle sans permission, puis vérifier qu’une libération autorisée est auditée et laisse la facturation incertaine.

## E50

[D50](01-decisions.md#d50) · **Réservation indépendante par tentative**

- Avec 100 € alloués, 85 € consommés et 10 € réservés pour un appel incertain, vérifier qu’une nouvelle tentative estimée à 10 € est bloquée avant transmission avec un manque de 5 €. La réserve initiale reste intacte.
- Avec 110 € alloués et les mêmes montants, vérifier que l’autorisation prévue en D48 permet une seconde réserve de 10 €. Un abandon avant transmission libère uniquement cette seconde réserve.
- Si les deux appels sont transmis et facturés 10 € chacun, vérifier un total de 105 € consommés. Si le premier est confirmé gratuit et le second facturé 10 €, vérifier 95 € consommés. Dans les deux cas, aucune réserve ne subsiste.

## E51

[D51](01-decisions.md#d51) · **Coffre local interchangeable**

- Avec un trousseau simulé, enregistrer un secret fictif et vérifier que la valeur transmise à SQLite est chiffrée et que la clé maîtresse reste hors de la base. Vérifier la restitution au fournisseur simulé pour un appel autorisé sans service externe.
- Rendre la clé maîtresse indisponible et vérifier que le coffre ne restitue aucun secret et ne crée aucune copie en clair.
- Simuler une migration vers un second coffre. Vérifier que les mêmes références et autorisations fonctionnent sans changement côté client et qu’un accès refusé avant migration reste refusé.

## E52

[D52](01-decisions.md#d52) · **Disponibilité avec coffre verrouillé**

- Simuler un démarrage avec coffre verrouillé. Vérifier qu’une demande locale indépendante et autorisée aboutit et que la même demande est refusée si les contrôles d’accès sont indisponibles.
- Vérifier le refus explicite par défaut d’une demande nécessitant un secret, sans appel fournisseur ni changement de route.
- Avec attente limitée activée, tester un déverrouillage avant et après le délai, ainsi qu’un retrait de droits pendant l’attente. Seule la demande encore valide et autorisée peut partir après revalidation.

## E53

[D53](01-decisions.md#d53) · **Relais planifié et personnalisable**

- Avec une horloge simulée, programmer l’expiration de A et l’activation de B au même instant. Vérifier qu’une nouvelle demande sans sélection explicite utilise A juste avant l’échéance et B dès l’échéance. Tous les autres paramètres restent identiques. Une erreur avant l’échéance ne déclenche pas B.
- Tester séparément les changements autorisés de fournisseur, modèle, protocole API, authentification, réseau et budget. Vérifier qu’un changement non autorisé ne prend pas effet.
- Avec deux références fournisseur distinctes, vérifier qu’une demande en file liée à A expirée et une nouvelle demande ciblant explicitement A ne sont pas redirigées vers B. Vérifier séparément le renouvellement sous la même référence selon E42.

## E54

[D54](01-decisions.md#d54) · **Déverrouillage configurable par serveur**

- Avec un trousseau simulé, vérifier qu’en mode manuel le démarrage seul ne déverrouille pas le coffre. En mode session, tester une session non autorisée puis une session autorisée. En mode automatique, vérifier que le service tente le déverrouillage au démarrage uniquement après activation explicite.
- Simuler un refus d’accès. Vérifier le verrouillage, la notification à l’administrateur, le fonctionnement partiel selon E52 et la trace de chaque tentative sans secret.
- Qualification à réaliser sur le Mac Studio avec des secrets fictifs. Vérifier séparément le démarrage du système et du service après coupure, puis l’accès au coffre sans session ouverte. Vérifier l’absence de clé maîtresse en clair dans la configuration et les journaux.

## E55

[D55](01-decisions.md#d55) · **Restauration indépendante du trousseau d’origine**

- Sur une autre machine privée d’accès au trousseau d’origine, vérifier que la sauvegarde seule ou un code erroné ne permet pas de déchiffrer les secrets fictifs. Restaurer avec le code valide et vérifier les références et les autorisations auprès d’un fournisseur simulé.
- En mode collectif, vérifier l’échec sous le seuil configuré puis la réussite avec le nombre requis de responsables distincts.
- Renouveler la clé maîtresse sur la cible et vérifier que les secrets restaurés restent utilisables. Contrôler que l’historique indique le résultat des opérations sans exposer de secret ni de code.

## E56

[D56](01-decisions.md#d56) · **Réactivation sélective après restauration**

- Sauvegarder une clé fictive partagée par deux projets, retirer ensuite le droit du premier et restaurer la sauvegarde. Avec une clé toujours valide chez le fournisseur simulé, vérifier que seul le second projet retrouve son accès après vérification des droits actuels.
- Simuler une révocation, une expiration, un départ du propriétaire, une indisponibilité du fournisseur et des droits invérifiables. Vérifier le blocage des clés révoquées, la désactivation des clés expirées et l’absence de réactivation avant validation dans les autres cas.
- Vérifier qu’une demande locale indépendante et autorisée reste possible pendant les vérifications.

## E57

[D57](01-decisions.md#d57) · **Récupération des changements postérieurs à une sauvegarde**

- Après une sauvegarde fictive, révoquer une clé puis retirer un droit à un utilisateur. Restaurer avec un journal indépendant complet, vérifié et à jour. Vérifier que les deux changements sont appliqués avant toute réactivation et que le journal ne contient aucune valeur secrète.
- Répéter sans journal, avec une lacune intermédiaire, avec un journal altéré puis avec une copie intacte mais antérieure au retrait du droit. Vérifier qu’aucun accès incertain n’est réactivé automatiquement et qu’une révocation connue reste effective.

## E58

[D58](01-decisions.md#d58) · **Fonctionnement pendant une interruption de synchronisation**

- Simuler un NAS indisponible dans chaque mode. Vérifier l’alerte, la journalisation locale, la poursuite des inférences autorisées et l’effet immédiat d’une révocation, d’une suspension et d’une réduction de droits.
- Demander une extension de droits et une hausse de budget autorisées. Vérifier leur application en mode standard et leur maintien en attente sans effet sur les droits ni le budget en mode strict.
- Rétablir le support et vérifier la resynchronisation automatique des événements, en distinguant les demandes différées des modifications effectives. Simuler séparément une perte du serveur avant resynchronisation et appliquer E57.

## E59

[D59](01-decisions.md#d59) · **Revalidation et rapport de reprise**

- Après resynchronisation, appliquer une hausse de budget approuvée et toujours valide. Répéter la reprise et vérifier que le montant ne change pas une seconde fois.
- Simuler séparément une expiration, une révocation des droits du demandeur, une nouvelle interdiction et un budget insuffisant. Vérifier le refus de chaque demande et le maintien des restrictions récentes.
- Simuler un conflit encore admissible avec une modification récente. Vérifier qu’aucune modification ne prend effet avant confirmation. Contrôler que chaque projet retrouve uniquement ses propres résultats dans son rapport, y compris les refus, doublons et interventions requises.

## E60

[D60](01-decisions.md#d60) · **Expiration des modifications différées**

- Avec une horloge simulée, différer deux modifications de types différents. Vérifier que seule celle visée par une durée projet plus courte expire avant la limite du serveur. Vérifier qu’un projet ne peut pas allonger cette limite.
- Faire expirer une approbation avant l’échéance de la demande et vérifier que celle-ci ne peut plus être appliquée.
- Laisser expirer une demande pendant la panne. Vérifier son refus automatique, la trace du motif et la notification au demandeur. Resynchroniser le journal et vérifier que la modification reste sans effet.

## E61

[D61](01-decisions.md#d61) · **Choix du modèle et compatibilité**

- Configurer deux projets avec des modèles par défaut différents. Soumettre la même tâche sans sélection particulière et vérifier que chaque projet utilise son propre choix sans activer la sélection automatique.
- Rejouer avec un fournisseur simulé une demande existante qui précise un alias. Vérifier que la cible reste inchangée. Tester séparément un choix explicite, un réglage par agent, par environnement et par tâche, puis une demande de sélection par capacités.
- Rendre le modèle explicitement demandé indisponible puis interdit. Vérifier une erreur sans appel de substitution. Vérifier qu’aucun mode ne contourne les restrictions de confidentialité, les droits ou le budget.

## E62

[D62](01-decisions.md#d62) · **Priorité entre la tâche et l’agent**

- Configurer quatre modèles simulés distincts. Vérifier que le choix explicite prime dans les deux ordres. Sans choix explicite, vérifier que la tâche prime par défaut et que l’agent prime après inversion.
- Retirer les réglages de tâche et d’agent et vérifier que le modèle du projet est conservé. Vérifier qu’aucun ordre ne permet de contourner les contraintes obligatoires ou de remplacer silencieusement un choix explicite interdit.

## E63

[D63](01-decisions.md#d63) · **Remplacement sans modification de l’agent**

- Simuler le retrait du modèle associé à un alias, puis un modèle ne prenant pas en charge le JSON strict. Sans alternative, vérifier le refus motivé avant tout appel.
- Configurer dans CortexMux un premier remplaçant incompatible, un deuxième interdit par la politique de confidentialité et un troisième compatible et autorisé. Rejouer la même requête sur un fournisseur simulé sans changer l’agent. Vérifier que seul le troisième reçoit la demande.
- Retirer la dernière alternative autorisée et vérifier le refus sans appel. Vérifier qu’aucune substitution silencieuse ne modifie un choix explicite.

## E64

[D64](01-decisions.md#d64) · **Redirections serveur et projet**

- Simuler un retrait confirmé. Tester séparément une règle serveur autorisée pour deux projets et une règle propre à un projet. Sans modifier les agents, vérifier la cible appelée et les deux identifiants dans la réponse et l’audit.
- Vérifier le refus sans règle applicable, avant la date d’activation et hors du périmètre prévu. Vérifier qu’une règle serveur ne contourne ni une interdiction du projet ni son budget.
- Simuler une panne temporaire puis un refus d’autorisation. Vérifier qu’aucun appel au modèle de remplacement ne part.

## E65

[D65](01-decisions.md#d65) · **Héritage lisible des redirections**

- Pour un modèle retiré, configurer la cible A sur le serveur. Vérifier qu’un projet en mode hérité utilise A, qu’un projet personnalisé utilise sa cible B et qu’un projet ayant désactivé la règle ne déclenche aucun appel.
- Remplacer A par C sur le serveur. Seul le projet en mode hérité doit suivre ce changement. Interdire ensuite B et vérifier le refus sans appel à C.
- Pour chaque cas, vérifier que le responsable peut identifier la règle appliquée et son origine sans reconstituer manuellement la chaîne d’héritage.

## E66

[D66](01-decisions.md#d66) · **Origine de la valeur visible dès la vue principale**

- Vérifier que la valeur effective et le libellé « Origine de la valeur » sont lisibles sans ouvrir la vue avancée. Distinguer une valeur définie par le projet, héritée du serveur ou imposée par celui-ci, même si les valeurs affichées sont identiques.
- Modifier un réglage hérité, changer ensuite la valeur serveur et sélectionner Rétablir. Vérifier que la valeur serveur actuelle et son origine apparaissent ensemble.
- Vérifier qu’un réglage imposé porte un cadenas et une explication textuelle, sans action de modification. Vérifier que l’origine d’une référence de clé ne révèle aucun secret.

## E67

[D67](01-decisions.md#d67) · **Configuration effective sans réplication et simulation**

- Définir trois paramètres au serveur, créer un projet et deux tâches. Ouvrir les fiches sans lancer de simulation. Vérifier les trois valeurs et leurs origines, avec zéro enregistrement local de configuration.
- Modifier un paramètre au projet, puis ce même paramètre dans une seule tâche. Vérifier une exception au projet, une dans cette tâche et aucune dans l’autre. Modifier à nouveau l’exception sans créer de doublon.
- Modifier un autre paramètre au serveur. Vérifier sa propagation sans écriture chez les descendants. Rétablir le premier paramètre dans la tâche puis dans le projet. Vérifier la suppression de chaque exception et le retour successif aux valeurs et origines actuelles du projet puis du serveur.
- Vérifier qu’une désactivation explicite reste distincte de l’absence de règle et qu’une contrainte imposée ne peut être contournée.
- À contexte identique, comparer cible prévue, origines et motifs de refus depuis l’interface, la CLI et l’API. Vérifier l’absence d’appel fournisseur, de transmission de contenu, d’inférence en file et de consommation de tokens. Retirer un droit après simulation et vérifier le refus à l’exécution.

## E68

[D68](01-decisions.md#d68) · **Stabilité du modèle choisi explicitement**

- Configurer Qwen sur le projet et Gemma sur un agent, sans règle de tâche prioritaire. Garder un second agent sans exception. Faire passer le projet à Gemma puis à Qwen. Vérifier que le premier conserve Gemma, son unique enregistrement et l’origine « Agent » à chaque étape. Le second suit le projet sans créer de ligne locale.
- Répéter en sélectionnant « Rétablir » pendant que les deux niveaux affichent Gemma. Vérifier que l’origine passe immédiatement à « Projet », que la ligne locale disparaît et que le retour du projet à Qwen s’applique désormais aux deux agents.

## E69

[D69](01-decisions.md#d69) · **Portée du verrouillage et voyants du tableau de bord**

- Verrouiller uniquement l’extraction de Blaise sur une version simulée. Changer de modèle pour un prompt libre et pour une autre tâche du même agent. Vérifier que seule l’extraction reste liée à la version qualifiée. Tester séparément un verrouillage de l’agent entier.
- Changer le modèle parent. Vérifier le voyant orange, son libellé, les deux modèles, l’origine et le lien vers le bon réglage. Vérifier que la tâche continue avec sa cible qualifiée encore disponible.
- Modifier l’alias ou configurer une redirection vers une version différente. Vérifier qu’aucune substitution ne part sans validation. Simuler une panne temporaire puis un retrait confirmé. Seul le retrait justifie le libellé « Modèle retiré ». Vérifier le voyant rouge, le lien vers le projet et le blocage de la tâche verrouillée sans interruption des tâches indépendantes.

## E70

[D70](01-decisions.md#d70) · **Acquittement limité au changement examiné**

- Examiner les configurations puis reporter. Vérifier que le voyant orange et le verrouillage persistent. Choisir « Conserver le modèle actuel » et vérifier que seule cette alerte disparaît, sans perte d’historique.
- Modifier de nouveau le modèle parent et vérifier le retour du voyant orange. Simuler le retrait du modèle verrouillé et vérifier que l’ancien acquittement ne masque pas le voyant rouge avant résolution.

## E71

[D71](01-decisions.md#d71) · **GUID permanent et nom lisible du tunnel**

- Créer deux clés dont les noms générés entrent en collision. Vérifier les GUID distincts et le suffixe du second nom. Vérifier que les relations SQLite reposent sur le GUID, même avec des noms contenant plusieurs traits de soulignement.
- Exécuter deux fois le même job simulé. Vérifier que le GUID de la clé reste stable et que les identifiants d’exécution diffèrent. Vérifier que ni le nom ni le GUID ne permettent de s’authentifier.
- Simuler un changement de chemin réseau autorisé. Vérifier que le projet peut identifier le tunnel et le chemin effectivement emprunté sans déduire le transport du nom ni exposer le secret.

## E72

[D72](01-decisions.md#d72) · **Attente et basculement avant transmission**

- Avec une horloge et des fournisseurs simulés, vérifier que la demande reste en file sans appel pendant la panne. Rétablir la cible avant expiration et vérifier un seul envoi après revalidation. Dans un second scénario, rétablir la cible après expiration et vérifier le refus explicite sans envoi tardif.
- Configurer une alternative autorisée et un délai inférieur au délai maximal. Vérifier qu’aucun basculement ne survient avant ce seuil et que l’alternative admissible reçoit ensuite un seul appel. Le retour de la cible initiale ne déclenche aucun doublon.
- Vérifier l’absence de substitution pour une cible verrouillée ou imposée, une destination cloud interdite, une clé incompatible, un droit retiré ou un budget insuffisant. Exclure du mécanisme les appels déjà transmis au résultat incertain.

## E73

[D73](01-decisions.md#d73) · **Délestage sans nœud supplémentaire**

- Simuler un seul serveur avec une file locale saturée et un fournisseur externe fictif. Sans activation, vérifier qu’aucun appel externe ne part même si le basculement sur panne est activé.
- Autoriser le délestage de Qwen4 vers OpenAI. Vérifier qu’aucun appel externe ne précède le seuil, qu’une seule cible exécute la demande et qu’une place libérée ensuite en local ne provoque aucun doublon.
- Vérifier le maintien en file locale en cas de verrouillage, de choix explicite, de restriction locale, de clé non autorisée ou de dépassement du plafond de coût. Exclure les demandes déjà transmises.

## E74

[D74](01-decisions.md#d74) · **Facturation du délestage et maintien en file locale**

- Admettre une demande locale avec délestage autorisé et clé cloud par défaut A. Remplacer le défaut par B avant le seuil. Vérifier que la file conserve uniquement la référence A sans secret et que seul A est utilisé si tous les contrôles aboutissent.
- Simuler séparément une référence absente ou révoquée, un retrait de permission, une indisponibilité du fournisseur avant envoi, un budget insuffisant et un dépassement du plafond. Vérifier que B ne prend jamais le relais et que la demande reste exécutable localement une seule fois avant expiration.
- Si le délai expire sans exécution, vérifier le refus sans départ tardif. Si l’appel cloud a déjà été transmis et que son résultat est incertain, vérifier l’absence de rejeu local automatique.

## E75

[D75](01-decisions.md#d75) · **Réservation concurrente au seuil de délestage**

- Avec 0,10 € disponibles, mettre en file trois demandes de priorités décroissantes estimées à 0,08 €, 0,05 € et 0,04 €. Vérifier que l’attente initiale ne réserve rien. Au même seuil, simuler deux traitements concurrents sur la même base SQLite. Vérifier qu’une seule réservation de 0,08 € est créée pour la demande prioritaire, que le disponible vaut 0,02 € et que les deux autres demandes conservent leur place locale.
- Avec 0,10 € disponibles et deux demandes de 0,08 € chacune, vérifier que les traitements concurrents ne peuvent pas engager deux fois le même solde. Confirmer 0,06 € de frais pour l’unique appel simulé et vérifier que le disponible passe à 0,04 € sans double imputation.

## E76

[D76](01-decisions.md#d76) · **Première demande admissible dans le budget**

Avec 0,05 € disponibles, présenter trois demandes admissibles par priorité décroissante, estimées à 0,08 €, 0,05 € et 0,02 €. Vérifier que seule la deuxième est déléguée, que le disponible tombe à zéro et que les deux autres conservent leur ordre et leurs priorités locales. Répéter avec 0,01 € et vérifier qu’aucun appel externe ne part.

## E77

[D77](01-decisions.md#d77) · **Motif visible sur toutes les interfaces**

Simuler un routage local normal, un maintien en local pour budget insuffisant, un modèle verrouillé et un délestage après dépassement du seuil. Pour chaque demande, vérifier sans configuration supplémentaire la cohérence du modèle demandé, de la destination et du motif dans le tableau de bord, la CLI, l’API et l’historique. Si la destination évolue après simulation, vérifier que le suivi affiche la décision effective.

## E78

[D78](01-decisions.md#d78) · **Estimation dynamique du temps d’attente**

- Avec une horloge simulée et sans historique comparable, vérifier que la position et le temps écoulé restent visibles avec « Estimation indisponible ».
- Avec des mesures fictives comparables, simuler une demande prioritaire puis la fin d’une génération d’image. Vérifier la réévaluation de la fourchette et la cohérence des valeurs dans l’administration, la CLI et l’API au même instant.
- Simuler une attente estimée supérieure au seuil de délestage alors que le temps écoulé reste inférieur au seuil. Vérifier qu’aucun départ cloud anticipé ne se produit.

## E79

[D79](01-decisions.md#d79) · **Parallélisme conditionné par la qualification et les ressources**

- Simuler une génération MFLUX active et une demande oMLX partageant la mémoire du Studio. Sans qualification commune, vérifier que la demande locale attend même si la mémoire semble suffisante. Un appel cloud indépendant autorisé peut partir.
- Avec une qualification fictive et des ressources suffisantes, vérifier que les deux tâches locales peuvent se chevaucher. Répéter en simulant une pression mémoire excessive avant le second départ. Vérifier que la seconde tâche attend sans interrompre la première.
- Vérifier que deux générations MFLUX restent séquentielles par défaut. Les simulations ne qualifient aucune combinaison réelle sur le Mac Studio.

## E80

[D80](01-decisions.md#d80) · **Qualification guidée du parallélisme**

- Avec des moteurs simulés, vérifier que l’ouverture du tableau de bord et la sélection de deux modèles ne démarrent aucun test. Après lancement explicite, comparer les deux modes avec les mêmes entrées synthétiques.
- Vérifier les mesures et l’écart de durée dans le rapport. Vérifier l’affichage des quatre états à partir de résultats fictifs et de l’absence de test.
- Avec un rapport favorable sans autorisation, vérifier que les demandes courantes restent séquentielles. Après autorisation, rouvrir la base SQLite et vérifier que le serveur retrouve le rapport et la décision, puis contrôle encore les ressources disponibles avant tout départ simultané.

## E81

[D81](01-decisions.md#d81) · **Requalification ciblée après changement de modèle**

- Simuler trois paires autorisées A+B, A+C et B+C. Changer la version de A, puis répéter depuis l’état initial avec sa seule quantification modifiée. Vérifier que seules A+B et A+C portent le voyant orange « À requalifier » et repassent en séquentiel. B+C conserve son autorisation.
- Vérifier que les rapports initiaux et les caractéristiques testées restent consultables et qu’aucun test ne démarre automatiquement. Requalifier et autoriser A+B selon E80. Vérifier que A+C reste en attente de requalification.

## E82

[D82](01-decisions.md#d82) · **Versions des moteurs et accès au redémarrage**

- Simuler une mise à jour d’oMLX puis, séparément, de MFLUX. Vérifier que seules les combinaisons utilisant le moteur modifié passent à « À requalifier » et restent séquentielles. Vérifier la conservation des anciens rapports avec les versions et l’absence de test automatique.
- Avec un gestionnaire de services simulé, vérifier qu’un administrateur du serveur peut demander un redémarrage depuis l’interface. Refuser toute tentative sans ce droit, y compris en accès direct à l’opération côté serveur, sans solliciter le gestionnaire.
- Vérifier qu’un redémarrage à versions et configuration inchangées ou une modification d’affichage préserve les qualifications.

## E83

[D83](01-decisions.md#d83) · **Redémarrage progressif sans perte de la file**

- Avec un moteur simulé occupé, demander un redémarrage. Vérifier que les nouveaux départs vers ce moteur sont suspendus, que les demandes restent dans SQLite et qu’un service indépendant continue à traiter ses demandes.
- Simuler une inférence bloquée. Vérifier l’alerte administrative et l’absence d’arrêt forcé. Terminer l’inférence et vérifier que le redémarrage intervient seulement après la fin des travaux actifs.
- Vérifier les contrôles de disponibilité, de version et de modèles avant reprise. Retirer un droit pendant la maintenance et vérifier que seules les demandes encore admissibles reprennent une fois chacune. Vérifier qu’aucun appel au résultat incertain n’est rejoué.

## E84

[D84](01-decisions.md#d84) · **Récupération limitée après échec du redémarrage**

- Avec un gestionnaire simulé et une horloge contrôlée, maintenir le service en démarrage puis dans un état incertain. Vérifier les contrôles périodiques et l’absence de commande supplémentaire, même après le délai de récupération.
- Simuler un arrêt confirmé. Vérifier qu’une seule nouvelle tentative part après le délai et qu’un succès déclenche les contrôles de reprise de D83. En cas d’échec persistant, répéter les contrôles et vérifier qu’aucune troisième commande automatique ne part.
- Vérifier le maintien en maintenance, l’alerte, la conservation des demandes non expirées et la disponibilité des services indépendants. Contrôler les informations du diagnostic, l’absence de secret fictif dans les journaux affichés et les droits sur la commande manuelle.

## E85

[D85](01-decisions.md#d85) · **Activité réelle du moteur avant maintenance**

- Avec une file vide, simuler une inférence externe puis un chargement externe. Vérifier le voyant orange, l’absence de redémarrage et l’alerte en cas d’attente prolongée, sans arrêt forcé.
- Simuler un état inconnu. Vérifier que la maintenance reste différée sans attribuer à tort une activité externe. Confirmer ensuite l’inactivité avec un modèle toujours chargé en mémoire. Vérifier la reprise automatique de la procédure et un seul départ du redémarrage demandé.

## E86

[D86](01-decisions.md#d86) · **Reprise automatique après activité externe**

- Simuler une inférence puis un chargement hors file. Vérifier la suspension des départs concernés, la conservation des priorités, le maintien des appels indépendants et l’absence de délestage déclenché par la seule détection. Vérifier séparément le respect de D73 si un délestage est autorisé.
- Vérifier les indications du tableau de bord avec et sans modèle identifiable et l’alerte en cas d’activité prolongée.
- Faire expirer une demande pendant l’attente. Simuler un état incertain puis une inactivité confirmée. Vérifier qu’aucun départ n’a lieu pendant l’incertitude et que seules les demandes encore admissibles reprennent automatiquement, une seule fois et sans validation humaine.

## E87

[D87](01-decisions.md#d87) · **Deux contrôles consécutifs avant reprise ou maintenance**

- Avec une horloge et un moteur simulés, tester séparément la reprise de la file et le redémarrage demandé. Vérifier qu’un seul constat d’inactivité ou deux constats trop rapprochés ne déclenchent aucune action. Après le délai et la seconde confirmation, vérifier un seul déclenchement.
- Intercaler entre deux constats une inférence, un chargement puis, dans un autre scénario, une indisponibilité des statistiques. Vérifier dans chaque cas que deux nouvelles confirmations consécutives espacées sont nécessaires.
- Qualifier le délai sur le Mac Studio en observant les transitions entre chargements et inférences. Aucune durée chiffrée n’est validée à ce stade.

## E88

[D88](01-decisions.md#d88) · **Attente sans déchargement forcé**

- Simuler un moteur inactif qui conserve un modèle et signale une mémoire insuffisante. Même après deux confirmations d’inactivité, vérifier que les demandes concernées restent en file sans commande de déchargement ni redémarrage.
- Rendre la capacité suffisante sans décharger le modèle. Vérifier la réadmission des demandes encore admissibles sans doublon et l’absence de départ des demandes expirées.
- Distinguer un refus mémoire explicite avant exécution d’une interruption au résultat incertain. Vérifier qu’aucun rejeu automatique de cette dernière ne se produit.

## E89

[D89](01-decisions.md#d89) · **Réévaluation progressive après refus mémoire**

- Avec une horloge simulée et sans signal oMLX, vérifier les intervalles successifs, puis changer leur configuration dans l’administration et contrôler la nouvelle séquence. Vérifier le motif et l’heure affichés.
- Simuler un changement fiable avant le délai, puis au même instant que le contrôle périodique. Vérifier une seule admission possible, dans le respect des priorités. Couper les signaux et vérifier que le calendrier prend le relais.
- Vérifier qu’aucun déclencheur ne relance une demande expirée, déjà commencée ou au résultat incertain.

## E90

[D90](01-decisions.md#d90) · **Progression après une tentative anticipée**

- Simuler deux paliers successifs de 60 et 120 secondes. À 20 secondes, déclencher une tentative anticipée avec refus mémoire immédiat avant exécution. Sans autre signal et avec une échéance suffisamment lointaine, vérifier que le contrôle prévu à 60 secondes est annulé et que le suivant a lieu à 140 secondes.
- Rejouer le scénario avec un signal sans tentative. Vérifier que le contrôle reste fixé à 60 secondes et que le palier ne change pas.

## E91

[D91](01-decisions.md#d91) · **Maintien du dernier intervalle**

- Simuler un dernier intervalle de 120 secondes et une échéance à 300 secondes. Après un refus mémoire explicite avant exécution à zéro, puis à chaque contrôle, vérifier les tentatives à 120 et 240 secondes et l’expiration à 300 secondes sans tentative à 360 secondes.
- Avec un dernier intervalle de 45 secondes, simuler un nouveau refus anticipé à 20 secondes. Sans autre signal, vérifier le prochain contrôle à 65 secondes. Fixer l’échéance à 110 secondes et vérifier qu’aucune tentative ne part à cet instant, même en présence d’un signal fiable.

## E92

[D92](01-decisions.md#d92) · **Regroupement des signaux par demande**

- Avec un premier intervalle de 10 secondes et un contrôle prévu à 60 secondes, simuler un refus à zéro et des signaux fiables à 1, 2, 4 et 5 secondes. Vérifier une seule réévaluation à 10 secondes. Sans tentative, conserver le palier et le contrôle à 60 secondes.
- Faire coïncider le contrôle périodique et la fin du délai minimal. Vérifier une seule réévaluation. Répéter avec une échéance à cet instant et vérifier qu’aucune tentative ne part.
- Configurer le premier intervalle à 15 secondes et vérifier que le délai minimal suit ce réglage sans option supplémentaire.

## E93

[D93](01-decisions.md#d93) · **Admissions successives sur un même signal**

- Simuler quatre demandes admissibles de priorités distinctes sans mesure fiable de mémoire. Sur un même signal, vérifier que seule la plus prioritaire part avant la réponse d’admission.
- Confirmer son admission sans terminer l’inférence. Vérifier que la suivante peut partir si le parallélisme est autorisé et attend sinon.
- Simuler un refus mémoire explicite avant exécution. Vérifier la réévaluation des autres demandes et la conservation des priorités, paliers et dates de contrôle de celles qui restent sans tentative.

## E94

[D94](01-decisions.md#d94) · **Preuve de démarrage liée à la tentative**

- Simuler séparément un accusé explicite et un premier fragment de contenu vérifié. Chaque cas déclenche une réévaluation unique, même si d’autres fragments suivent. Vérifier que le bail reste actif.
- Refuser comme preuves le seul HTTP 200, le rôle assistant, une pulsation, un fragment vide, un modèle incorrect, une ancienne tentative et une activité globale. Sans preuve, attendre la fin ou un refus explicite.
- Après preuve valide, empêcher un second départ si les droits ont changé, si les ressources manquent ou si la combinaison n’est pas qualifiée. Vérifier le départ possible dans le cas autorisé.
- Couper la connexion sans confirmation finale. Conserver l’incertitude sans rejeu et vérifier l’absence de contenu dans l’audit.

## E95

[D95](01-decisions.md#d95) · **Cinq priorités distinctes**

- À droits suffisants, ancienneté et conditions égales, soumettre P4 à P0 en ordre inverse de priorité. Vérifier les départs P0, P1, P2, P3 puis P4 sans préemption.
- Vérifier qu’un agent sans droit d’urgence ne bénéficie jamais de P0, même après une longue attente. Contrôler les plafonds hérités et les deux priorités affichées dans CM09.
- Sous charge continue avec capacité disponible, vérifier la progression de P4 entre projets et la compatibilité des trois anciens libellés selon [D96](01-decisions.md#d96).

## E96

[D96](01-decisions.md#d96) · **Compatibilité des priorités**

- Avec des profils autorisés et sans plafond restrictif, vérifier les cinq cas du tableau D96. Pour un usage indéterminé, vérifier P2 en interactive et normale, P4 en arrière-plan.
- Simuler un agent déclarant un nom humain et un client sollicitant une urgence dans son texte. Vérifier que ces déclarations ne changent aucun rang.
- Limiter un profil humain à P2 et vérifier que la demande interactive reste plafonnée à P2. Vérifier le refus d’un client non autorisé et l’absence de conversion vers P0.

## E97

[D97](01-decisions.md#d97) · **Délais de promotion indépendants**

- Avec une horloge simulée et trois délais distincts, vérifier le rang juste avant et à chaque seuil successif depuis P4. Modifier un seul délai et vérifier que les deux autres intervalles restent inchangés.
- Vérifier l’arrêt à P2 pour un profil plafonné à P2 et à P1 pour un profil autorisé à demander P0 sans urgence explicite.
- Vérifier dans CM09 la conservation du rang initial, les changements du rang effectif et l’attente totale. Contrôler qu’une promotion ne préempte aucun travail et ne contourne aucun blocage mémoire.

## E98

[D98](01-decisions.md#d98) · **Départ protégé au plafond**

- Simuler un flux continu P1 et une demande plafonnée à P2. Vérifier juste avant le seuil puis au seuil que CM09 indique l’activation de la protection sans changement de rang ni préemption.
- Présenter deux demandes protégées admissibles et une urgence P0 autorisée. Vérifier le départ de P0, puis celui de la plus ancienne protégée avant les P1 ordinaires.
- Bloquer la plus ancienne en mémoire. Vérifier que les autres demandes admissibles avancent, sans tentative anticipée hors des règles D89 à D92. Revérifier les droits au départ.

## E99

[D99](01-decisions.md#d99) · **Attente mémoire au plafond**

- Simuler un seuil de dix minutes, deux minutes admissibles au plafond puis huit minutes bloquées en mémoire. Vérifier que la protection s’active à dix minutes sans transmission et que les autres demandes admissibles avancent.
- Prolonger le blocage au-delà du seuil. Vérifier le respect du calendrier D89 à D92 puis, une fois la demande admissible, son passage selon D98 sans double décompte ni rejeu incertain.

## E100

[D100](01-decisions.md#d100) · **Équité selon le temps moteur**

- Simuler trois projets à priorité et poids égaux, sans départ protégé ni garantie à servir. Pour 20, 3 et 8 requêtes ayant occupé le moteur respectivement 120, 480 et 90 secondes sur la période observée, favoriser le troisième projet.
- Faire varier uniquement les volumes de tokens et vérifier que le choix reste identique. Ajouter une attente mémoire avant exécution et vérifier que le temps moteur reste inchangé tandis que le compteur D99 progresse au plafond.
- Vérifier qu’une demande protégée admissible conserve son droit de passage D98 même si son projet a consommé davantage.

## E101

[D101](01-decisions.md#d101) · **Fenêtre glissante commune par moteur**

- À midi avec une fenêtre de 15 minutes, compter 60 secondes pour une exécution de 11 h 44 à 11 h 46 et 30 secondes pour une autre commencée à 11 h 59 min 30 s encore active. À 12 h 01, la première ne contribue plus.
- Rejouer le calcul à midi avec une fenêtre réglée à 20 minutes dans l’administration. Vérifier 120 et 30 secondes pour les deux projets, sans inclure les attentes en file ou en mémoire.

## E102

[D102](01-decisions.md#d102) · **Partage égal par inférence active**

- Simuler deux inférences de projets distincts sur le même moteur pendant 60 secondes simultanées. Vérifier 30 secondes par projet.
- Faire tourner A seul pendant 20 secondes puis A et B ensemble pendant 40 secondes. Vérifier 40 secondes pour A et 20 pour B.
- Sur 60 secondes communes, attribuer deux inférences à A et une à B. Vérifier 40 secondes pour A et 20 pour B. Une demande en file ne reçoit aucune part et ne change pas le diviseur.

## E103

[D103](01-decisions.md#d103) · **Tolérance pour un modèle chargé**

- À priorité et poids égaux, simuler deux projets ayant consommé 100 et 110 secondes. Seul le modèle du second est confirmé chargé. Vérifier la préférence pour le second si la marge couvre cet écart et le retour au premier si elle est réduite sous cet écart.
- Retirer la confirmation de présence en mémoire tout en conservant le dernier succès du second. Vérifier le retour à l’ordre d’équité.
- Vérifier que la préférence ne contourne ni la limite de lot, ni les urgences, ni les garanties minimales, ni un départ protégé admissible.

## E104

[D104](01-decisions.md#d104) · **Pourcentage plafonné**

- Avec les réglages d’essai de 15 % et 30 s, vérifier des marges de 0, 3, 15 et 30 s pour des références de 0, 20, 100 et 600 s pondérées.
- À 600 s, admettre la préférence à 630 s et la refuser à 631 s. À référence nulle, refuser tout écart positif. Rejouer les protections E103.
- À 100 s, ramener le pourcentage à 10 % dans l’administration et vérifier une marge de 10 s. Abaisser ensuite le plafond à 8 s et vérifier une marge de 8 s.

## E105

[D105](01-decisions.md#d105) · **Premiers essais sur le Mac Studio**

- Vérifier les réglages de départ de 15 % et 30 s pondérées et rejouer E103 et E104.
- Rejouer la même charge avec le même état initial, avec puis sans préférence pour un modèle chargé. Comparer les temps d’attente par projet et le nombre de changements de modèle. Documenter les écarts avant de proposer des valeurs de production.

## E106

[D106](01-decisions.md#d106) · **Dérogation par ressource physique**

- Simuler deux ressources avec les réglages communs de 15 % et 30 s. Pour une référence de 100 s pondérées, vérifier une marge de 15 s sur chacune.
- Régler uniquement la première à 10 % et 20 s. À référence identique, vérifier une marge de 10 s pour tous ses projets et de 15 s sur la seconde. Rejouer les protections E103.
- Supprimer la dérogation et vérifier que la première ressource reprend les réglages du serveur.

## E107

[D107](01-decisions.md#d107) · **Héritage indépendant du pourcentage et du plafond**

- Partir de 15 % et 30 s sur le serveur. Régler uniquement le plafond de la première ressource à 20 s et uniquement le pourcentage de la seconde à 10 %.
- Passer les valeurs globales à 12 % et 25 s. Après prise d’effet, vérifier que l’administration affiche 12 % hérités et 20 s propres à la première ressource, puis 10 % propres à la seconde et 25 s héritées.
- Pour des références de 100 et 300 s pondérées, vérifier des marges respectives de 12 et 20 s sur la première ressource, de 10 et 25 s sur la seconde.
- Sur la première ressource, fixer aussi le pourcentage à 8 %, puis supprimer uniquement la dérogation de plafond. Vérifier que le pourcentage reste à 8 % et que le plafond repasse à 25 s héritées.

## E108

[D108](01-decisions.md#d108) · **Prise d’effet dès la prochaine admission**

- Pendant une inférence d’un troisième projet, mettre en attente deux projets de même rang et de même poids, sans départ protégé ni limite de lot atteinte. À la prochaine sélection, leurs consommations pondérées valent 100 et 110 s. Seul le modèle du second est confirmé chargé.
- À horloge simulée et charge identiques, vérifier que le second passe avec 15 % et 30 s. Rejouer en abaissant le pourcentage global hérité à 5 % après les deux arrivées. Dès la prochaine admission, le premier doit passer car l’écart de 10 s dépasse la marge de 5 s.
- Rejouer avec 15 % et une dérogation locale abaissant le plafond à 5 s après les arrivées. Vérifier le même résultat. Dans les deux variantes, contrôler que l’inférence initiale se termine normalement et que le temps d’attente inclut toute la période précédant la modification.

## E109

[D109](01-decisions.md#d109) · **Premier seuil atteint dans un lot**

- Simuler des seuils de 5 demandes et 120 s de temps moteur. À conditions de D103 satisfaites, vérifier que la préférence reste possible après 4 demandes totalisant 119 s.
- Dans deux essais indépendants, vérifier le retour à l’ordre d’équité après 5 demandes totalisant 60 s puis après 3 demandes totalisant exactement 120 s.
- Faire passer le cumul de 110 à 130 s pendant la troisième inférence. Vérifier qu’elle se termine normalement et que la sélection suivante respecte l’ordre d’équité, y compris si celui-ci désigne le même modèle.

## E110

[D110](01-decisions.md#d110) · **Seuils des premiers essais sur le Mac Studio**

- Vérifier les réglages de départ de 5 demandes et 120 s, puis rejouer les cas limites de E109.
- À charge et état initial identiques, comparer ces réglages à une exécution sans préférence pour le modèle chargé. Relever les temps d’attente par projet, les changements de modèle et le seuil qui a mis fin à chaque lot limité par D109.

## E111

[D111](01-decisions.md#d111) · **Reprise de la préférence après un lot**

- Après chaque type de seuil de D109, simuler deux demandes écartées encore admissibles. Faire passer une urgence distincte. Vérifier que la préférence reste suspendue malgré cette première admission.
- Admettre ensuite une des deux demandes écartées selon l’ordre d’équité. Vérifier que la préférence redevient possible dès la sélection suivante sous les conditions de D103, même si la seconde demande attend encore.
- Rejouer en annulant toutes les demandes écartées avant la première sélection sans préférence. Vérifier qu’une seule sélection équitable suffit, même si elle retient le modèle déjà chargé.

## E112

[D112](01-decisions.md#d112) · **Identification de la demande écartée**

- Avec un ordre d’équité A, B, C, faire passer C grâce à la préférence. Vérifier que seule A est retenue pour D111. Si C était déjà première, vérifier qu’aucune demande n’est ajoutée.
- Si seule A a perdu une admission pendant le lot, faire passer B après le seuil grâce à un départ protégé. Tant que A reste admissible, vérifier que la préférence reste suspendue jusqu’à son admission.
- Dans une autre simulation, faire perdre à B une admission distincte alors qu’elle est première pendant le même lot. Vérifier que A et B sont retenues et que l’admission de l’une des deux après le seuil satisfait D111.

## E113

[D113](01-decisions.md#d113) · **Plafond individuel de reports par lot**

- Simuler un plafond de deux reports, sous les limites collectives de D109. Faire écarter A deux fois selon D112. Vérifier que B, simplement dépassée, conserve un compteur nul.
- Lorsque A revient en tête dans le même lot, vérifier que le modèle chargé ne peut plus lui prendre sa place, même dans la marge de D104. Rejouer avec un plafond de un et vérifier la protection dès le premier report.
- Vérifier qu’une urgence ou un départ protégé peut toujours passer avant A sans augmenter son compteur. Vérifier que les compteurs repartent de zéro au lot suivant.

## E114

[D114](01-decisions.md#d114) · **Deux reports par demande et par lot en essai**

- Vérifier les réglages de départ de deux reports, cinq demandes et 120 s de temps moteur cumulé. Rejouer E113 et vérifier que le troisième report est refusé même si les deux limites collectives restent éloignées.
- À charge et état initial identiques, comparer les plafonds de un, deux et trois reports en conservant les autres réglages. Relever les temps d’attente par projet et les changements de modèle.

## E115

[D115](01-decisions.md#d115) · **Dérogations indépendantes aux limites de lot**

- Partir de 5 demandes, 120 s et 2 reports sur le serveur. Régler la durée à 90 s sur la ressource A, puis le nombre de demandes à 4 et les reports à 1 sur B. Conserver C sans dérogation.
- Modifier les limites globales à 6 demandes, 150 s et 3 reports. Sur de nouveaux lots, vérifier pour tous les projets les limites de 6 demandes, 90 s et 3 reports sur A, de 4 demandes, 150 s et 1 report sur B et de 6 demandes, 150 s et 3 reports sur C.
- Supprimer uniquement la dérogation de reports sur B. Vérifier au lot suivant que B autorise 3 reports et conserve ses limites de 4 demandes et 150 s. Rejouer E109 et E113 avec ces valeurs.

## E116

[D116](01-decisions.md#d116) · **Modification des limites en cours de lot**

- Pendant une inférence, abaisser la durée héritée de 120 à 90 s. Laisser finir l’inférence avec un cumul de 100 s. Vérifier la suspension dès la sélection suivante. Relever la durée à 120 s et vérifier que D111 reste applicable.
- Dans un autre lot, après trois demandes favorisées, abaisser la limite locale de cinq à trois. Vérifier la suspension à la prochaine sélection sans remise à zéro des compteurs.
- Sous les seuils collectifs, abaisser de deux à un le plafond de reports après un report de A. Vérifier que A conserve sa place si elle revient en tête et que B, sans report, reste soumise aux règles habituelles.

## E117

[D117](01-decisions.md#d117) · **Réserve de mémoire pour le parallélisme**

- Simuler une combinaison qualifiée et autorisée, tous les autres contrôles satisfaits. Avec une réserve d’essai de 8 Gio, vérifier que le départ parallèle est possible pour une disponibilité estimée après lancement de 8 ou 9 Gio, mais différé à 7 Gio.
- Rejouer avec une mesure absente ou non fiable. Vérifier que la demande reste en file sans interruption du travail actif ni déchargement forcé. Une fois le moteur libre, vérifier que D117 ne bloque pas le départ séquentiel.
- Vérifier qu’une réserve suffisante ne permet pas de lancer en parallèle une combinaison non qualifiée ou non autorisée.

## E118

[D118](01-decisions.md#d118) · **Pourcentage et plancher de mémoire configurables**

- Avec 10 % et 8 Gio, vérifier des réserves de 8 Gio sur 64 Gio et de 12,8 Gio sur 128 Gio.
- Sur 64 Gio, abaisser uniquement le plancher à 4 Gio dans l’administration. Vérifier une réserve de 6,4 Gio. Relever ensuite uniquement le taux à 15 % et vérifier une réserve de 9,6 Gio.
- Avec 7 Gio disponibles estimés après lancement et les autres contrôles satisfaits, vérifier que seul le réglage intermédiaire permet le départ parallèle. Rejouer E117 en l’absence de mesure fiable.

## E119

[D119](01-decisions.md#d119) · **Réserve initiale sur le Studio**

- Simuler 64 Gio avec un taux de 10 % et un plancher de 8 Gio. Vérifier une réserve de 8 Gio et rejouer E117 et E118.
- Lors des essais autorisés, relever la pression mémoire et les départs différés en distinguant les limites du moteur des décisions de CortexMux.

## E120

[D120](01-decisions.md#d120) · **Double contrôle avant un départ parallèle avec oMLX**

- Simuler une combinaison qualifiée et autorisée avec une concurrence suffisante. Avec une réserve système de 8 Gio, 9 Gio disponibles après lancement et une charge moteur projetée de 50 Gio pour un plafond effectif de 50 Gio, vérifier que les deux contrôles passent sans ajouter la réserve du profil oMLX.
- Rejouer séparément avec 7 Gio disponibles puis avec un plafond moteur abaissé à 49 Gio. Chaque échec suffit à maintenir la demande en file pour une exécution séquentielle.
- Simuler un plafond absent, périmé ou de périmètre incompatible. Vérifier le même repli sans remplacer la mesure par zéro ou par une valeur tirée du profil.
- Avec les deux contrôles satisfaits, vérifier qu’une limite moteur de une requête simultanée interdit toujours un second départ sur ce moteur tant que la première requête est active.

## E121

[D121](01-decisions.md#d121) · **Réutilisation et invalidation des mesures mémoire**

- Avec une horloge simulée et une durée T, vérifier que deux consultations avant T sans changement de charge peuvent partager une mesure. À T, exiger une nouvelle lecture même si le cache vient d’être consulté.
- Rejouer avant T avec chacun des événements suivants séparément — chargement, déchargement, admission, refus mémoire. Vérifier que la prochaine décision de parallélisme exige une mesure actualisée.
- Simuler une réponse reçue après un événement mais contenant une mesure antérieure à celui-ci, puis une mesure d’âge inconnu et un échec de lecture. Dans chaque cas, vérifier le repli séquentiel sans réutiliser la mesure invalidée.

## E122

[D122](01-decisions.md#d122) · **Validité initiale d’une seconde**

- Simuler une mesure produite à 0 ms et reçue à 200 ms. Sans événement invalidant, vérifier qu’elle reste utilisable à 999 ms et expire à 1 000 ms, même après une lecture à 999 ms.
- Rejouer les invalidations de E121 avant la première seconde. Modifier ensuite la durée à 250 ms et vérifier que la mesure expire à 250 ms.
- Lors des essais autorisés sur le Studio, vérifier la cadence de mise à jour à la source. À charge identique, comparer le nombre de lectures et de replis séquentiels pour 250 ms, 1 s et 2 s.

## E123

[D123](01-decisions.md#d123) · **Lecture à la demande**

- Avec une horloge simulée, faire expirer puis invalider une mesure. Vérifier que CM04 ne demande aucune lecture à vide ni lorsqu’une limite de concurrence exclut déjà le départ parallèle.
- Rendre le départ parallèle envisageable sans mesure valide. Vérifier que CM04 interroge alors le moteur simulé avant de statuer. Rejouer E120 si la réponse reste inutilisable.

## Contraintes initiales à préserver

- Maintenir les modèles locaux du Studio et les clients existants, dont CortexMux Images.
- Le jeton historique ne doit ouvrir aucun accès aux nouvelles clés. Les secrets ne figurent ni dans les journaux, ni dans les reçus, ni dans les files.
- Pour les appels centralisés récurrents, le client doit pouvoir conserver uniquement son authentification CortexMux et une référence autorisée après enregistrement de la clé.
- Aucune sortie cloud pour les données strictement locales. Aucun repli implicite. Ne pas rejouer automatiquement une inférence au résultat incertain.
- Préserver le déclenchement manuel de Capucine, sans publication sociale. Valider isolation, coffre et audit minimal avant tout appel cloud réel.
