# Questions ouvertes

[Accueil](README.md) · 16 décembre 2026 · Phase 7

## Q89

**Si oMLX ne fournit pas de mesure fiable de mémoire disponible, comment sortir de l’attente après un refus mémoire explicite avant exécution ?**

Proposition — Conserver la demande en file et espacer les nouvelles tentatives autorisées jusqu’à son échéance, sans boucle rapide. Afficher le motif et la prochaine tentative. Exclure les appels interrompus ou au résultat incertain et respecter les restrictions de rejeu existantes.

## Arbitrages ultérieurs

- Vérifier les mesures et commandes réellement accessibles sur la version oMLX du Studio avant de prévoir un pilotage de la mémoire.

- Préciser la profondeur des sous-projets, le déplacement d’un projet et la résolution des conflits d’héritage. La limite suggérée de trois niveaux reste à confirmer.
- Préciser l’archivage des agents et le devenir des tâches lors de la fermeture d’un projet.
- Fixer les paramètres d’inscription, les durées des invitations et jetons, les priorités, les garanties et les plafonds chiffrés de délégation. Les nombres illustratifs ne constituent pas des réglages approuvés.
- Préciser les modalités de partage, de remplacement, de rotation et de révocation des clés fournisseurs. Qualifier le démarrage sans session et la restauration sur une nouvelle machine.
- Arrêter les politiques de données, le pilote Grok, l’audit, les tarifs inconnus, les cas de réservation complémentaires et les durées de conservation.
- Choisir la base de gestion, le contrat distant, la migration du jeton historique, le retour arrière et la qualification.

Les solutions du rapport initial, notamment SQLite séparé, trousseau macOS, API v3 et version 1.5.0, restent des propositions tant qu’elles ne sont pas validées individuellement.
