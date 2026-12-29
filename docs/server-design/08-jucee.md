# Jucee comme fournisseur facultatif

[Plan d’intégration CM11](06-inference-partagee.md) · Étude du 25 décembre 2026

**Avis favorable à un pilote sur un seul Mac.** Le contrat HTTP permet de réutiliser le transport MLX pour le texte et le chat sans flux. Le serveur central demande des adaptations. Aucune route Jucee n’est activée.

## Contrat vérifié sur les sources

Comparaison avec la branche principale de Jucee consultée le 25 décembre. Figer la révision du moteur et du superviseur avant les essais réels.

| Point | Constat et conséquence |
|---|---|
| Accès | Utiliser la [base locale](https://github.com/bitnautlabs/jucee#quick-start) `http://127.0.0.1:47291/v1`. Prévoir une [clé API dédiée](https://github.com/bitnautlabs/jucee/blob/main/SECURITY.md) côté fournisseur, distincte du jeton client CortexMux. Conserver les contrôles d’adresse et le masquage des secrets. |
| Modèle | Le [serveur Jucee](https://github.com/bitnautlabs/jucee/blob/main/engine/ds4_server.c#L22666-L22705) expose `GET /v1/models` et `POST /v1/chat/completions`. Lister les modèles pour vérifier une liaison explicite. Tester un identifiant inconnu, car le moteur recopie le nom demandé dans la réponse. |
| Requête | Le [parseur](https://github.com/bitnautlabs/jucee/blob/main/engine/ds4_server.c#L5580-L5780) accepte `messages`, `model`, `stream: false` et `max_tokens`. Il ignore les champs inconnus. Aucun traitement de `response_format` identifié. Un succès HTTP ne garantit donc aucun schéma JSON. |
| Réponse | Le [sérialiseur](https://github.com/bitnautlabs/jucee/blob/main/engine/ds4_server.c#L12840-L12865) produit un choix assistant, le motif de fin et les compteurs. Accepter le texte final non vide avec `stop`, écarter `reasoning_content`, refuser les troncatures et les appels d’outils. |

## Raccordement proposé

1. **Bibliothèque.** Enregistrer un adaptateur `jucee` par instance via [register_provider](../../src/cortexmux/facade.py). Réutiliser [MLXClient](../../src/cortexmux/providers/mlx/client.py) et limiter les capacités annoncées au texte et au chat. Refuser avant envoi les options non qualifiées, notamment JSON contraint, outils, flux, vision et embeddings. Conserver le routeur générique.
2. **Serveur.** Les [alias typés](../../src/cortexmux/core/config.py) acceptent seulement `mlx`, `mlx_lm`, `mlx_vlm` et `omlx`. Le [serveur](../../src/cortexmux/server.py) attend un MLXProvider et un coordinateur SQLite actif. Ajouter la configuration et l’alias explicites, adapter ce contrôle et vérifier les chemins d’audit, d’autorisation et de libération des baux.
3. **Ressources.** Partager le groupe de ressources du Studio avec les autres moteurs. Sans télémétrie fiable, sérialiser les départs et vérifier la mémoire disponible, y compris les modèles résidents et les clients externes. La file locale ne réserve aucune mémoire distante. Réexaminer [D06](01-decisions.md#d06) et [D73](01-decisions.md#d73) avant tout usage distribué.

## Vérifications et critères de passage

Les 31 tests de [test_mlx.py](../../tests/unit/providers/mlx/test_mlx.py) passent. Un essai ponctuel avec HTTPX MockTransport et le fournisseur MLX existant a vérifié six cas sur le chemin local Jucee avec une clé fictive. Pour chaque requête texte et chat, le client restitue le texte et les compteurs sur `stop` et rejette `length` et `tool_calls`. Les réponses étaient synthétiques.

Aucun service ne répondait sur le port local 47291. Sur une installation isolée autorisée, vérifier le passage par le superviseur, la clé invalide, le modèle réellement chargé, les compteurs et les erreurs de saturation. Simuler une coupure après envoi et vérifier l’absence de rejeu, la conservation du reçu et la fin effective du calcul avant libération du bail. Tester enfin la concurrence avec oMLX. Conserver le fournisseur désactivé tant que ces contrôles restent ouverts.
