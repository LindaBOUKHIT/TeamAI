# TeamAI — Détection et interprétation d'anomalies dans les logs HDFS

Projet NLP 2 (M2 IA, FGES) — Alain, Bachar, Linda, Nassim.

- **Volet A — en ligne** : un BiLSTM entraîné par l'équipe classe chaque trace HDFS en normal / anomalie, **dans le navigateur** (ONNX Runtime Web, site statique gratuit).
- **Volet B — local** : un SLM (Gemma 4 E4B QAT, GGUF Q4_0) explique les preuves calculées d’un bloc avec le prompt v16 figé, sans RAG dans cette référence. Le RAG et les agents restent des variantes distinctes.

Gemma est retenu après les comparaisons exploratoires : 40/40 contrats conformes en v11 contre 22/40 pour Granite. La conformité ne garantit pas la justesse ; [choix, validation et limites](eval/results/SCRUM-63/README.md). SmolLM2 reste historique.

Pilotage : [board Jira SCRUM](https://lindaboukhit04.atlassian.net/jira/software/projects/SCRUM/boards/1) · [classeur de suivi](https://docs.google.com/spreadsheets/d/1W8IjMS2L9-SxDK-FGQvjVIdG9NSwmwVBR8dpT5AitLg/edit?gid=1148275204#gid=1148275204) · [feuille de route](docs/projet/feuille_de_route.md) · [formats d'échange](docs/contrats.md) · [règles de contribution](CONTRIBUTING.md)

## Arborescence

```
TeamAI/
├── teamai/            Code Python partagé (chargement HDFS, vocabulaire, métriques) — importé par tous
├── data/              Téléchargement, échantillon partagé, splits (données brutes non versionnées)
├── volet_a/
│   ├── training/      Baseline, BiLSTM, export ONNX, contrôle de parité        (Bachar, Nassim)
│   └── web/           Site statique : prétraitement JS, inférence, interface  (Bachar, Linda)
├── volet_b/
│   ├── slm/           Inférence locale, entraînement LoRA, configs             (Alain)
│   ├── rag/           Corpus documentaire HDFS, découpage, index, retrieval    (Linda)
│   ├── agents/        Orchestrateur 1 agent / 3 agents, prompts                (Linda)
│   ├── app/           Interface locale (Gradio)                                (Linda)
│   └── annotations/   Exemples d'explication (adaptation) — jamais le test     (tous)
├── eval/              Protocoles, jeux de test réservés, résultats              (Nassim + tous)
├── notebooks/         Explorations personnelles (préfixées par le prénom)
├── tests/             Tests automatisés (pytest), lancés sur chaque PR par GitHub Actions
└── docs/              Sujet, cadrage, contrats, documentation par volet, rapport, soutenance
```

Chaque dossier contient un `README.md` : responsable, tickets Jira, entrées, sorties et commande de lancement.

## Démarrage rapide

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows  (Linux/Mac : source .venv/bin/activate)
pip install -e ".[data]"        # socle commun ; ajouter [volet_a] ou [volet_b] selon sa partie
python -m data.download_hdfs    # ~180 Mo → data/raw/HDFS_v1/ (non versionné)
python -m teamai.data.loader    # vérification : affiche les statistiques du corpus
```

Pas envie de télécharger 1,5 Go de logs ? `data/sample/` contient un échantillon versionné (dès SCRUM-18).

## Démonstrations

Site du volet A : https://lindaboukhit.github.io/TeamAI/ · vidéos jointes à la [version v1.0](https://github.com/LindaBOUKHIT/TeamAI/releases/tag/v1.0) :

- [démo du volet A](https://github.com/LindaBOUKHIT/TeamAI/releases/download/v1.0/demo_volet_A.mp4) (30 s) ;
- [démo du volet B](https://github.com/LindaBOUKHIT/TeamAI/releases/download/v1.0/demo_volet_B.mp4) (1 min 38, 1 agent, modèle adapté) et sa [version courte](https://github.com/LindaBOUKHIT/TeamAI/releases/download/v1.0/demo_volet_B_courte.mp4) (50 s, attente accélérée et signalée) ;
- [présentation du projet en 1 minute](https://github.com/LindaBOUKHIT/TeamAI/releases/download/v1.0/TeamAI_presentation_1min.mp4), sous-titrée.

Scénario de démonstration : [docs/soutenance/scenario_demo.md](docs/soutenance/scenario_demo.md).

## Jalons

| Date | Jalon |
|---|---|
| 16/10/2026 | J3 — volet A fonctionnel, adaptation engagée, supports, rapport commencé |
| 30/11/2026 | J4 — soutenance (site en ligne **avant** ce jour) |

## Données

HDFS_v1 de [Loghub](https://github.com/logpai/loghub) (Zenodo, CC-BY-4.0). Citer : Xu et al., *Detecting Large-Scale System Problems by Mining Console Logs*, SOSP 2009 ; Zhu et al., *Loghub*, ISSRE 2023.
