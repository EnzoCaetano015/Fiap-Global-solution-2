"""AWS Academy preparation and explicit deployment. Never stores credentials."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import tempfile
import time
import zipfile

ROOT = Path(__file__).resolve().parents[2]
EXCLUDED = {'.git', '.aws', '.venv', 'node_modules', '__pycache__', '.pytest_cache', 'dist', 'test-results', 'playwright-report'}


def package(output):
    """Only application/deployment directories are eligible, never the home folder."""
    paths = []
    for relative in ['src/backend/app', 'src/frontend', 'data', 'infra/docker', 'infra/aws']:
        for directory, dirs, files in os.walk(ROOT / relative):
            dirs[:] = sorted(d for d in dirs if d not in EXCLUDED)
            for name in sorted(files):
                path = Path(directory) / name
                if path.is_symlink() or name.startswith('.env') or name == 'runtime.env' or name.endswith(('.pyc', '.db', '.db-wal', '.db-shm', '.tsbuildinfo')):
                    continue
                paths.append(path)
    paths.extend(ROOT / p for p in ['compose.yaml', '.dockerignore', 'src/backend/requirements.lock.txt'])
    output.mkdir(parents=True, exist_ok=True)
    temporary = output / 'release.zip'
    with zipfile.ZipFile(temporary, 'w', compression=zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(set(paths)):
            content = path.read_bytes()
            if re.search(rb'(gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{50,}|AKIA[0-9A-Z]{16}|ASIA[0-9A-Z]{16}|-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----)', content):
                raise ValueError('Potential credential in package: ' + str(path.relative_to(ROOT)))
            entry = zipfile.ZipInfo(path.relative_to(ROOT).as_posix(), date_time=(2026, 1, 1, 0, 0, 0))
            entry.create_system = 3
            entry.external_attr = (0o100644 << 16)
            entry.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(entry, content)
    sha = hashlib.sha256(temporary.read_bytes()).hexdigest()
    target = output / (sha + '.zip')
    temporary.replace(target)
    return target, sha


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['package', 'preflight', 'plan', 'provision', 'release', 'status'])
    parser.add_argument('--profile', default='academy')
    parser.add_argument('--region', default='us-east-1')
    parser.add_argument('--account', help='Expected Academy account ID; required for every online action.')
    parser.add_argument('--stack', default='perto-de-voce-academy')
    parser.add_argument('--instance-profile', default='LabInstanceProfile')
    parser.add_argument('--instance-type', default='t3.small', choices=['t3.small', 't3.medium', 't2.small', 't2.medium'])
    parser.add_argument('--public-cidr', help='Enable ports 80/443 for this CIDR. Omit to keep all public ingress closed.')
    parser.add_argument('--site', default=':80', help=':80 for SSM preview, or a public IPv4/DNS hostname for automatic HTTPS.')
    parser.add_argument('--origin', default='http://localhost:8080')
    parser.add_argument('--execute', action='store_true', help='Explicitly allow resource creation or application replacement.')
    args = parser.parse_args()
    if args.action == 'package':
        artifact, sha = package(ROOT / '.artifacts')
        print(json.dumps({'artifact': str(artifact), 'sha256': sha}))
        return
    if not args.account or not re.fullmatch(r'\d{12}', args.account):
        parser.error('--account must be the 12-digit AWS Academy account ID; no implicit use of personal accounts.')
    if not re.fullmatch(r'[a-zA-Z][-a-zA-Z0-9]{0,100}', args.stack):
        parser.error('Invalid stack name.')
    if args.site != ':80' and not re.fullmatch(r'[a-z0-9](?:[a-z0-9.-]*[a-z0-9])?', args.site):
        parser.error('--site must be :80 or a public IPv4/DNS hostname, without scheme/path.')
    if not re.fullmatch(r'https?://[A-Za-z0-9.:-]+', args.origin):
        parser.error('Invalid origin.')
    if args.public_cidr:
        import ipaddress
        ipaddress.IPv4Network(args.public_cidr, strict=True)
        if args.site == ':80':
            parser.error('Public ingress requires a public IPv4/DNS hostname and HTTPS origin; use SSM for HTTP previews.')
        if args.origin != 'https://' + args.site:
            parser.error('Public origin must be https:// followed by the site hostname.')
    def aws(*parts):
        result = subprocess.run(['aws', *parts, '--profile', args.profile, '--region', args.region, '--output', 'json', '--no-cli-pager'], capture_output=True, text=True, encoding='utf-8', env={**os.environ, 'PYTHONIOENCODING': 'utf-8', 'PYTHONUTF8': '1'})
        if result.returncode:
            raise RuntimeError(result.stderr.strip())
        if not result.stdout.strip():
            return {}
        try:
            return json.loads(result.stdout)
        except json.JSONDecodeError:
            return {'message': result.stdout.strip()}
    identity = aws('sts', 'get-caller-identity')
    if identity['Account'] != args.account:
        raise ValueError('Authenticated account differs from expected Academy account; no changes made.')
    template = ROOT / 'infra/aws/stack.json'
    aws('cloudformation', 'validate-template', '--template-body', 'file://' + str(template))
    if args.action == 'preflight':
        # Academy credentials may not permit iam:GetInstanceProfile. No IAM write is attempted.
        print(json.dumps({'account': identity['Account'], 'region': args.region, 'profile': args.profile, 'template': 'valid', 'existing_instance_profile': args.instance_profile}))
        return
    parameters = {'ExistingInstanceProfile': args.instance_profile, 'InstanceType': args.instance_type,
                  'EnablePublicWeb': str(bool(args.public_cidr)).lower(), 'WebIngressCidr': args.public_cidr or '127.0.0.1/32'}
    if args.action in ['plan', 'provision']:
        # Pin the initially resolved AMI. Re-resolving "latest" on each update
        # could replace the EC2 while the retained single-attach EBS is in use.
        summaries = aws('cloudformation', 'list-stacks')['StackSummaries']
        existing = any(s['StackName'] == args.stack and s['StackStatus'] != 'DELETE_COMPLETE' for s in summaries)
        if existing:
            previous = aws('cloudformation', 'describe-stacks', '--stack-name', args.stack)['Stacks'][0]
            previous_parameters = {p['ParameterKey']: p['ParameterValue'] for p in previous.get('Parameters', [])}
            if previous_parameters.get('AmiId'):
                parameters['AmiId'] = previous_parameters['AmiId']
        if 'AmiId' not in parameters:
            parameters['AmiId'] = aws('ssm', 'get-parameter', '--name', '/aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-x86_64')['Parameter']['Value']
        command = ['cloudformation', 'deploy', '--template-file', str(template), '--stack-name', args.stack,
                   '--parameter-overrides', *[f'{k}={v}' for k, v in parameters.items()], '--no-fail-on-empty-changeset']
        if args.action == 'plan':
            command.append('--no-execute-changeset')
        elif not args.execute:
            parser.error('Provisioning creates billable resources; use --execute only after reviewing the plan and Academy budget.')
        print(json.dumps(aws(*command)))
        return
    stacks = aws('cloudformation', 'describe-stacks', '--stack-name', args.stack)
    outputs = {o['OutputKey']: o['OutputValue'] for o in stacks['Stacks'][0].get('Outputs', [])}
    if args.action == 'status':
        print(json.dumps({'status': stacks['Stacks'][0]['StackStatus'], **outputs}))
        return
    if not args.execute:
        parser.error('Release replaces the running application; review configuration and pass --execute.')
    if 'InstanceId' not in outputs:
        parser.error('Stack has no instance yet; execute the reviewed provisioning plan before releasing.')
    stack_parameters = {p['ParameterKey']: p['ParameterValue'] for p in stacks['Stacks'][0]['Parameters']}
    if stack_parameters.get('EnablePublicWeb') == 'true' and (args.site == ':80' or args.origin != 'https://' + args.site):
        parser.error('This stack has public ingress: release requires a public IPv4/DNS hostname and matching HTTPS origin.')
    instances = aws('ssm', 'describe-instance-information', '--filters', 'Key=InstanceIds,Values=' + outputs['InstanceId'])
    if not any(i['PingStatus'] == 'Online' for i in instances['InstanceInformationList']):
        raise RuntimeError('Instance is not online in SSM; inspect Academy role and bootstrap before releasing.')
    artifact, sha = package(ROOT / '.artifacts')
    aws('s3api', 'put-object', '--bucket', outputs['ArtifactsBucket'], '--key', f'releases/{sha}.zip', '--body', str(artifact), '--server-side-encryption', 'AES256')
    # Send the reviewed script itself; no dependency on cloning the private GitHub repository.
    script = (ROOT / 'infra/aws/release.sh').read_text(encoding='utf-8')
    invocation = '\n'.join(['cat > /tmp/perto-release.sh <<\'PERTO_SCRIPT\'', script, 'PERTO_SCRIPT',
        'bash /tmp/perto-release.sh ' + ' '.join(shlex.quote(v) for v in [outputs['ArtifactsBucket'], sha, args.site, args.origin])])
    with tempfile.TemporaryDirectory() as directory:
        payload = Path(directory) / 'ssm.json'
        payload.write_text(json.dumps({'commands': [invocation], 'executionTimeout': ['1800']}), encoding='utf-8')
        command = aws('ssm', 'send-command', '--instance-ids', outputs['InstanceId'], '--document-name', 'AWS-RunShellScript', '--parameters', 'file://' + str(payload))['Command']['CommandId']
    print(json.dumps({'command_id': command, 'release': sha}))
    for _ in range(180):
        time.sleep(10)
        state = aws('ssm', 'list-command-invocations', '--command-id', command, '--details')['CommandInvocations']
        if state and state[0]['Status'] in ['Success', 'Failed', 'Cancelled', 'TimedOut']:
            print(json.dumps(state[0]))
            if state[0]['Status'] != 'Success': raise RuntimeError('Release failed; inspect the command output.')
            return
    raise TimeoutError('Command still pending; inspect SSM command_id before retrying.')


if __name__ == '__main__':
    main()
