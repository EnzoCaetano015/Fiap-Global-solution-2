"""Administrative local commands; no public import endpoint."""
import argparse
import json
from pathlib import Path

from pydantic import ValidationError
from sqlalchemy.exc import SQLAlchemyError

from .core.database import SessionLocal, init_db
from .modules.catalog.repository import CatalogRepository
from .modules.catalog.service import CatalogImportService


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    importer = commands.add_parser('import-catalog', help='Valida e importa o catálogo offline em uma transação.')
    importer.add_argument('--input', type=Path, default=Path(__file__).resolve().parents[3] / 'data/processed/catalog.json')
    importer.add_argument('--dry-run', action='store_true', help='Valida arquivos sem criar ou modificar o banco.')
    args = parser.parse_args()
    try:
        # Validate before init_db so invalid files/dry runs do not create a database.
        service = CatalogImportService(None)
        report = service.import_file(args.input, dry_run=True)
        if not args.dry_run:
            init_db()
            with SessionLocal() as session:
                report = CatalogImportService(CatalogRepository(session)).import_file(args.input)
        print(json.dumps(report, ensure_ascii=False))
        return 0
    except ValidationError as error:
        print(json.dumps({'error': 'Catálogo inválido', 'details': [
            {'loc': list(item['loc']), 'msg': item['msg']} for item in error.errors()
        ]}, ensure_ascii=False))
    except (ValueError, OSError):
        print(json.dumps({'error': 'Arquivos ausentes, corrompidos ou inconsistentes. Importação recusada.'}, ensure_ascii=False))
    except SQLAlchemyError:
        print(json.dumps({'error': 'Falha na persistência. A transação foi revertida.'}, ensure_ascii=False))
    return 1


if __name__ == '__main__':
    raise SystemExit(main())
