# Scénario de démonstration (soutenance du 30/11/2026)

Les deux démonstrations durent environ 4 minutes. Le volet A tourne en ligne, puis le volet B en local. Une seule machine projette, celle de Nassim : c'est elle qui fait tourner le volet B.

## Vidéos de secours

Les vidéos ne sont pas versionnées dans Git. Elles sont jointes à la [version v1.0](https://github.com/LindaBOUKHIT/TeamAI/releases/tag/v1.0), et une copie locale se trouve sur la machine de démonstration.

| Vidéo | Durée | Usage |
|---|---|---|
| [demo_volet_A.mp4](https://github.com/LindaBOUKHIT/TeamAI/releases/download/v1.0/demo_volet_A.mp4) | 30 s | Secours de la démo A, si le réseau ou le site ne répond pas |
| [demo_volet_B.mp4](https://github.com/LindaBOUKHIT/TeamAI/releases/download/v1.0/demo_volet_B.mp4) | 1 min 38 | Passage complet du volet B, calcul en temps réel |
| [demo_volet_B_courte.mp4](https://github.com/LindaBOUKHIT/TeamAI/releases/download/v1.0/demo_volet_B_courte.mp4) | 50 s | Secours de la démo B à l'oral : même passage, attente accélérée x6 et signalée à l'écran |
| [TeamAI_presentation_1min.mp4](https://github.com/LindaBOUKHIT/TeamAI/releases/download/v1.0/TeamAI_presentation_1min.mp4) | 1 min 13 | Présentation du projet, voix et sous-titres incrustés ([sous-titres .srt](https://github.com/LindaBOUKHIT/TeamAI/releases/download/v1.0/TeamAI_presentation_1min.srt)) |

Toutes les vidéos montrent de vrais passages. Aucune n'est tournée en mode factice (`--mock`), qui ne produit pas de vrais résultats.

## Démo A : le site de détection (Bachar, 110 s)

1. Ouvrir le site : https://lindaboukhit.github.io/TeamAI/
2. Cliquer sur « Plusieurs blocs », puis sur « Analyser les logs ».
3. Montrer le bilan du lot, puis la barre de score d'un bloc avec le repère du seuil.
4. Activer le filtre des anomalies, puis déplier la séquence d'un bloc anormal.

Le BiLSTM tourne dans le navigateur (ONNX, 57 ko) : aucune ligne de log ne quitte la machine.

## Démo B : l'explication en local (Nassim, 140 s)

Avant la soutenance :

1. Récupérer la dernière version de `dev` et lancer l'interface Vigie : `python -m volet_b.app.app`.
2. Vérifier les réglages par défaut : « 1 agent », « adapté », adaptateur `eval/results/SCRUM-39/kaggle_final/adapter_r8_qv.gguf`.
3. Lancer une analyse à blanc : la première charge le modèle et prend plus de temps.

Pendant la démo :

1. Cliquer sur « Exemple : bloc anormal », puis sur « Analyser la trace ».
2. Commenter pendant le calcul (environ 1 minute sur la RTX 3050), puis faire défiler le résultat : résumé, faits observés, hypothèses, informations manquantes.
3. Montrer qu'un fait cite son identifiant (par exemple `[F06]`) et qu'une hypothèse est présentée comme une hypothèse.

À savoir :

- Le mode « 3 agents » reste dans le code, mais il est environ trois fois plus lent et moins bien noté : il n'est pas utilisé en démonstration.
- L'interface refuse tout bloc du test réservé et traite cinq blocs au plus.
- Si le modèle ne se charge pas, lancer `demo_volet_B_courte.mp4` et la commenter de la même façon.
