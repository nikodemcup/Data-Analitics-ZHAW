from src.labeling import label_segment_with_mode


def test_label_modes():
    s = '"Hello," said Alice.'
    l_def, c_def = label_segment_with_mode(s, mode='default')
    l_ag, c_ag = label_segment_with_mode(s, mode='aggressive')
    l_co, c_co = label_segment_with_mode(s, mode='conservative')
    assert l_def in ('character','narrator')
    assert l_ag == 'character'
    assert l_co in ('character','narrator')
