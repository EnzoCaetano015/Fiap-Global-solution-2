"""Operational probe: only public synthetic fixtures, no citizen data or request logging."""
import argparse
import http.client
import json
from pathlib import Path
import socket
import ssl
import subprocess

API_PROBE = """import json,urllib.request
base='http://localhost:8000/api/v1'
def get(path):return json.load(urllib.request.urlopen(base+path,timeout=5))
assert get('/health')['status']=='ok'
metadata=get('/catalog/metadata')
assert metadata['status']=='loaded' and metadata['total_units']>0
assert get('/catalog/quality')['total_units']==metadata['total_units']
request=urllib.request.Request(base+'/recommendations',data=json.dumps({'need':'Cadastro Único'}).encode(),headers={'Content-Type':'application/json'})
result=json.load(urllib.request.urlopen(request,timeout=5))
assert result['status']=='available' and any(item['type']=='CRAS' for item in result['items'])
"""


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--instance-id',required=True);parser.add_argument('--region',required=True)
    args=parser.parse_args()
    current=Path('/opt/perto/current')
    healthy=0
    try:
        subprocess.run(['docker','compose','--env-file','runtime.env','exec','-T','api','python','-c',API_PROBE],cwd=current,check=True,capture_output=True,timeout=35)
        config=dict(line.split('=',1) for line in (current/'runtime.env').read_text().splitlines() if '=' in line)
        site=config['SITE_ADDRESS']
        if site==':80':
            connection=http.client.HTTPConnection('127.0.0.1',80,timeout=5)
            connection.request('GET','/');response=connection.getresponse();body=response.read();connection.close()
        else:
            # Connect to loopback but verify the real public TLS hostname/IP.
            # No public-IP hairpin, self-signed exception or disabled certificate check.
            context=ssl.create_default_context()
            with socket.create_connection(('127.0.0.1',443),timeout=5) as plain:
                with context.wrap_socket(plain,server_hostname=site) as secure:
                    secure.sendall(f'GET / HTTP/1.1\r\nHost: {site}\r\nConnection: close\r\n\r\n'.encode())
                    response=http.client.HTTPResponse(secure);response.begin();body=response.read()
        assert response.status==200 and b'id="root"' in body
        healthy=1
    except Exception as error:
        # Never log URLs, requests, responses or stdout from the synthetic probe.
        print('Probe failed:',type(error).__name__)
    metric=[{'MetricName':'ApplicationHealthy','Dimensions':[{'Name':'InstanceId','Value':args.instance_id}],'Value':healthy,'Unit':'Count'}]
    result=subprocess.run(['aws','cloudwatch','put-metric-data','--namespace','PertoDeVoce/Academy','--metric-data',json.dumps(metric),'--region',args.region,'--no-cli-pager'],capture_output=True,text=True,timeout=15)
    if result.returncode:raise RuntimeError('CloudWatch metric publication failed; inspect Academy permissions.')
    print('ApplicationHealthy='+str(healthy))


if __name__=='__main__':main()
