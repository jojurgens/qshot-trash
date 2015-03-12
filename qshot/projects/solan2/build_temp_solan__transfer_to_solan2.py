from qshot.sql.model import Shot

def add_tag(shot, text):
    if shot.tagstr and text in shot.tagstr:
        return
    if shot.tagstr:
        shot.tagstr += '#'+text
    else:
        shot.tagstr = text


S2_SHOTS = Shot.find(Shot.projectname=='solan2',
                     Shot.code.in_([u'q003.0_s002.0', u'q004.0_s009.0', u'q004.0_s019.0', u'q004.0_s024.0', u'q004.0_s031.0', u'q004.0_s033.0', u'q004.0_s035.5', u'q004.0_s037.5', u'q004.0_s040.0', u'q004.0_s052.0', u'q004.0_s055.0',
                                    u'q004.0_s057.0', u'q006.0_s017.5', u'q006.0_s021.0', u'q016.0_s010.0', u'q022.0_s004.5', u'q027.0_s013.0', u'q027.0_s018.0', u'q033.0_s003.5', u'q033.0_s023.5', u'q034.0_s001.0', u'q034.0_s002.0',
                                    u'q034.0_s003.0', u'q034.0_s004.0', u'q034.0_s005.0', u'q036.0_s005.0', u'q036.0_s010.5', u'q036.0_s024.0', u'q036.0_s026.0', u'q036.0_s032.0', u'q037.0_s001.5', u'q038.0_s011.0', u'q041.0_s003.0',
                                    u'q044.0_s003.0', u'q045.0_s017.5', u'q050.0_s000.5', u'q053.0_s001.0', u'q055.0_s001.0', u'q055.0_s003.5', u'q061.0_s001.0', u'q068.0_s008.0', u'q069.0_s003.0', u'q077.0_s003.0', u'q078.0_s001.0',
                                    u'q078.0_s003.0', u'q078.0_s007.0', u'q080.0_s005.5', u'q080.0_s006.0', u'q080.0_s007.0', u'q082.0_s005.5', u'q082.0_s008.0', u'q084.0_s003.0', u'q084.0_s004.0', u'q084.0_s007.0', u'q084.0_s010.0',
                                    u'q084.0_s011.0', u'q092.0_s028.0', u'q092.0_s029.0', u'q092.0_s030.0', u'q098.0_s001.5', u'q098.0_s002.0', u'q098.0_s003.0', u'q098.0_s004.0', u'q098.0_s005.0', u'q098.0_s006.0', u'q098.0_s007.0',
                                    u'q098.0_s008.0', u'q098.0_s009.0', u'q100.0_s007.0', u'q114.0_s001.5', u'q119.0_s003.0', u'q122.0_s010.0', u'q124.0_s003.0', u'q125.0_s014.5', u'q126.0_s016.0', u'q127.0_s002.5', u'q127.0_s011.0',
                                    u'q127.0_s013.0', u'q127.0_s019.0', u'q127.0_s037.0', u'q127.0_s038.0']))
S2_SHOT = dict((s.code,s) for s in S2_SHOTS)
SX_SHOTS = Shot.find(Shot.projectname=='solan_temp',
                     #Shot.code == 'q004.0_s019.0',
                     Shot.scenename=='rdy')

for new in SX_SHOTS:
    old = S2_SHOT[new.code]
    data = old.__dict__.copy()
    text = ''
    if new.description:
        text = '{description}\nDiff: {title}\n'.format(**new.__dict__)

##    if new.scenename=='rdy' and new.description:
##        add_tag(old, 'Edit-03/15#Edit-03/15: Changed length')
##    elif new.scenename=='rdy':
##        add_tag(old, 'Edit-03/15#Edit-03/15: Moved')

##    data = new.DATA.copy()
##    for k,v in old.DATA.items():
##        if isinstance(v, (int,long,float,basestring)):
##            data['o-'+k] = v
##    text += ('Cut In:     {o-cut_in} > {cut_in}\n'
##             'Cut Out:  {o-cut_out} > {cut_out}\n'
##             'Edit In:     {o-edit_in} > {edit_in}\n'
##             'Edit Out:  {o-edit_out} > {edit_out}\n'
##             'Aud offs: {o-audio_offset} > {audio_offset}\n').format(**data)
##    old.description = text
##    print '\n', old, old.description

    old.cut_in = new.cut_in
    old.cut_out = new.cut_out
    old.edit_in = new.edit_in
    old.edit_out = new.edit_out

##    for v in new.versions:
##        v.project = old.project
##        v.shot = old


Shot.commit()