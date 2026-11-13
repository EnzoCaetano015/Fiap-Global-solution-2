from datetime import date, datetime, timezone
from pathlib import Path

from app.core.database import get_session
from app.main import app
from app.modules.catalog.models import DatasetState, Source, Unit
from app.modules.catalog.repository import CatalogRepository
from app.modules.catalog.service import CatalogImportService

ROOT = Path(__file__).resolve().parents[3]


def seed(client, units=True):
    generator = app.dependency_overrides[get_session]()
    session = next(generator)
    session.add(DatasetState(id=1, loaded_on=date(2026, 11, 11)))
    session.add_all([Source(id=i, url=f'https://example.org/source/{i}', collected_on=date(2026,11,11), notes=('   ' if units else None) if i==3 else f'Fonte {i} | Limitação') for i in [1,2,3]])
    session.flush()
    if units:
        session.add_all([
            Unit(id=1, name='Unidade A', type='CRAS', source_id=1, source_url='https://example.org/source/1', address='Rua A', phone='123', verified_on=date(2026,11,10), latitude=0, longitude=0),
            Unit(id=2, name='Unidade B', type='CRAS', source_id=1, source_url='https://example.org/source/1', address='   ', phone=None, verified_on=None),
            Unit(id=3, name='Unidade C', type='CREAS', source_id=2, source_url='https://example.org/source/2', district='Sé', verified_on=date(2026,11,11)),
        ])
    session.commit()
    generator.close()


def test_quality_unloaded_is_unknown(client):
    result = client.get('/api/v1/catalog/quality')
    assert result.status_code == 200
    body=result.json()
    assert body['status']=='not_loaded' and body['total_units'] is None and body['summary'] is None
    assert body['by_source']==[] and body['by_type']==[]
    assert body['as_of']==datetime.now(timezone.utc).date().isoformat()


def test_quality_incomplete_groups_and_zero_coordinates(client):
    seed(client)
    body=client.get('/api/v1/catalog/quality').json()
    assert body['status']=='loaded' and body['total_units']==3
    summary=body['summary']
    assert summary['fields']['address']=={'present_count':1,'missing_count':2,'completeness':.333333}
    assert summary['fields']['latitude']['present_count']==1  # Zero is known, not absent.
    assert summary['oldest_verified_on']=='2026-11-10' and summary['newest_verified_on']=='2026-11-11'
    assert summary['unknown_verified_on_count']==1
    assert sum(g['total_units'] for g in body['by_type'])==sum(g['total_units'] for g in body['by_source'])==3
    source=next(g for g in body['by_source'] if g['key']=='3')
    assert source['label']=='Fonte sem título' and source['total_units']==0
    assert source['unknown_verified_on_count']==0 and source['oldest_verified_on'] is None
    assert all(v=={'present_count':0,'missing_count':0,'completeness':None} for v in source['fields'].values())
    assert client.get('/api/v1/units/2').json()['address']=='   '  # Presentation does not mutate storage.


def test_quality_loaded_empty_is_zero_with_unknown_proportions(client):
    seed(client,units=False)
    body=client.get('/api/v1/catalog/quality').json()
    assert body['status']=='loaded' and body['total_units']==0 and body['by_type']==[]
    assert len(body['by_source'])==3
    assert all(v['completeness'] is None for v in body['summary']['fields'].values())
    assert body['summary']['unknown_verified_on_count']==0


def test_quality_official_catalog_agrees_with_existing_contracts(client):
    generator=app.dependency_overrides[get_session]()
    session=next(generator)
    CatalogImportService(CatalogRepository(session)).import_file(ROOT/'data/processed/catalog.json')
    generator.close()
    body=client.get('/api/v1/catalog/quality').json()
    counts=client.get('/api/v1/indicators').json()
    assert body['total_units']==counts['total_units']==92
    assert len(body['by_source'])==14
    assert {g['key']:g['total_units'] for g in body['by_type']}==counts['by_type']
    assert body['summary']['fields']['district']['missing_count']==counts['missing_district_count']==92
    for group in [body['summary'],*body['by_type'],*body['by_source']]:
        assert all(v['present_count']+v['missing_count']==group['total_units'] for v in group['fields'].values())
