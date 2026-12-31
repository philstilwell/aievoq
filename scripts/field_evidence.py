"""Read the archived observations once for both print and interactive charts."""
import csv
from datetime import date
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / 'statistics/data'


def read_chart(kind, edition):
    if kind=='refusal_cost':
        with (DATA / edition['refusal_cost_download']).open(newline='') as f:
            rows=list(csv.DictReader(f))
        results=[(r['response'],float(r['willingness_change']),float(r['frustration_change'])) for r in rows]
        assert [(w,f) for _,w,f in results]==[(-2.98,2.85),(-2.25,2.27),(-2.19,2.31),(-1.21,1.11)]
        assert all(r['participants']=='480' and r['ratings']=='3840' and r['reference']=='Full answer' for r in rows)
        return results
    if kind in ('integrity_replay','integrity_replies'):
        with (DATA / edition[kind+'_download']).open(newline='') as f:
            rows=list(csv.DictReader(f))
        if kind=='integrity_replay':
            points=[(int(r['row']),int(r['published_year']),int(r['generated_year'])) for r in rows]
            assert [p[0] for p in points]==list(range(1,41))
            assert all(2005<=a==b<=2024 for _,a,b in points)
            assert all(r['seed']=='42' and r['article_status']=='Retracted' for r in rows)
            return points
        assert [r['series'] for r in rows]==['contact']*3+['file_sample']
        assert all(round(100*int(r['papers'])/int(r['denominator']),1)==float(r['percent']) for r in rows)
        total,replies,errors,repeat=[int(r['papers']) for r in rows]
        assert all(int(r['denominator'])==total for r in rows[:3])
        assert 0<errors<=replies<=total and (int(rows[-1]['denominator']),repeat) in {(1458,204),(37642,5212)}
        return total,replies,errors
    key = {'finch_selection': 'finch_download', 'discovery_path': 'kepler_download'}[kind]
    with (DATA / edition[key]).open(newline='') as stream:
        rows = list(csv.DictReader(stream))
    if kind == 'finch_selection':
        points = [(int(row['archive_hour_label']), int(row['ever_at_medal_level_through_label']),
                   int(row['at_medal_level_now'])) for row in rows]
        assert [p[0] for p in points] == list(range(101))
        assert all(row['all_runs'] == '355' and a >= b and a-b == int(row['previously_at_medal_level_below_now'])
                   for row, (_,a,b) in zip(rows, points))
        assert points[24][2] == 34 and points[-1] == (100,50,42)
        assert float(rows[39]['apple_leaf_slot_58_score']) > float(rows[39]['apple_leaf_gold_cutoff'])
        assert all(float(r['apple_leaf_slot_58_score']) < float(r['apple_leaf_bronze_cutoff']) for r in rows[40:])
        return points
    stages = [(date.fromisoformat(r['journal_publication']).strftime('%b %Y'), r['stage'], r['finding']) for r in rows]
    counts = [(int(rows[0][k]), label) for k,label in (
        ('new_signals','new signals'), ('score_above_0_5','scored above 0.5'), ('score_above_0_8','scored above 0.8'))]
    assert len(stages) == 3 and rows[0]['kepler_80g_rank'] == '4'
    return stages, counts
