"""Offline evaluation of synthetic cases only. Never records runtime user requests."""
import argparse
import hashlib
import json
import re
from pathlib import Path

from ...core.text import fold
from .engine import RecommendationEngine
from .profiles import load_profiles

ROOT = Path(__file__).resolve().parents[5]
DATA = ROOT / 'data/recommendation'


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def baseline(engine: RecommendationEngine, need: str) -> list[str]:
    text = engine.normalize(need)
    counts = []
    for profile in engine.document.profiles:
        count = sum(bool(re.search(r'(?<!\w)' + re.escape(engine.normalize(term)) + r'(?!\w)', text))
                    for term in profile.keywords)
        counts.append((count, profile.type.value))
    counts.sort(key=lambda row: (-row[0], row[1]))
    if counts[0][0] == 0:
        return []
    return [kind for count, kind in counts if count == counts[0][0]][:2]


def metrics(rows: list[dict], key: str) -> dict:
    single = [row for row in rows if len(row['expected_types']) == 1]
    negatives = [row for row in rows if not row['expected_types']]
    ambiguous = [row for row in rows if len(row['expected_types']) > 1]
    def ratio(numerator, denominator):
        return round(numerator / denominator, 6) if denominator else None
    return {
        'case_count': len(rows),
        'single_label_case_count': len(single),
        'out_of_scope_case_count': len(negatives),
        'multiple_label_case_count': len(ambiguous),
        'single_label_top1_accuracy': ratio(sum(bool(row[key]) and row[key][0] in row['expected_types'] for row in single), len(single)),
        'coverage': ratio(sum(bool(row[key]) for row in rows), len(rows)),
        'out_of_scope_detection': ratio(sum(not row[key] for row in negatives), len(negatives)),
        'multiple_label_exact_match': ratio(sum(set(row[key]) == set(row['expected_types']) for row in ambiguous), len(ambiguous)),
        'exact_match_rate': ratio(sum(set(row[key]) == set(row['expected_types']) for row in rows), len(rows)),
    }


def label_metrics(rows: list[dict], key: str) -> dict:
    """Multilabel binary confusion per type; undefined P/R/F1 are reported as zero."""
    result = {}
    def divide(n, d):
        return n / d if d else 0.0
    def scores(tp, fp, fn):
        precision, recall = divide(tp, tp+fp), divide(tp, tp+fn)
        return {'precision': round(precision, 6), 'recall': round(recall, 6),
                'f1': round(divide(2*tp, 2*tp+fp+fn), 6)}
    for kind in ['CRAS', 'CREAS', 'CENTRO_POP']:
        tp = fp = fn = tn = 0
        for row in rows:
            expected, predicted = kind in row['expected_types'], kind in row[key]
            tp += int(expected and predicted)
            fp += int(not expected and predicted)
            fn += int(expected and not predicted)
            tn += int(not expected and not predicted)
        result[kind] = {**scores(tp, fp, fn), 'support': tp+fn,
                        'confusion': {'tp': tp, 'fp': fp, 'fn': fn, 'tn': tn}}
    totals = {name: sum(row['confusion'][name] for row in result.values()) for name in ['tp', 'fp', 'fn']}
    return {'by_type': result, 'micro': scores(**totals),
            'macro': {name: round(sum(row[name] for row in result.values())/3, 6) for name in ['precision','recall','f1']},
            'zero_division': 0}


def regression(engine):
    """Previously seen V1 cases are regression checks, never a new blind evaluation."""
    archive = DATA / 'versions/1.0.0'
    manifest = json.loads((archive/'archive.json').read_text(encoding='utf-8'))
    for relative, expected in manifest['files'].items():
        if digest(archive/relative) != expected:
            raise ValueError('Arquivo histórico alterado: ' + relative)
    suite = json.loads((archive/'data/recommendation/evaluation.json').read_text(encoding='utf-8'))
    rows = [{**case, 'predicted_types': [m.profile.type.value for m in engine.recommend(case['need'])]} for case in suite['cases']]
    return {**metrics(rows, 'predicted_types'), 'status': 'Known regression cases from V1; used in development, not held out.',
            'failures': [row['id'] for row in rows if set(row['expected_types']) != set(row['predicted_types'])]}


def evaluate() -> dict:
    frozen = json.loads((DATA / 'frozen.json').read_text(encoding='utf-8'))
    for relative, expected in frozen['files'].items():
        if digest(ROOT / relative) != expected:
            raise ValueError(f'Arquivo congelado alterado: {relative}; criar e documentar uma nova versão antes de avaliar.')
    suite = json.loads((DATA / 'evaluation.json').read_text(encoding='utf-8'))
    development = json.loads((DATA / 'development.json').read_text(encoding='utf-8'))
    if suite.get('synthetic') is not True or development.get('synthetic') is not True:
        raise ValueError('A avaliação aceita apenas cenários sintéticos identificados.')
    if len(suite['cases']) < 24 or len({case['id'] for case in suite['cases']}) != len(suite['cases']):
        raise ValueError('Conjunto de avaliação insuficiente ou com IDs duplicados.')
    if {fold(case['need']) for case in suite['cases']} & {fold(case['need']) for case in development['cases']}:
        raise ValueError('Exemplos de desenvolvimento e avaliação não podem ser idênticos.')
    engine = RecommendationEngine(load_profiles())
    rows = []
    for case in suite['cases']:
        selected = engine.recommend(case['need'])
        predicted = [match.profile.type.value for match in selected]
        rows.append({**case, 'predicted_types': predicted, 'baseline_types': baseline(engine, case['need']),
                     'scores': {match.profile.type.value: round(match.score, 8) for match in engine.rank(case['need'])},
                     'outcome': 'multiple_matches' if len(predicted) > 1 else 'matched' if predicted else 'no_match'})
    model_metrics = metrics(rows, 'predicted_types')
    baseline_metrics = metrics(rows, 'baseline_types')
    return {'profile_version': engine.document.version, 'synthetic': True,
            'review_status': 'Avaliação técnica automatizada para trabalho acadêmico individual, com casos sintéticos preparados pelo agente. Sem estudo com cidadãos ou profissionais.',
            'frozen_files': frozen['files'], 'evaluation_sha256': digest(DATA / 'evaluation.json'),
            'parameters': {'minimum_similarity': engine.document.minimum_similarity, 'selection': 'all_independently_supported_types', 'method': engine.document.method},
            'model': model_metrics, 'baseline': baseline_metrics,
            'label_metrics': {'model': label_metrics(rows, 'predicted_types'), 'baseline': label_metrics(rows, 'baseline_types')},
            'regression': regression(engine),
            'failures': [row['id'] for row in rows if set(row['predicted_types']) != set(row['expected_types'])],
            'limitations': ['Apenas três perfis editoriais, não 92 exemplos independentes.', 'Casos sintéticos do mesmo autor não demonstram generalização.',
                            'Correspondência lexical não compreende negação, contexto ou ironia com confiabilidade.',
                            'Não mede elegibilidade, atendimento, vagas, distância ou impacto social.'], 'cases': rows}


def markdown(report: dict) -> str:
    lines = ['# Avaliação sintética da orientação', '', report['review_status'], '',
             f"Perfis {report['profile_version']}; limiar {report['parameters']['minimum_similarity']}; seleção por evidência positiva independente.", '',
             '| Medida | Híbrido TF-IDF/evidência | Palavras-chave |', '| --- | --- | --- |']
    for key, label in [('single_label_top1_accuracy', 'Acerto no primeiro resultado — casos de tipo único'), ('coverage', 'Cobertura — qualquer resultado'),
                       ('out_of_scope_detection', 'Identificação de casos fora do escopo'), ('multiple_label_exact_match', 'Correspondência exata — múltiplos tipos'),
                       ('exact_match_rate', 'Correspondência exata — todos os casos')]:
        lines.append(f"| {label} | {report['model'][key]} | {report['baseline'][key]} |")
    lines += ['', f"Casos: {report['model']['case_count']}. Falhas do modelo: {', '.join(report['failures']) or 'nenhuma neste conjunto'}. Valores são proporções de 0 a 1; cobertura isolada não indica qualidade.", '',
              '| ID | Esperado | TF-IDF | Baseline |', '| --- | --- | --- | --- |']
    for row in report['cases']:
        lines.append(f"| {row['id']} | {', '.join(row['expected_types']) or 'sem correspondência'} | {', '.join(row['predicted_types']) or 'sem correspondência'} | {', '.join(row['baseline_types']) or 'sem correspondência'} |")
    lines += ['', '## Precisão, recall e F1 multirrótulo', '',
              'Cada tipo é uma decisão binária independente. TP/FP/FN/TN incluem todos os cenários, inclusive fora do escopo. Denominadores zero retornam 0; macro considera os três tipos. Similaridade não é confiança.', '',
              '| Método / tipo | Precisão | Recall | F1 | TP | FP | FN | TN |', '| --- | --- | --- | --- | --- | --- | --- | --- |']
    for method, labels in report['label_metrics'].items():
        for kind, row in labels['by_type'].items():
            c = row['confusion']
            lines.append(f"| {method} / {kind} | {row['precision']} | {row['recall']} | {row['f1']} | {c['tp']} | {c['fp']} | {c['fn']} | {c['tn']} |")
        for average in ['micro', 'macro']:
            row = labels[average]
            lines.append(f"| {method} / {average} | {row['precision']} | {row['recall']} | {row['f1']} | — | — | — | — |")
    lines += ['', '## Limitações', '', *['- ' + note for note in report['limitations']], '',
              'Perfis, parâmetros, engine e lock foram congelados antes da primeira execução deste conjunto. Os rótulos são expectativas técnicas propostas para o exercício acadêmico. Não foram ajustados para melhorar os números após a avaliação. Detalhes e hashes no JSON ao lado.']
    return '\n'.join(lines) + '\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT / 'docs/evaluation')
    args = parser.parse_args()
    report = evaluate()
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / 'recommendation.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
    (args.output / 'recommendation.md').write_text(markdown(report), encoding='utf-8', newline='\n')
    print(json.dumps({'model': report['model'], 'baseline': report['baseline'], 'failures': report['failures']}, ensure_ascii=False))


if __name__ == '__main__':
    main()
