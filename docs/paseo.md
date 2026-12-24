# Paseo et CortexMux

Le fournisseur ACP facultatif **CortexMux** ouvre une conversation texte
depuis le démon Paseo local. Dans une nouvelle conversation, sélectionner
ce fournisseur puis choisir le modèle. Qwen est le choix initial.
Le pont lit /v1/models à chaque nouvelle session et propose les modèles
mlx_vlm compatibles chat. Un changement entre deux tours conserve le contexte
et transmet donc les échanges précédents au nouveau modèle. Pour isoler
les échanges, ouvrir une nouvelle conversation. Si le catalogue ou Qwen
est indisponible, la création échoue. Si le binding change, ouvrir une nouvelle
conversation après vérification. La passerelle impose son coordinateur SQLite. En CLI, utiliser
`paseo run --provider cortexmux --model qwen "Bonjour"`. Cette commande déclenche une inférence.

Le pont envoie un POST par tour au relais local sur 127.0.0.1:18787
avec l’alias sélectionné, son binding_id et une corrélation préfixée par `paseo_`. Il utilise le
jeton local CortexMux existant, sans identité serveur distincte. Réserver
ce fournisseur aux utilisateurs autorisés à utiliser cette passerelle.
Le pont ignore le répertoire du projet et les serveurs MCP. Aucun outil,
terminal, pièce jointe, chargement de session.
Paseo peut conserver sa propre transcription.

L’historique du pont reste en mémoire pour une session par processus.
Une nouvelle session le réinitialise. Au-delà de 128 messages ou 200 000
octets de texte, ouvrir une nouvelle conversation. La réponse arrive en
un bloc. Une annulation arrête l’attente locale. En cas de coupure ou
d’erreur, vérifier le reçu avant toute nouvelle tentative. Le moteur peut
avoir déjà traité la demande. Le pont ne réessaie jamais automatiquement.

## Installation locale

Sauvegarder ~/.paseo/config.json en privé. Copier tools/paseo_acp.py dans
~/.local/share/cortexmux/paseo/ avec accès en écriture réservé au propriétaire.
Fusionner cet extrait à la racine en conservant les autres fournisseurs.
Remplacer les deux chemins par des chemins absolus sur le Mac du démon.
Le Python utilisé doit importer cortexmux.server et httpx et avoir accès
au fichier privé server.token.

```json
{
  "agents": {
    "providers": {
      "cortexmux": {
        "extends": "acp",
        "label": "CortexMux",
        "models": [
          {"id": "qwen", "label": "Qwen", "isDefault": true}
        ],
        "command": ["/chemin/vers/bin/python", "-IB", "/chemin/vers/paseo_acp.py"]
      }
    }
  }
}
```

La liste models est une copie pour le sélecteur avant création de session.
La synchroniser après toute évolution du catalogue Studio (id, physical_model
comme label et isDefault pour qwen). Vérifier avec `paseo provider models cortexmux`
après chaque rechargement. Les sessions déjà ouvertes peuvent conserver
l’ancienne version du pont.

Lancer `paseo reload`, puis `paseo provider ls` et
`paseo provider diagnostic cortexmux`. Ces contrôles ne valident pas
une génération. Pour revenir en arrière, attendre la fin des conversations,
retirer uniquement agents.providers.cortexmux puis lancer `paseo reload`.
Restaurer la sauvegarde complète uniquement en l’absence d’autres modifications.
