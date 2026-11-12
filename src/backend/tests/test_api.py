import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.core.database import Base, get_session
from app.main import app
from app.modules.catalog.models import DatasetState


def test_health_and_openapi(client):
    assert client.get('/api/v1/health').json() == {'status': 'ok'}
    schema = client.get('/openapi.json').json()
    assert '/api/v1/recommendations' in schema['paths']
    assert '503' in schema['paths']['/api/v1/recommendations']['post']['responses']


def test_unloaded_is_not_zero_impact(client):
    units = client.get('/api/v1/units').json()
    assert units['status'] == 'not_loaded' and units['items'] == []
    result = client.get('/api/v1/indicators').json()
    assert result['status'] == 'not_loaded' and result['total_units'] is None
    assert result['by_type'] == {} and result['by_district'] == {}


@pytest.mark.parametrize('query', ['type=INVALID', 'district=', 'district=%20%20', 'district=' + 'a' * 101])
def test_invalid_filters(client, query):
    assert client.get('/api/v1/units?' + query).status_code == 422


def test_missing_unit(client):
    assert client.get('/api/v1/units/1').status_code == 404
    assert client.get('/api/v1/units/0').status_code == 422


@pytest.mark.parametrize('body', [{'need': 'cadunico'}, {'need': 'apoio familiar', 'district': 'Sé'}])
def test_recommender_is_explicitly_unavailable(client, body):
    result = client.post('/api/v1/recommendations', json=body)
    assert result.status_code == 503
    assert result.json()['status'] == 'unavailable'
    assert result.json()['reason'] == 'catalog_not_loaded'
    assert 'items' not in result.json()


@pytest.mark.parametrize('body', [{'need': ' '}, {'district': ''}, {'need': 'a' * 501}, {'cpf': 'private'}])
def test_recommendation_validation_does_not_echo_input(client, body):
    result = client.post('/api/v1/recommendations', json=body)
    assert result.status_code == 422
    assert all('input' not in item for item in result.json()['detail'])


def test_reviewed_empty_catalog_differs_from_unloaded(client):
    session_generator = app.dependency_overrides[get_session]()
    session = next(session_generator)
    from datetime import date
    session.add(DatasetState(id=1, loaded_on=date(2026, 11, 11)))
    session.commit()
    session_generator.close()
    result = client.get('/api/v1/indicators').json()
    assert result['status'] == 'loaded' and result['total_units'] == 0


def test_loaded_catalog_contract_and_parameterized_filters(client):
    """Synthetic records exist only inside the isolated test database."""
    from datetime import date
    from app.modules.catalog.models import Source, Unit
    generator = app.dependency_overrides[get_session]()
    session = next(generator)
    session.add(Source(id=1, url='https://example.org/test-only', collected_on=date(2026, 11, 11)))
    session.flush()
    session.add_all([
        DatasetState(id=1, loaded_on=date(2026, 11, 11)),
        Unit(id=1, name='Unidade sintética de teste', type='CRAS', district='Sé',
             source_id=1, source_url='https://example.org/test-only'),
    ])
    session.commit()
    generator.close()
    response = client.get('/api/v1/units', params={'type': 'CRAS', 'district': 'sé'})
    assert response.status_code == 200
    assert response.json()['items'][0]['opening_hours'] is None
    assert response.json()['total'] == 1
    assert client.get('/api/v1/units', params={'district': "' OR 1=1 --"}).json()['items'] == []
    detail = client.get('/api/v1/units/1')
    assert detail.status_code == 200 and detail.json()['id'] == 1
    assert 'source_id' not in detail.json()
    indicators = client.get('/api/v1/indicators').json()
    assert indicators['by_type'] == {'CRAS': 1}
    assert indicators['by_district'] == {'Sé': 1}
