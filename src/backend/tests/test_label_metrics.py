import pytest
from app.modules.recommendations.evaluate import label_metrics


def test_multilabel_binary_confusion_and_averages():
    rows=[
        {'expected_types':['CRAS','CREAS'],'predicted':['CRAS']},
        {'expected_types':['CENTRO_POP'],'predicted':['CRAS','CENTRO_POP']},
        {'expected_types':[],'predicted':['CREAS']},
        {'expected_types':['CRAS'],'predicted':[]},
    ]
    result=label_metrics(rows,'predicted')
    assert result['by_type']['CRAS']['confusion']=={'tp':1,'fp':1,'fn':1,'tn':1}
    assert result['by_type']['CREAS']['confusion']=={'tp':0,'fp':1,'fn':1,'tn':2}
    assert result['by_type']['CENTRO_POP']['confusion']=={'tp':1,'fp':0,'fn':0,'tn':3}
    assert result['micro']==result['macro']=={'precision':.5,'recall':.5,'f1':.5}
    assert result['by_type']['CRAS']['support']==2


@pytest.mark.parametrize('rows',[[],[{'expected_types':[],'predicted':[]}]])
def test_zero_denominators_do_not_invent_perfect_scores(rows):
    result=label_metrics(rows,'predicted')
    assert result['zero_division']==0
    assert result['macro']==result['micro']=={'precision':0,'recall':0,'f1':0}
    assert all(group['support']==0 for group in result['by_type'].values())
