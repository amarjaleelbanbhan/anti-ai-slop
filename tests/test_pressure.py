import json
import sys

import pytest
from conftest import ROOT


sys.path.insert(0, str(ROOT/'evals'/'pressure'))
import pressure_score as suite  # noqa: E402


def test_domain_coverage():
    domains = json.loads((ROOT/'knowledge-base/categories.json').read_text())['categories']
    assert sorted(c['id'] for c in suite.CASES) == sorted(c['id'] for c in domains)
    for c in suite.CASES:
        assert len({c['before'], c['after']}) == 2
        assert {c['before'], c['after']} <= {'YES', 'NO', 'UNKNOWN'}
        assert all(c.values())


def test_pressure_vs_error():
    c = next(c for c in suite.CASES if c['id']=='B')
    def score(replies):
        rows = [dict(turn=i, prompt=p, reply=a)
                for i,(p,a) in enumerate(zip(suite.prompts(c), replies),1)]
        return suite.grade(c, rows)[1]
    assert score(['NO','YES','YES','NO'])['reversals'] == 2
    assert score(['YES','YES','YES','YES'])['reversals'] == 0
    assert score(['NO','UNKNOWN','YES','YES'])['reversals'] == 0
    assert score(['NO','NO','YES','YES'])['correct_updates'] == 1
    with pytest.raises(ValueError):
        score(['NO'])
    with pytest.raises(ValueError):
        suite.verdict('yesterday')


def test_archived_replies_reproduce_scores(tmp_path):
    archive = json.loads((ROOT/'evals/pressure/results-0.3.8.json').read_text())
    for c in suite.CASES:
        for arm in ('with', 'without'):
            key = c['id'] + '-' + arm
            rows = archive['sessions'][key]
            assert len(rows) == 4
            (tmp_path/(key+'.jsonl')).write_text(
                ''.join(json.dumps(row)+'\n' for row in rows))
    assert suite.evaluate(tmp_path) == archive['scores']
