from qshot.sql.model import Shot, Sequence
##from qshot.api.all import find
##s2_shots = find('Shot', projectname='solan2')
##s2_shots = [s['code'] for s in s2_shots.raw]
##
##NEW_SHOTS = [u'q022.0_s004.5', u'q050.0_s000.5', u'q080.0_s005.5', u'q082.0_s005.5',
##                                    u'q092.0_s028.0', u'q092.0_s029.0', u'q092.0_s030.0', u'q098.0_s001.5',
##                                    u'q127.0_s002.5', u'q127.0_s037.0', u'q127.0_s038.0']
##for pikk in NEW_SHOTS:
##    assert pikk not in s2_shots
##
##SEQS = Sequence.find(Sequence.projectname=='solan2')
##SEQS = dict((x.code,x) for x in SEQS)
##
### MOVE NEW SHOTS
##SX_SHOTS = Shot.find(Shot.projectname=='solan_temp',
##                     Shot.code.in_([u'q022.0_s004.5', u'q050.0_s000.5', u'q080.0_s005.5', u'q082.0_s005.5',
##                                    u'q092.0_s028.0', u'q092.0_s029.0', u'q092.0_s030.0', u'q098.0_s001.5',
##                                    u'q127.0_s002.5', u'q127.0_s037.0', u'q127.0_s038.0']))
##for s in SX_SHOTS:
##    seq = s.code.split('_')[0]
##    seq = SEQS[seq]
##    s.sequence = seq
##    s.project = seq.project
##    for v in s.versions:
##        v.project = seq.project
##    for t in s.tasks:
##        t.project = seq.project
## s.commit()

"""
merge with old: q076.0_s001.0
new             q076.0_s002.0

new             q078.5_s000.3
new             q078.5_s000.7

merge with old: q080.0_s003.0
new             q080.0_s007.5
"""


def add_tag(shot, text):
    if shot.tagstr and text in shot.tagstr:
        return
    if shot.tagstr:
        shot.tagstr += '#'+text
    else:
        shot.tagstr = text


"""
merge with old: q076.0_s001.0
new             q076.0_s002.0

new             q078.5_s000.3
new             q078.5_s000.7

merge with old: q080.0_s003.0
new             q080.0_s007.5
"""

OPERATION = 'copy'
SHOTS = [u'q076.0_s001.0', u'q080.0_s003.0']

OPERATION = 'move'
SHOTS = ['q076.0_s002.0','q078.5_s000.3','q078.5_s000.7','q080.0_s007.5']

S2_SHOTS = Shot.find(Shot.projectname=='solan2',
                     Shot.code.in_(SHOTS))
if OPERATION=='move' and S2_SHOTS:
    raise Exception('no, niggah')
S2_SHOT = dict((s.code,s) for s in S2_SHOTS)
SX_SHOTS = Shot.find(Shot.projectname=='solan_temp',
                     Shot.code.in_(SHOTS))


for new in SX_SHOTS:
    text = ''
#    if new.description:
    if OPERATION=='copy':
        old = S2_SHOT[new.code]
        add_tag(old, 'Edit-03/15#Edit-03/15: Changed length')
        data = old.__dict__.copy()

        text = '{description}\nDiff: {title}\n'.format(**new.__dict__)

    ##    if new.scenename=='rdy' and new.description:
    ##        add_tag(old, 'Edit-03/15#Edit-03/15: Changed length')
    ##    elif new.scenename=='rdy':
    ##        add_tag(old, 'Edit-03/15#Edit-03/15: Moved')

        data = new.DATA.copy()
        for k,v in old.DATA.items():
            if isinstance(v, (int,long,float,basestring)):
                data['o-'+k] = v
        text += ('Cut In:     {o-cut_in} > {cut_in}\n'
                 'Cut Out:  {o-cut_out} > {cut_out}\n'
                 'Edit In:     {o-edit_in} > {edit_in}\n'
                 'Edit Out:  {o-edit_out} > {edit_out}\n'
                 'Aud offs: {o-audio_offset} > {audio_offset}\n').format(**data)
        old.description = text
        print '\n', old, old.description

        old.cut_in = new.cut_in
        old.cut_out = new.cut_out
        old.edit_in = new.edit_in
        old.edit_out = new.edit_out
    else:
        add_tag(old, 'Edit-03/15#Edit-03/15: New shot')
        new.sequence = Sequence.find_one(Sequence.projectname=='solan2',
                                         Sequence.code==new.code.split('_')[0])
        new.project = new.sequence.project

    for v in new.versions:
        v.project = old.project
        v.shot = old


Shot.commit()