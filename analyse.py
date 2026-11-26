"""Reproduce a model-level sensitivity analysis from a frozen public aggregate.

No network, private listings, estimated transactions or finance assumptions.
Python 3.10+, standard library only.
"""
import hashlib
import json
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / 'data/worth-more-than-new-2026-11-26.json'
EXPECTED_SHA256 = 'd4e9c1d7e06fe32e190887a0469965653141ea5aa1d7ff4993f008764a6ed807'


def rounded(value):
    return float(Decimal(str(value)).quantize(Decimal('0.1'), rounding=ROUND_HALF_UP))


def describe(label, rows):
    if not rows:
        return {'scenario': label, 'models': 0, 'listings': 0, 'median_premium_pct': None}
    premiums = [Decimal(str(r['median_vs_list_pct'])) for r in rows]
    return {
        'scenario': label,
        'models': len(rows),
        'listings': sum(r['listings'] for r in rows),
        'models_above_list': sum(p > 0 for p in premiums),
        'median_premium_pct': rounded(median(premiums)),
        'included_models': [r['marque'] + ' ' + r['model'] for r in rows],
    }


def analyse(data):
    rows = data['rows']
    names = [(r['marque'], r['model']) for r in rows]
    if len(set(names)) != len(names):
        raise ValueError('Duplicate model rows')
    for r in rows:
        if type(r['listings']) is not int or r['listings'] < 1:
            raise ValueError('Invalid listing count')
        if r['in_headline_figures'] not in ('yes', 'no'):
            raise ValueError('Unknown inclusion flag')
        if r['uk_list_price_gbp'] <= 0:
            raise ValueError('Nonpositive list price')
        recomputed = (Decimal(str(r['median_asking_gbp'])) / Decimal(str(r['uk_list_price_gbp'])) - 1) * 100
        if abs(recomputed - Decimal(str(r['median_vs_list_pct']))) > Decimal('0.06'):
            raise ValueError('Premium does not reconcile to published GBP fields')
    headline = [r for r in rows if r['in_headline_figures'] == 'yes']
    scenarios = [describe('Published headline selection', headline)]
    scenarios += [describe(f'Headline models with at least {n} listings', [r for r in headline if r['listings'] >= n]) for n in (2, 3)]
    scenarios += [describe('Headline models excluding approximate list prices', [r for r in headline if r['list_price_approximate'] == 'no'])]
    loo = [describe('Remove ' + r['marque'] + ' ' + r['model'], [x for x in headline if x is not r]) for r in headline]
    base = scenarios[0]
    controls = {
        'source_row_count': len(rows) == data['coverage']['models_with_verified_list_price'],
        'source_listing_count': sum(r['listings'] for r in rows) == data['coverage']['listings_compared'],
        'headline_model_count': base['models'] == data['summary']['models_in_headline'],
        'headline_listing_count': base['listings'] == data['summary']['listings_in_headline'],
        'headline_above_list_count': base['models_above_list'] == data['summary']['models_above_list'],
        'headline_median': base['median_premium_pct'] == data['summary']['median_premium_pct'],
        'headline_display_value': base['median_premium_pct'] == data['headline']['value'],
    }
    if not all(controls.values()):
        raise ValueError('Source headline controls failed: ' + str(controls))
    segment_checks = []
    for seg in data['summary']['segments']:
        calc = describe(seg['segment'], [r for r in headline if r['segment'] == seg['segment']])
        if calc['models'] != seg['models'] or calc['median_premium_pct'] != seg['median_pct']:
            raise ValueError('Segment controls failed')
        segment_checks.append(calc)
    return {
        'analysis_id': 'HCF-WMN-20261126-A01',
        'source_url': data['url'],
        'source_sha256': EXPECTED_SHA256,
        'unit': 'Equally weighted model-level published premiums, rounded to 0.1 percentage point',
        'controls': controls,
        'scenarios': scenarios,
        'leave_one_model_out': loo,
        'leave_one_model_out_range_pct': [min(s['median_premium_pct'] for s in loo), max(s['median_premium_pct'] for s in loo)],
        'segments_recomputed': segment_checks,
        'source_metadata_note': 'summary.series_median_premium_pct is 15.4; the three rows explicitly labelled series have median 5.3, agreeing with summary.segments. The legacy scalar is not used. The source file is preserved unchanged.',
        'limitations': ['A selected cross-section, not a market census or time series.', 'Asking prices are not achieved prices, valuations or investment returns.', 'Changing minimum listing count also changes model and segment composition.', 'Listing counts do not establish independence or distinct vehicles.', 'No inference about lending, approval, residual guarantees or future resale values.'],
    }


def main():
    raw = SOURCE.read_bytes()
    if hashlib.sha256(raw).hexdigest() != EXPECTED_SHA256:
        raise ValueError('Frozen input checksum mismatch')
    result = analyse(json.loads(raw))
    out = ROOT / 'results'
    out.mkdir(exist_ok=True)
    (out / 'analysis.json').write_text(json.dumps(result, indent=2, ensure_ascii=False) + '\n')
    lines = ['| Selection | Models | Listings | Models above list | Median model premium |', '| --- | ---: | ---: | ---: | ---: |']
    for s in result['scenarios']:
        lines.append(f"| {s['scenario']} | {s['models']} | {s['listings']} | {s['models_above_list']} | {s['median_premium_pct']:+.1f}% |")
    (out / 'table.md').write_text('\n'.join(lines) + '\n')
    print('\n'.join(lines))
    print('Source controls:', len(result['controls']), 'passed; segment controls: 3 passed')


if __name__ == '__main__':
    main()
