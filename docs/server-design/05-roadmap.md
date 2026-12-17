# Feuille de route de l’étude

[Accueil](README.md) · 16 décembre 2026

| Phase | Domaine | Progression |
|---|---|---|
| 1 | Vision et architecture générale | Orientations D01 à D12 validées |
| 2 | Utilisateurs, profils et authentification | Orientations D13 à D21 validées |
| 3 | Projets, environnements et agents | D22 à D38 validées, arbitrages complémentaires recensés |
| 4 | Gestion et partage des clés API | D39 à D50 validées |
| 5 | Chiffrement et sécurité du coffre | D51 à D60 validées |
| 6 | Fournisseurs, modèles et routage | D61 à D77 validées |
| 7 | Files et ressources matérielles | Mac Studio seul selon D73. D78 à D88 validées, Q89 ouverte sur les refus mémoire sans mesure fiable |
| 8 | Audit et traçabilité | Approfondir D16 et D19 à D21 |
| 9 | Consommations, quotas et budgets | Approfondir D17, D20 à D21 et D49 à D50 |
| 10 | Persistance et migrations de données | Appliquer D67 sans réplication des valeurs héritées |
| 11 | API, SDK et CLI | Approfondir D09 à D12 |
| 12 | Administration | Préciser les services pilotables et le redémarrage administratif selon D82 |
| 13 | Sauvegardes et récupération | À instruire |
| 14 | Migration et compatibilité | À instruire |
| 15 | Qualification et déploiement | À instruire |

## Jalons techniques proposés, sans autorisation d’exécution

1. **Cadrage** — Terminer les arbitrages, lever les contradictions, faire valider le cahier des charges et obtenir l’accord d’implémentation.
2. **Isolation** — Prouver la séparation des organisations, projets et environnements avec comptes et fournisseurs fictifs. Le jeton historique reste limité au local.
3. **Coffre et audit** — Valider la rotation, la révocation, la restauration, l’absence de fuite, la persistance des reçus et la séparation des actions administratives.
4. **Simulation** — Vérifier budgets concurrents, ordonnancement, non-rejeu des résultats incertains et compatibilité des clients existants.
5. **Pilote réel** — Uniquement sur autorisation distincte après validation des jalons précédents. Définir les données et le budget autorisés. Aucune publication sociale.
6. **Migration** — Valider le retour arrière et les contrôles de disponibilité avant une mise en service progressive.
