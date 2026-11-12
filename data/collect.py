"""Collect public institutional fields, or reproduce the catalog offline.

HTML and staff names are never saved. Snapshots contain only allowlisted fields.
Run using the backend virtual environment. See data/README.md.
"""
import argparse
import hashlib
import json
import re
import unicodedata
from collections import Counter
from pathlib import Path
from urllib.parse import urljoin, urlsplit

import httpx
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent
BASE = 'https://www2.prefeitura.sp.gov.br'
PAGES = {
    'CRAS': '/web/assistencia_social/w/protecao_social_basica/1906',
    'CREAS': '/web/assistencia_social/w/protecao_social_especial/2003',
    'CENTRO_POP': '/web/assistencia_social/w/protecao_social_especial/161192',
}
DESCRIPTIONS = {
    'CRAS': 'Unidade de proteção social básica para orientação e acompanhamento de famílias e acesso à rede socioassistencial.',
    'CREAS': 'Unidade de proteção social especializada para pessoas e famílias em situações de risco social ou violação de direitos.',
    'CENTRO_POP': 'Unidade de referência especializada para atendimento e orientação de pessoas em situação de rua.',
}
ZONES = {'CENTRO', 'ZONA LESTE', 'ZONA NORTE', 'ZONA OESTE', 'ZONA SUL'}
LABEL = re.compile(r'(Respons[aá]vel|Endere[çc]o|Hor[aá]rio(?: de atendimento| de funcionamento)?|E-?mail|Telefones?|Distrito)\s*:', re.I)
HEAD = re.compile(r'^(?:CRAS|CREAS|Centro\s+POP)\s+\S', re.I)


def fold(value):
    return ' '.join(''.join(c for c in unicodedata.normalize('NFKD', value) if not unicodedata.combining(c)).casefold().split())


def dump(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    # The reviewed snapshots/manifests use CRLF. Generate identical bytes on
    # Linux and Windows rather than relying on the host's newline conversion.
    text = json.dumps(value, ensure_ascii=False, indent=2) + '\n'
    path.write_bytes(text.replace('\n', '\r\n').encode('utf-8'))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def stable_id(value):
    return int(hashlib.sha256(value.encode('utf-8')).hexdigest()[:12], 16)


def content(html):
    soup = BeautifulSoup(html, 'html.parser')
    node = soup.select_one('.psp-agencies-content__content')
    if node is None:
        raise ValueError('Conteúdo institucional não encontrado; revisar o seletor antes da coleta.')
    return node


def extract_records(node):
    records, current = [], None
    for br in node.find_all('br'):
        br.replace_with('\n')
    for paragraph in node.find_all(['p', 'h2', 'h3', 'h4', 'li']):
        for raw_line in paragraph.get_text(' ', strip=True).splitlines():
            line = ' '.join(raw_line.split())
            matches = list(LABEL.finditer(line))
            if HEAD.match(line):
                name = line[:matches[0].start()].strip() if matches else line
                current = {'name': name, 'fields': {}}
                records.append(current)
            if current is None:
                continue
            for index, match in enumerate(matches):
                label = fold(match.group(1))
                if label == 'responsavel':
                    continue
                end = matches[index + 1].start() if index + 1 < len(matches) else len(line)
                value = line[match.end():end].strip(' :')
                field = ('address' if label == 'endereco' else 'opening_hours' if label.startswith('horario')
                         else 'email' if label in {'e-mail', 'email'} else 'phone' if label.startswith('telefone') else 'district')
                if value:
                    current['fields'][field] = value
    return records


def refresh(collected_on):
    entries = []
    with httpx.Client(follow_redirects=True, timeout=45, headers={'User-Agent': 'Mozilla/5.0 (PertoDeVoce academic catalog)'}) as client:
        for kind, path in PAGES.items():
            parent_url = BASE + path
            response = client.get(parent_url)
            response.raise_for_status()
            article = content(response.text)
            links = [(a.get_text(' ', strip=True).upper(), urljoin(BASE, a['href'])) for a in article.find_all('a', href=True)]
            regions = [(label, url) for label, url in links if label in ZONES]
            if len(regions) < 4:
                raise ValueError(f'Lista de regiões incompleta para {kind}.')
            for zone, url in regions:
                if not urlsplit(url).hostname.endswith('prefeitura.sp.gov.br'):
                    raise ValueError('Link de região fora do portal oficial.')
                # Keep the same public alternative host for all regional pages.
                url = BASE + urlsplit(url).path
                result = client.get(url)
                result.raise_for_status()
                records = extract_records(content(result.text))
                if not records or not all(record['fields'].get('address') for record in records):
                    raise ValueError(f'Extração incompleta: {kind} / {zone}; não publicar.')
                source = {
                    'id': stable_id(url), 'url': url, 'title': f'{kind.replace("_", " ")} — {zone}',
                    'collected_on': collected_on, 'notes': 'Recorte institucional; responsáveis removidos antes de salvar. Sem confirmação por telefone.',
                }
                snapshot = {'schema_version': 1, 'source': source, 'type': kind, 'region': zone, 'records': records}
                relative = f'raw/{kind.lower()}-{fold(zone).replace(" ", "-")}.json'
                dump(ROOT/relative, snapshot)
                entries.append({'path': relative, 'sha256': digest(ROOT/relative), 'response_sha256': hashlib.sha256(result.content).hexdigest(),
                                'parent_url': parent_url, 'source_url': url, 'records': len(records)})
                print(f'{kind} / {zone}: {len(records)} registros institucionais')
    dump(ROOT/'raw/manifest.json', {
        'schema_version': 1, 'collected_on': collected_on,
        'snapshot_kind': 'institutional-field-extract; not the full original HTML',
        'notes': 'Hashes response_sha256 referem-se ao HTML recebido em memória e não retido. sha256 refere-se ao recorte salvo.',
        'sources': entries,
    })


def build():
    manifest = json.loads((ROOT/'raw/manifest.json').read_text(encoding='utf-8'))
    sources, units, seen = [], [], set()
    for entry in manifest['sources']:
        path = ROOT/entry['path']
        if digest(path) != entry['sha256']:
            raise ValueError(f'Snapshot alterado: {entry["path"]}')
        snapshot = json.loads(path.read_text(encoding='utf-8'))
        source = snapshot['source']
        sources.append(source)
        for row in snapshot['records']:
            name = ' '.join(unicodedata.normalize('NFC', row['name']).split())
            key = f'{snapshot["type"]}:{fold(name)}'
            if key in seen:
                raise ValueError(f'Unidade duplicada: {name}')
            seen.add(key)
            fields = {field: row['fields'].get(field) for field in ['address', 'district', 'phone', 'email', 'opening_hours']}
            units.append({'id': stable_id(key), 'name': name, 'type': snapshot['type'], 'description': DESCRIPTIONS[snapshot['type']],
                          **fields, 'latitude': None, 'longitude': None, 'source_id': source['id'],
                          'source_url': source['url'], 'verified_on': source['collected_on']})
    units.sort(key=lambda row: (row['type'], fold(row['name'])))
    catalog = {'schema_version': 1, 'collected_on': manifest['collected_on'], 'sources': sources, 'units': units}
    dump(ROOT/'processed/catalog.json', catalog)
    dump(ROOT/'processed/manifest.json', {
        'schema_version': 1, 'catalog_sha256': digest(ROOT/'processed/catalog.json'),
        'raw_manifest_sha256': digest(ROOT/'raw/manifest.json'), 'unit_count': len(units),
        'by_type': dict(Counter(row['type'] for row in units)),
        'missing': {field: sum(not row[field] for row in units) for field in ['address', 'district', 'phone', 'email', 'opening_hours', 'latitude', 'longitude']},
        'review': 'Conferência documental da extração; sem confirmação presencial ou telefônica. Descrições editoriais por tipo, baseadas nas páginas de apresentação.',
        'limitations': ['Distrito não é inferido de bairro ou nome da unidade.', 'Nenhuma coordenada ou informação de acessibilidade foi presumida.',
                        'Catálogo documenta as listas consultadas; não garante que os registros estejam atualizados ou que haja atendimento disponível.'],
    })
    print(f'Catálogo reproduzido: {len(units)} unidades. SHA-256: {digest(ROOT/"processed/catalog.json")}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--refresh', action='store_true', help='Consulta as fontes oficiais; sem esta opção, reproduz offline.')
    parser.add_argument('--collected-on', help='Data real da coleta, AAAA-MM-DD; obrigatória ao atualizar.')
    args = parser.parse_args()
    if args.refresh:
        from datetime import date
        if not args.collected_on:
            parser.error('--refresh exige --collected-on')
        date.fromisoformat(args.collected_on)
        refresh(args.collected_on)
    build()
