import hashlib
import json
from pathlib import Path

from .import_schemas import CatalogDocument


def load_catalog(path: Path) -> CatalogDocument:
    """Offline validation; no DB access and no network requests."""
    data = path.read_bytes()
    manifest = json.loads(path.with_name('manifest.json').read_text(encoding='utf-8'))
    if hashlib.sha256(data).hexdigest() != manifest.get('catalog_sha256'):
        raise ValueError('Checksum do catálogo não corresponde ao manifesto.')
    catalog = CatalogDocument.model_validate_json(data)
    if manifest.get('unit_count') != len(catalog.units):
        raise ValueError('Contagem do manifesto diverge do catálogo.')
    return catalog
