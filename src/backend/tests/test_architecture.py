"""Protect the layer boundaries introduced by the ArchBase rules."""
import ast
from pathlib import Path

MODULES = Path(__file__).resolve().parents[1] / 'app' / 'modules'


def imports(path):
    tree = ast.parse(path.read_text(encoding='utf-8'))
    return [node.module or '' for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)] + [
        alias.name for node in ast.walk(tree) if isinstance(node, ast.Import) for alias in node.names
    ]


def test_services_do_not_import_sql_or_http_responses():
    for path in MODULES.glob('*/service.py'):
        dependencies = imports(path)
        assert not any(name.startswith(('sqlalchemy', 'sqlite3')) or name.endswith(('models', 'router', 'responses')) for name in dependencies), path


def test_schemas_are_independent_of_application_and_persistence():
    for path in MODULES.glob('*/schemas.py'):
        assert not any(name.endswith(('models', 'repository', 'service', 'router')) or name.startswith(('sqlalchemy', 'fastapi')) for name in imports(path)), path


def test_routers_delegate_without_importing_persistence():
    for path in MODULES.glob('*/router.py'):
        assert not any(name.endswith(('repository', 'models', 'database')) or name.startswith('sqlalchemy') for name in imports(path)), path


def test_repositories_do_not_depend_on_transport_or_services():
    for path in MODULES.glob('*/repository.py'):
        assert not any(name.endswith(('router', 'service', 'schemas')) for name in imports(path)), path
