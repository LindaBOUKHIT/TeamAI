"""Vérifie la démo locale sans poids de modèle ni index RAG."""
import pytest

from teamai.paths import SAMPLE
from volet_b.app import app


def valid_record():
    """Fournit une réponse C5 avec sa provenance documentaire."""
    return dict(id="blk_1", raw_text="brut", parsed_response=dict(
        resume_evenements="Résumé sûr", faits_observes=["fait"], hypotheses=["hypothèse"],
        infos_manquantes=["contexte"], sources=["doc#1"], abstention=False),
        passages=[dict(id="doc#1", text="extrait", source_url="https://example.org/source")],
        steps=[dict(agent="writer", tentative=1, verdict="accepte", errors=[], seconds=0.1)],
        statut="accepte", n_calls=3, seconds=0.1, errors=[])


def test_valid_render():
    """Affiche toutes les sections, la provenance et le journal."""
    text = app.render_block(valid_record())
    for expected in ("Résumé", "Faits observés", "Hypothèses", "Infos manquantes", "Abstention",
                     "Passages sources", "doc#1", "extrait", "https://example", "Journal des étapes",
                     "writer", "Nombre d'appels : 3", "Temps total"):
        assert app.safe(expected) in text or expected in text


@pytest.mark.parametrize("rejected", [False, True])
def test_invalid_render(rejected):
    """Conserve le brut et les erreurs de contrat ou de contrôle sans sections C5."""
    record = valid_record()
    if rejected:
        record.update(statut="rejete", errors=["contrôle refusé"])
    else:
        record["parsed_response"]["sources"] = ["inconnu"]
    text = app.render_block(record)
    assert "### Sortie brute" in text and "```text\nbrut\n```" in text
    assert "### Erreurs" in text
    assert "### Faits observés" not in text and "### Résumé" not in text


def test_test_block_refused_before_limit(monkeypatch):
    """Refuse aussi un bloc réservé placé après les cinq premiers sans appel."""
    monkeypatch.setattr(app, "demo_split", lambda: {"blk_6": "test"})
    monkeypatch.setattr(app, "get_retriever", forbidden_load)
    text = app.analyze("\n".join(f"log blk_{i}" for i in range(7)), mock=True)
    assert "refusée" in text and "split test" in text and "Aucun appel" in text


def forbidden_load(*args):
    """Signale tout chargement prématuré dans les tests de garde."""
    pytest.fail("aucune ressource ne doit être chargée")


def test_limit(monkeypatch):
    """Traite cinq blocs seulement et annonce explicitement la limite."""
    calls = []
    monkeypatch.setattr(app, "official_splits_available", lambda: True)
    monkeypatch.setattr(app, "demo_split", lambda: {})
    monkeypatch.setattr(app, "get_templates", lambda: None)
    monkeypatch.setattr(app, "prepare_block", lambda bid, *a, **kw: {"block_id": bid})
    monkeypatch.setattr(app, "explain_one_agent", lambda block, caller:
                        calls.append(block["block_id"]) or valid_record())
    text = app.analyze("\n".join(f"log blk_{i}" for i in range(6)), configuration="1 agent", mock=True)
    assert len(calls) == 5 and "Limite de 5 blocs" in text


def test_no_block(monkeypatch):
    """Explique une entrée vide de blocs sans charger de ressource."""
    monkeypatch.setattr(app, "get_retriever", forbidden_load)
    assert "Aucun bloc" in app.analyze("texte libre")


def require_sample():
    """Ignore les vérifications de données si l'échantillon n'est pas disponible."""
    if not (SAMPLE / "HDFS_sample.log").exists():
        pytest.skip("data/sample absent")


def test_examples_only_val():
    """Les deux exemples sont non vides et tous leurs identifiants sont en validation."""
    require_sample()
    examples = app.choose_examples()
    assert all(examples)
    for text in examples:
        assert all(app.demo_split().get(b) == "val" for b in app.single_agent.lines_by_block(text.splitlines()))
        assert len(text.splitlines()) <= app.DEMO_MAX_LINES  # sinon le prompt v16 dépasse son plafond


def test_mock_three_agents(monkeypatch):
    """Exécute réellement les trois rôles factices sur un exemple de validation."""
    require_sample()
    monkeypatch.setattr(app, "get_caller", forbidden_load)
    monkeypatch.setenv("TEAMAI_SLM_MOCK", "original")
    text = app.analyze(app.choose_examples()[0], "3 agents", mock=True)
    assert "Mode factice actif" in text and "### Résumé" in text
    assert "search" in text and "writer" in text and "checker" in text
    assert "Nombre d'appels : 3" in text
    assert app.os.environ["TEAMAI_SLM_MOCK"] == "original"


def test_one_agent_uses_evaluated_v16_chain(monkeypatch):
    """Le mode 1 agent passe par la chaîne v16 évaluée (schéma fermé), plus par l'ancienne chaîne SCRUM-37."""
    require_sample()
    monkeypatch.setattr(app, "get_caller", forbidden_load)
    monkeypatch.setattr(app, "get_retriever", forbidden_load)
    monkeypatch.setattr(app.single_agent, "explain_block", forbidden_load)
    formats, original = [], app.orchestrator.mock_call_slm

    def caller(prompt, response_format):
        """Relève le format demandé puis répond comme l'appelant factice."""
        formats.append(response_format)
        return original(prompt, response_format)

    monkeypatch.setattr(app.orchestrator, "mock_call_slm", caller)
    text = app.analyze(app.choose_examples()[0], "1 agent", mock=True)
    assert "### Résumé" in text and "### Faits observés" in text
    assert "single&#95;agent" in text and "Nombre d'appels : 1" in text
    assert "Sortie brute" not in text
    assert formats and all(f["type"] == "json_object" and "faits_observes" in f["schema"]["properties"] for f in formats)


def test_defaults_are_retained_configuration():
    """Sans réglage, l'analyse utilise la configuration retenue : 1 agent, modèle adapté."""
    import inspect
    defaults = inspect.signature(app.analyze).parameters
    assert defaults["configuration"].default == "1 agent" and defaults["model"].default == "adapté"
    assert app.resolve_path(app.DEFAULT_ADAPTER).exists()


@pytest.mark.parametrize("invalid", [False, True])
def test_html_escape(invalid):
    """Neutralise du HTML ainsi que les clôtures de bloc de code injectées."""
    record = valid_record()
    record["parsed_response"]["resume_evenements"] = '<script>alert("x")</script>'
    if invalid:
        record.update(parsed_response=None, raw_text='```\n<script>alert("x")</script>')
    text = app.render_block(record)
    assert "<script>" not in text and "&lt;script&gt;" in text


def test_build_interface():
    """Construit l'interface si Gradio est installé, sans lancer de serveur."""
    pytest.importorskip("gradio")
    assert app.build_app(mock=True) is not None


def test_chatbot_options_follow_installed_gradio():
    """Gradio 6 refuse `type` et `show_copy_button` : les options suivent la signature reçue."""
    class Gradio5:
        """Signature de Chatbot en Gradio 5."""
        def __init__(self, type=None, show_copy_button=False, **kwargs):
            """Accepte les anciens arguments."""

    class Gradio6:
        """Signature de Chatbot en Gradio 6."""
        def __init__(self, buttons=None, **kwargs):
            """Accepte les nouveaux arguments."""

    old, new = app.chatbot_options(Gradio5), app.chatbot_options(Gradio6)
    assert old["type"] == "messages" and old["show_copy_button"] is True and "buttons" not in old
    assert new["buttons"] == ["copy"] and "type" not in new and "show_copy_button" not in new


def test_unknown_block_refused_without_official_splits(monkeypatch):
    """Sans data/splits/splits.csv, un bloc absent de l'échantillon est refusé avant tout chargement."""
    monkeypatch.setattr(app, "official_splits_available", lambda: False)
    monkeypatch.setattr(app, "demo_split", lambda: {"blk_1": "val"})
    monkeypatch.setattr(app, "get_retriever", forbidden_load)
    text = app.analyze("log blk_1\nlog blk_999", mock=True)
    assert "refusée" in text and app.safe("blk_999") in text and "Aucun appel" in text


def test_unknown_block_allowed_with_official_splits(monkeypatch):
    """Avec le C4 complet, un bloc inconnu (logs hors Loghub) n'est pas refusé."""
    monkeypatch.setattr(app, "official_splits_available", lambda: True)
    monkeypatch.setattr(app, "demo_split", lambda: {})
    monkeypatch.setattr(app, "get_retriever", lambda mock: None)
    monkeypatch.setattr(app.single_agent, "explain_block", lambda bid, *a, **kw: valid_record())
    text = app.analyze("log blk_999", configuration="1 agent", mock=True)
    assert "refusée" not in text
