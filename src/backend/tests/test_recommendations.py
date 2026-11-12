import json
from pathlib import Path

import numpy as np
import pytest
from sqlalchemy import event

from app.core.database import get_session
from app.main import app
from app.modules.catalog.repository import CatalogRepository
from app.modules.catalog.service import CatalogImportService
from app.modules.recommendations import service as recommendation_service
from app.modules.recommendations.engine import ProfileMatch, RecommendationEngine, get_engine, select_matches
from app.modules.recommendations.evaluate import evaluate
from app.modules.recommendations.profiles import ProfileDocument, load_profiles

ROOT = Path(__file__).resolve().parents[3]


@pytest.fixture
def official_catalog(client):
    generator = app.dependency_overrides[get_session]()
    session = next(generator)
    CatalogImportService(CatalogRepository(session)).import_file(ROOT / 'data/processed/catalog.json')
    generator.close()
    return client


@pytest.mark.parametrize('need,expected,count', [
    ('Preciso atualizar meu cadastro unico', 'CRAS', 54),
    ('Como faço meu CADÚNICO', 'CRAS', 54),
    ('Estou sofrendo violência física', 'CREAS', 32),
    ('Estou sem teto', 'CENTRO_POP', 6),
])
def test_service_type_recommendations(official_catalog, need, expected, count):
    result = official_catalog.post('/api/v1/recommendations', json={'need': need})
    assert result.status_code == 200
    body = result.json()
    assert body['outcome'] == 'matched' and body['profile_version'] == '2.0.0'
    item = body['items'][0]
    assert item['type'] == expected and item['available_unit_count'] == count
    assert 0.08 <= item['score'] <= 1 and item['reasons'] and item['matched_terms'] and item['sources']
    assert 'unit' not in item  # No invented individual suitability ranking.


def test_two_possibilities_and_abstention(official_catalog):
    body = official_catalog.post('/api/v1/recommendations', json={'need': 'Quero orientação no CRAS e no CREAS'}).json()
    assert body['outcome'] == 'multiple_matches'
    assert {item['type'] for item in body['items']} == {'CRAS', 'CREAS'}
    for need in ['Quero renovar minha carteira de motorista', 'Preciso de ajuda', 'qzxv321']:
        body = official_catalog.post('/api/v1/recommendations', json={'need': need}).json()
        assert body['outcome'] == 'no_match' and body['items'] == []


def test_district_is_not_silently_relaxed(official_catalog):
    result = official_catalog.post('/api/v1/recommendations', json={'need': 'cadunico', 'district': 'Sé'})
    assert result.status_code == 200
    assert result.json()['outcome'] == 'no_units'
    assert all(item['available_unit_count'] == 0 for item in result.json()['items'])
    assert official_catalog.post('/api/v1/recommendations', json={'need': 'cadunico'}).json()['items'][0]['available_unit_count'] == 54


@pytest.mark.parametrize('body', [{}, {'need': None}, {'need': ''}, {'need': ' \t '}, {'need': 'a'*501},
                                        {'need': 'cadunico', 'district': ' '}, {'need': 'cadunico', 'cpf': 'private-test-value'}])
def test_required_and_bounded_inputs_do_not_echo_payload(client, body):
    result = client.post('/api/v1/recommendations', json=body)
    assert result.status_code == 422
    assert all('input' not in item for item in result.json()['detail'])
    assert 'private-test-value' not in result.text


@pytest.mark.parametrize('failure', [FileNotFoundError(), ValueError('invalid profiles')])
def test_profile_failures_are_explicit_and_do_not_break_catalog(official_catalog, monkeypatch, failure):
    def unavailable():
        raise failure
    monkeypatch.setattr(recommendation_service, 'get_engine', unavailable)
    result = official_catalog.post('/api/v1/recommendations', json={'need': 'cadunico'})
    assert result.status_code == 503 and result.json()['reason'] == 'profiles_unavailable'
    assert official_catalog.get('/api/v1/units').json()['total'] == 92


def test_threshold_and_independent_evidence():
    profiles = load_profiles().profiles
    ranked = [ProfileMatch(profiles[0], .5, ('cras',)), ProfileMatch(profiles[1], .08, ('creas',))]
    assert len(select_matches(ranked, .08)) == 2
    assert len(select_matches(ranked, .081)) == 1
    assert select_matches([ProfileMatch(profiles[0], .9, ())], .08) == []


@pytest.mark.parametrize('need,expected', [
    ('Não quero atualizar meu cadastro único', []),
    ('Não estou em situação de rua', []),
    ('Não preciso do CRAS, mas sofro violência', ['CREAS']),
    ('Não tenho renda', ['CRAS']),
    ('Não sei onde atualizar o CadÚnico', ['CRAS']),
    ('Não consigo atualizar meu CadÚnico', ['CRAS']),
    ('Quero CRAS e CREAS e Centro POP', ['CRAS', 'CREAS', 'CENTRO_POP']),
    ('Preciso declarar imposto de renda', []),
    ('Quero comprar minha casa própria', []),
    ('Minha rua tem buracos', []),
])
def test_context_and_negation(need, expected):
    assert {m.profile.type.value for m in get_engine().recommend(need)} == set(expected)


def test_query_does_not_change_vocabulary_matrix_or_storage(official_catalog, caplog):
    engine = get_engine()
    vocabulary = dict(engine.vectorizer.vocabulary_)
    matrix = engine.matrix.toarray().copy()
    marker = 'synthetic-private-marker-731'
    generator = app.dependency_overrides[get_session]()
    session = next(generator)
    statements = []
    def capture(_conn, _cursor, statement, *_args):
        statements.append(statement)
    event.listen(session.bind, 'before_cursor_execute', capture)
    try:
        result = official_catalog.post('/api/v1/recommendations', json={'need': f'cadunico {marker}'})
    finally:
        event.remove(session.bind, 'before_cursor_execute', capture)
        generator.close()
    assert result.status_code == 200 and marker not in result.text and marker not in caplog.text
    assert engine.vectorizer.vocabulary_ == vocabulary
    assert np.array_equal(engine.matrix.toarray(), matrix)
    assert engine.matrix.shape[0] == 3
    assert not any(statement.lstrip().upper().startswith(('INSERT', 'UPDATE', 'DELETE')) for statement in statements)
    assert get_engine.cache_info().currsize == 1


def test_profiles_require_exactly_three_distinct_types():
    raw = json.loads((ROOT/'data/recommendation/profiles.json').read_text(encoding='utf-8'))
    raw['profiles'].pop()
    with pytest.raises(ValueError):
        ProfileDocument.model_validate(raw)


def test_evaluation_is_reproducible_and_does_not_hide_failures():
    report = evaluate()
    saved = json.loads((ROOT/'docs/evaluation/recommendation.json').read_text(encoding='utf-8'))
    assert report == saved
    assert report['synthetic'] is True and report['model']['case_count'] == 40
    assert report['failures'] == [row['id'] for row in report['cases'] if set(row['predicted_types']) != set(row['expected_types'])]
    assert report['regression']['case_count'] == 32
