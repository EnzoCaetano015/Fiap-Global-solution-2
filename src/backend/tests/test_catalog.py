import copy
import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import sys
from datetime import date
from pathlib import Path

import pytest
from sqlalchemy import event, func, select
from sqlalchemy.orm import Session

from app.core.database import get_session
from app.main import app
from app.modules.catalog.importer import load_catalog
from app.modules.catalog.models import DatasetState, Source, Unit
from app.modules.catalog.repository import CatalogRepository
from app.modules.catalog.service import CatalogImportService

PROJECT = Path(__file__).resolve().parents[3]
DATA = PROJECT / 'data'


@pytest.fixture
def document():
    """Entirely synthetic data, used only by isolated tests."""
    source = {'id': 1, 'url': 'https://example.org/test-only', 'title': 'Fonte sintética de teste',
              'collected_on': '2026-11-11', 'notes': 'Não é um registro real.'}
    units = []
    for index, (name, kind, district, address) in enumerate([
        ('CRAS São Mateus', 'CRAS', 'São Mateus', 'Rua Demonstração, 100'),
        ('CREAS Sé', 'CREAS', 'Sé', 'Avenida de Testes, 200'),
        ('Centro POP de Teste', 'CENTRO_POP', None, None),
    ], start=1):
        units.append({'id': index, 'name': name, 'type': kind, 'district': district,
            'address': address, 'description': None, 'phone': None, 'email': None,
            'opening_hours': None, 'latitude': None, 'longitude': None,
            'source_id': 1, 'source_url': source['url'], 'verified_on': '2026-11-11'})
    return {'schema_version': 1, 'collected_on': '2026-11-11', 'sources': [source], 'units': units}


def save(tmp_path, document):
    path = tmp_path / 'catalog.json'
    path.write_text(json.dumps(document, ensure_ascii=False), encoding='utf-8')
    (tmp_path / 'manifest.json').write_text(json.dumps({
        'catalog_sha256': hashlib.sha256(path.read_bytes()).hexdigest(), 'unit_count': len(document['units'])
    }), encoding='utf-8')
    return path


def session_for_client():
    generator = app.dependency_overrides[get_session]()
    return generator, next(generator)


@pytest.fixture
def loaded(client, tmp_path, document):
    generator, session = session_for_client()
    CatalogImportService(CatalogRepository(session)).import_file(save(tmp_path, document))
    generator.close()
    return client


def test_import_is_idempotent(client, tmp_path, document):
    path = save(tmp_path, document)
    generator, session = session_for_client()
    service = CatalogImportService(CatalogRepository(session))
    service.import_file(path)
    service.import_file(path)
    assert session.scalar(select(func.count()).select_from(Unit)) == 3
    assert session.scalar(select(func.count()).select_from(Source)) == 1
    assert list(session.scalars(select(Unit.id).order_by(Unit.id))) == [1, 2, 3]
    assert session.get(DatasetState, 1).loaded_on is not None
    generator.close()


@pytest.mark.parametrize('mutation', ['duplicate_id', 'duplicate_name', 'bad_type', 'empty_name', 'bad_source', 'bad_url', 'latitude', 'empty_district', 'staff_field'])
def test_invalid_import_preserves_catalog(loaded, tmp_path, document, mutation):
    bad = copy.deepcopy(document)
    if mutation == 'duplicate_id': bad['units'][1]['id'] = 1
    elif mutation == 'duplicate_name':
        bad['units'][1].update(name='  cras SAO MATEUS ', type='CRAS')
    elif mutation == 'bad_type': bad['units'][0]['type'] = 'HOSPITAL'
    elif mutation == 'empty_name': bad['units'][0]['name'] = ' '
    elif mutation == 'bad_source': bad['units'][0]['source_id'] = 999
    elif mutation == 'bad_url': bad['units'][0]['source_url'] = 'javascript:alert(1)'
    elif mutation == 'latitude': bad['units'][0]['latitude'] = 100
    elif mutation == 'empty_district': bad['units'][0]['district'] = ' '
    elif mutation == 'staff_field': bad['units'][0]['responsavel'] = 'Não coletar'
    generator, session = session_for_client()
    with pytest.raises(ValueError):
        CatalogImportService(CatalogRepository(session)).import_file(save(tmp_path, bad))
    generator.close()
    assert loaded.get('/api/v1/units').json()['total'] == 3


def test_database_failure_rolls_back_replacement(loaded, tmp_path, document):
    generator, session = session_for_client()
    replacement = copy.deepcopy(document)
    replacement['units'][0]['name'] = 'Nome que não deve ser persistido'

    def fail_units(session, *_args):
        if any(isinstance(item, Unit) for item in session.new):
            raise RuntimeError('Falha de persistência simulada no teste')

    event.listen(session, 'before_flush', fail_units)
    try:
        with pytest.raises(RuntimeError):
            CatalogImportService(CatalogRepository(session)).import_file(save(tmp_path, replacement))
    finally:
        event.remove(session, 'before_flush', fail_units)
        generator.close()
    assert loaded.get('/api/v1/units/1').json()['name'] == 'CRAS São Mateus'
    assert loaded.get('/api/v1/units').json()['total'] == 3


def test_checksum_and_manifest_count_are_verified(tmp_path, document):
    path = save(tmp_path, document)
    path.write_text(path.read_text(encoding='utf-8') + ' ', encoding='utf-8')
    with pytest.raises(ValueError, match='Checksum'):
        load_catalog(path)
    path = save(tmp_path, document)
    manifest = json.loads((tmp_path/'manifest.json').read_text())
    manifest['unit_count'] = 999
    (tmp_path/'manifest.json').write_text(json.dumps(manifest))
    with pytest.raises(ValueError, match='Contagem'):
        load_catalog(path)


def test_search_accents_filters_and_literal_metacharacters(loaded):
    for q in ['sao mateus', 'SÃO MATEUS', 'demonstracao']:
        result = loaded.get('/api/v1/units', params={'q': q, 'type': 'CRAS', 'district': 'SAO MATEUS'}).json()
        assert result['total'] == 1 and result['items'][0]['id'] == 1
    assert loaded.get('/api/v1/units', params={'q': 'sao mateus', 'type': 'CREAS'}).json()['total'] == 0
    for q in ['%', '_', "' OR 1=1 --", '\\']:
        assert loaded.get('/api/v1/units', params={'q': q}).json()['total'] == 0


def test_pagination_and_empty_page(loaded):
    first = loaded.get('/api/v1/units?page_size=2').json()
    second = loaded.get('/api/v1/units?page_size=2&page=2').json()
    assert first['total'] == second['total'] == 3
    assert first['total_pages'] == second['total_pages'] == 2
    assert len(first['items']) == 2 and len(second['items']) == 1
    assert not ({row['id'] for row in first['items']} & {row['id'] for row in second['items']})
    last = loaded.get('/api/v1/units?page=99').json()
    assert last['items'] == [] and last['total'] == 3
    huge = loaded.get('/api/v1/units', params={'page': str(10**40)}).json()
    assert huge['items'] == [] and huge['total'] == 3
    assert loaded.get('/api/v1/units/' + str(2**63)).status_code == 422


@pytest.mark.parametrize('query', ['page=0', 'page_size=0', 'page_size=101', 'q=', 'q=%20%20', 'q=' + 'a'*201])
def test_invalid_search_inputs(client, query):
    assert client.get('/api/v1/units?' + query).status_code == 422


def test_metadata_and_indicators(loaded):
    metadata = loaded.get('/api/v1/catalog/metadata').json()
    assert metadata['status'] == 'loaded' and metadata['total_units'] == 3
    assert metadata['districts'] == ['São Mateus', 'Sé']
    assert set(metadata['types']) == {'CRAS', 'CREAS', 'CENTRO_POP'}
    assert metadata['sources'][0]['url'] == 'https://example.org/test-only'
    indicators = loaded.get('/api/v1/indicators').json()
    assert indicators['missing_district_count'] == 1
    assert sum(indicators['by_type'].values()) == indicators['total_units'] == 3
    assert sum(indicators['by_district'].values()) + indicators['missing_district_count'] == 3


def test_unloaded_metadata_has_no_fake_options(client):
    metadata = client.get('/api/v1/catalog/metadata').json()
    assert metadata['status'] == 'not_loaded'
    assert metadata['total_units'] is None and metadata['sources'] == [] and metadata['districts'] == []


def test_cli_dry_run_does_not_create_database(tmp_path, document):
    path = save(tmp_path, document)
    db = tmp_path/'must-not-exist.db'
    env = {**os.environ, 'DATABASE_URL': 'sqlite:///' + db.as_posix(), 'PYTHONUTF8': '1'}
    command = [sys.executable, '-m', 'app.cli', 'import-catalog', '--input', str(path), '--dry-run']
    result = subprocess.run(command, env=env, capture_output=True, text=True, encoding='utf-8', timeout=30)
    assert result.returncode == 0 and json.loads(result.stdout)['status'] == 'validated'
    assert not db.exists()
    path.write_text('invalid JSON', encoding='utf-8')
    result = subprocess.run(command, env=env, capture_output=True, text=True, encoding='utf-8', timeout=30)
    assert result.returncode == 1 and not db.exists()


def test_official_catalog_reproduction_and_import(client, tmp_path):
    shutil.copytree(DATA/'raw', tmp_path/'raw')
    spec = importlib.util.spec_from_file_location('official_collector', DATA/'collect.py')
    collector = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(collector)
    collector.ROOT = tmp_path
    collector.build()  # Offline: only retained institutional snapshots are read.
    rebuilt = tmp_path/'processed/catalog.json'
    assert rebuilt.read_bytes() == (DATA/'processed/catalog.json').read_bytes()
    generator, session = session_for_client()
    report = CatalogImportService(CatalogRepository(session)).import_file(rebuilt)
    generator.close()
    assert report['unit_count'] == 92 and report['source_count'] == 14
    indicators = client.get('/api/v1/indicators').json()
    assert indicators['by_type'] == {'CRAS': 54, 'CREAS': 32, 'CENTRO_POP': 6}
    assert indicators['missing_district_count'] == 92
    assert client.get('/api/v1/catalog/metadata').json()['districts'] == []


def test_snapshots_contain_only_institutional_fields():
    for path in (DATA/'raw').glob('*.json'):
        if path.name == 'manifest.json': continue
        snapshot = json.loads(path.read_text(encoding='utf-8'))
        for record in snapshot['records']:
            assert set(record) == {'name', 'fields'}
            assert set(record['fields']) <= {'address', 'district', 'phone', 'email', 'opening_hours'}


def test_collector_removes_staff_before_snapshot():
    spec = importlib.util.spec_from_file_location('privacy_collector', DATA/'collect.py')
    collector = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(collector)
    from bs4 import BeautifulSoup
    node = BeautifulSoup('<div><p>CRAS Exemplo<br>Responsável: Nome sintético privado<br>'
                         'Endereço: : Rua de Testes, 1<br>Telefone: (11) 0000-0000</p></div>', 'html.parser')
    result = collector.extract_records(node)
    assert result == [{'name': 'CRAS Exemplo', 'fields': {'address': 'Rua de Testes, 1', 'phone': '(11) 0000-0000'}}]
    assert 'privado' not in json.dumps(result)
