import contextlib
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch
import zipfile

SPEC = importlib.util.spec_from_file_location('deployment', Path(__file__).parents[1]/'aws/manage.py')
deployment = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(deployment)


class DeploymentSafetyTests(unittest.TestCase):
    def test_package_reproducible_and_excludes_local_secrets(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            for name in ['compose.yaml', '.dockerignore', 'src/backend/requirements.lock.txt', 'src/backend/app/main.py',
                         'src/frontend/index.html', 'src/frontend/.env', 'src/frontend/.aws/credentials', 'data/catalog.db', 'data/official.json']:
                path=root/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_text('example',encoding='utf-8')
            with patch.object(deployment,'ROOT',root):
                first,sha=deployment.package(root/'artifacts')
                expected=first.read_bytes()
                second,other=deployment.package(root/'artifacts')
                self.assertEqual((sha,expected),(other,second.read_bytes()))
                with zipfile.ZipFile(second) as archive:
                    self.assertIn('data/official.json',archive.namelist())
                    self.assertTrue(all((entry.external_attr >> 16) & 0o777 == 0o644 for entry in archive.infolist()))
                    self.assertNotIn('data/catalog.db',archive.namelist())
                    self.assertFalse(any('.env' in name or '.aws' in name for name in archive.namelist()))

    def test_potential_token_prevents_packaging(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder); path=root/'src/backend/app/main.py';path.parent.mkdir(parents=True)
            path.write_text('ghp_'+'a'*40,encoding='utf-8')
            for name in ['.dockerignore','compose.yaml','src/backend/requirements.lock.txt']:
                (root/name).write_text('example',encoding='utf-8')
            with patch.object(deployment,'ROOT',root),self.assertRaises(ValueError):
                deployment.package(root/'artifacts')

    def test_online_action_requires_expected_account_before_any_aws_call(self):
        with patch('sys.argv',['manage.py','provision']),patch.object(subprocess,'run') as run,contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit):deployment.main()
            run.assert_not_called()

    def test_wrong_account_stops_before_any_cloudformation_call(self):
        result=subprocess.CompletedProcess([],0,json.dumps({'Account':'111111111111'}),'')
        with patch('sys.argv',['manage.py','provision','--account','222222222222','--execute']),patch.object(subprocess,'run',return_value=result) as run:
            with self.assertRaises(ValueError):deployment.main()
            self.assertEqual(run.call_count,1)
            self.assertEqual(run.call_args.args[0][1:3],['sts','get-caller-identity'])

    def test_public_http_is_rejected_before_aws(self):
        with patch('sys.argv',['manage.py','provision','--account','111111111111','--public-cidr','0.0.0.0/0']),patch.object(subprocess,'run') as run,contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit):deployment.main()
            run.assert_not_called()

    def test_provision_without_execute_never_deploys(self):
        def fake(command,**kwargs):
            if command[1:3]==['sts','get-caller-identity']:body={'Account':'111111111111'}
            elif command[1:3]==['cloudformation','list-stacks']:body={'StackSummaries':[]}
            elif command[1:3]==['ssm','get-parameter']:body={'Parameter':{'Value':'ami-test'}}
            else:body={}
            return subprocess.CompletedProcess(command,0,json.dumps(body),'')
        with patch('sys.argv',['manage.py','provision','--account','111111111111']),patch.object(subprocess,'run',side_effect=fake) as run,contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit):deployment.main()
            self.assertFalse(any(call.args[0][1:3]==['cloudformation','deploy'] for call in run.call_args_list))


if __name__=='__main__': unittest.main()
