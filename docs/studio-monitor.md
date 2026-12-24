# CM09 · Supervision du serveur

Depuis un appareil connecté au compte Tailscale du propriétaire, ouvrir
le nom DNS HTTPS du serveur sur le port 18790.
Aucun jeton d’inférence n’est requis. Les appareils tagués sans identité
utilisateur ne sont pas admis. La page est en lecture seule.

## Lecture

- Le collecteur interroge la télémétrie locale oMLX par TLS mutuel et lit
  les métadonnées de la file environ toutes les trois secondes. L’interface
  propose 3, 10 ou 30 secondes et une pause. Une mesure de plus de 12 secondes
  côté serveur est refusée. La pause de la page laisse le collecteur actif.
- La mémoire est la consommation rapportée par oMLX et son plafond configuré,
  en Go décimaux. Les résidents sont les modèles reconnus du catalogue.
  Une activité oMLX sans tâche CortexMux ne permet pas d’identifier un client.
- La file affiche les tâches en attente, admises ou en quarantaine. Le seuil
  visuel d’attente prolongée est de 60 s. Une admission peut précéder la
  génération effective.
- L’historique retient les requêtes ayant une activité dans la période et
  les requêtes en cours. Le graphique compte les entrées par intervalle.
  La période inclut les essais synthétiques. Une requête terminée correspond
  à inference_completed dans la file, sans garantie de validation applicative.
  Le P95 porte sur les délais mesurables jusqu’à la première admission.
  Le détail montre la première occurrence de chaque type d’événement.
  Rechercher un identifiant audit.attempts[].queue_id pour recouper un reçu.
- Seuls les événements encore présents au premier démarrage (au plus 5 000
  par groupe) puis ceux observés sont disponibles. La rétention de la base
  indépendante est de 30 jours depuis le dernier événement, avec purge
  périodique. Une interruption prolongée du collecteur peut laisser des trous.
  La file seule ne permet pas de retrouver l’identité des anciens clients.
  Aucune copie des messages, vecteurs, réponses, jetons de bail ou clés API.

## Exploitation

Les quatre fichiers de tools/monitor sont copiés sous
~/.local/share/cortexmux/gateway/monitor. La configuration privée owner.json
associe login au LoginName du propriétaire Tailscale et host au nom DNS du
serveur avec le port 18790. L’identité de connexion est fournie par Tailscale
Serve. Le processus local fait confiance au proxy sur la boucle locale et aux
comptes locaux du serveur. Ne jamais exposer directement le port HTTP 18789.
Aucun Funnel. Utiliser uniquement la route HTTPS du tailnet.

Le LaunchAgent local.cortexmux.monitor lance le Python du venv de la passerelle
avec -IB et app.py dans la session du compte de service. KeepAlive surveille le processus.
Un démarrage à froid requiert cette session. Le collecteur utilise la configuration
CM02 du serveur, les droits de lecture du compte sur la configuration privée oMLX
et SQLite mode=ro pour server-cm02.sqlite3 (WAL compris). L’archive séparée
monitor/history.sqlite3 est privée. Le service reste indépendant des deux API.

Pour désactiver uniquement CM09 sur le serveur, conserver l’archive et la
sauvegarde monitor/serve-before.json, puis exécuter :

```sh
tailscale serve --https=18790 off
launchctl bootout gui/$(id -u)/local.cortexmux.monitor
mv ~/Library/LaunchAgents/local.cortexmux.monitor.plist ~/.local/share/cortexmux/gateway/monitor/disabled.plist
```

Vérifier ensuite les routes conservées avec tailscale serve status.


## Applications et consommation par API

Activer la collecte avec `create_app(config, traffic_path=monitor_dir / "calls.sqlite3")`.
Utiliser le répertoire du moniteur pour `monitor_dir`. Sans ce paramètre, la collecte est désactivée.
Le répertoire doit être privé (0700) et le processus lancé sous umask 077.
Une tâche distincte enregistre les seules métadonnées après entrée en file,
puis remplace cette ligne à la fin de la demande. Le rapprochement avec
history.sqlite3 se fait par identifiant de file. L’écrivain limite son tampon
à 1 024 messages. Une saturation ou une erreur disque peut faire perdre des
mesures sans empêcher l’inférence. La base est purgée à 30 jours lors des écritures.

La passerelle multi-jetons reconstruit X-CortexMux-Client depuis le nom du
jeton validé et ignore le libellé d’application externe. Les détenteurs du
jeton principal ont un accès de confiance au canal interne et peuvent
déclarer des en-têtes. Aucune décision de sécurité ne dépend de ces libellés.
Le pont Paseo déclare paseo-local et paseo-acp. Une application peut
renseigner X-CortexMux-App et X-CortexMux-Agent avec des noms techniques.
Les processus anciens peuvent ne rien déclarer jusqu’au prochain chargement.
Ne jamais envoyer de clé, identifiant personnel ou contenu dans ces champs.

Le filtre porte sur toutes les lignes de la période, avant pagination.
La grille compte les demandes entrées en file dont la route est connue.
Elle exclut les lectures de santé, catalogue, reçus, et refus avant la file.
Les succès sont les réponses applicatives réussies. Les routes sans appel
n’apparaissent pas. Les totaux ne cumulent pas les lignes de détail.
Les tokens d’entrée utilisent prompt_tokens ou à défaut input_tokens.
Les tokens de sortie utilisent completion_tokens ou à défaut output_tokens.
Le raisonnement et total_tokens ne sont jamais ajoutés. Une mesure absente
est indiquée par un tiret, une mesure partielle par une fraction.
Aucune estimation ne remplace les compteurs d’oMLX.

Pour désactiver la collecte, attendre la fin des demandes et l’expiration du
cache de récupération, retirer le paramètre traffic_path et relancer le
serveur. Ne pas remplacer la file ou l’historique.
