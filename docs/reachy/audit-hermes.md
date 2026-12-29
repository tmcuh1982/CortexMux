# Audit local de Hermes et de sa mémoire

17 décembre 2026 · Mac principal · Diagnostic en lecture seule

**Décision recommandée — conserver Hermes personnel et isoler le futur service domestique.** Les fichiers de mémoire native conviennent à quelques repères stables. Ils sont presque pleins et peuvent entrer dans le contexte avant le premier appel à un outil. Brancher directement un micro familial sur ce profil exposerait donc des données personnelles, même avec un connecteur agenda bien protégé.

## Inventaire vérifié

| Élément | Observation | Portée |
|---|---|---|
| Installation | Le lanceur ~/.local/bin/hermes pointe vers ~/.hermes/hermes-agent/.hermes/bin/hermes, Python embarqué 3.14.9 | Le dépôt local est propre, au tag v0.23.1, commit 3b42157858, identique au préfixe du tampon d’installation |
| Environnement secondaire | Les métadonnées du venv indiquent 0.20.6 | Ne pas s’y fier pour identifier le processus actif. Vérifier la version chargée avant toute mise à jour |
| Services macOS | Passerelle ai.hermes.gateway active, deux tâches de surveillance chargées dont hermes_backup_monitor | Aucun test de dialogue ni de restauration effectué |
| Réseau | Tailscale installé, état Running, machine locale en ligne | Aucun contrôle des droits intersites ni de la Belgique |
| Configuration sur disque | Fournisseur par défaut openai-codex, plugin homeassistant activé, serveur MCP tado déclaré | Une conversation peut sortir du Mac. Aucun appel fournisseur effectué pendant l’audit. Connectivité de ces intégrations non testée |
| Personnalité et compétences | SOUL.md présent, 96 fichiers SKILL.md sous skills | Inventaire de fichiers, sans présumer leur activation ni leur pertinence |
| Coffre | Aucun Markdown ni dossier .obsidian dans ~/.hermes/vault. Application absente des deux dossiers Applications habituels | Un autre coffre ou emplacement reste possible |

## Mémoire réellement disponible

Mesure selon le séparateur et le décompte de tools/memory_tool_store.py, lignes 26, 312 et 698. Lecture locale pour compter les caractères et les entrées, sans reproduire les textes.

| Fichier sous ~/.hermes/memories | Entrées | Caractères / limite | Occupation | Reste brut |
|---|---:|---:|---:|---:|
| MEMORY.md | 10 | 2 166 / 2 200 | 98,5 % | 34 |
| USER.md | 6 | 1 347 / 1 375 | 98,0 % | 28 |

Une entrée supplémentaire consomme trois caractères de séparation. Il reste donc **31 et 25 caractères utiles** respectivement pour un ajout simple. Le code contrôle la taille lors des ajouts. Ne supprimer ni condenser automatiquement les souvenirs existants. Examiner ultérieurement avec le propriétaire les doublons éventuels et conserver les formulations sources.

Les deux options de mémoire sont activées dans config.yaml. Aucun fournisseur de mémoire externe explicite dans cette section. La compression du contexte est activée avec seuil 0,5 et cible 0,2. Elle ne libère pas ces budgets. Le dossier ~/.hermes est en mode 700, les deux mémoires, la configuration et state.db en 600. Ces permissions isolent les comptes système ordinaires, pas deux agents exécutés sous le même compte.

## Historique et attribution

Lecture SQLite en mode ro, sans sélectionner le contenu des messages. state.db fait environ 54,4 Mio. Le contrôle PRAGMA quick_check renvoie ok. Les tables messages_fts et messages_fts_trigram existent. Leur qualité de rappel reste à mesurer.

- 223 sessions et 5 391 messages au moment du relevé.
- 8 valeurs de source distinctes et 4 identifiants utilisateur distincts hors NULL. Ces nombres ne permettent pas de compter les habitants.
- **134 sessions sur 223 ont un user_id nul ou vide.** Aucune attribution automatique à une personne, même si group_sessions_per_user est activé.

Le répertoire backups occupe environ 172 Kio. Sa taille et la présence du moniteur ne prouvent ni l’absence ni la réussite de sauvegardes externes. La restauration reste à démontrer sur une copie isolée.

## Points de contrôle dans le code installé

Chemins relatifs à ~/.hermes/hermes-agent au commit relevé.

- agent/agent_init.py, lignes 1174–1202, détermine les options puis charge le stockage. La demande explicite de l’outil mémoire peut modifier le comportement attendu de skip_memory.
- agent/system_prompt.py, lignes 541–542, prépare les blocs mémoire et profil. tools/memory_tool.py décrit l’instantané de début de session. Une suppression sur disque ne suffit donc pas à garantir l’oubli dans une session existante.
- tools/session_search_tool.py, lignes 465 et suivantes, prévoit une lecture par profil. Tester également les outils de recherche, les résumés, les sous-agents et les accès fichiers avant d’ouvrir un canal familial.

## Ordre des actions

1. Avant tout micro partagé, créer une instance isolée et vérifier avec un faux secret que mémoire, historique, outils domotiques et identifiants du propriétaire lui sont inaccessibles.
2. Avant toute migration, identifier la sauvegarde effective, vérifier sa restauration et résoudre l’écart de version. Garder les 223 sessions hors du périmètre initial.
3. Tester une sélection manuelle de faits fictifs, avec provenance, suppression et redémarrage. Vérifier aussi les contextes préchargés et caches.
4. Qualifier le réseau et le matériel séparément sur chaque site selon le [cahier des charges](cahier-des-charges.md).

L’audit ne juge pas la véracité des souvenirs ni la qualité des conversations. Aucun secret d’authentification, contenu de conversation ou nom de machine distante n’est reproduit. Aucun service redémarré, aucune configuration modifiée, aucun transfert de mémoire. Ce relevé contient des informations d’exploitation à garder privées.
