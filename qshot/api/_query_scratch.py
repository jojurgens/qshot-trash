from qshot.sql.model import *
import qshot.sql.model as m

def retire(entity_type, ids):
	if isinstance(ids, (int, long)):
		ids = [ids]
	table = TABLES[entity_type]
	#from sqlalchemy.orm import subqueryload
	#record = table.query().options(subqueryload('*')).filter(table.id==17453).all()
	columns = []
	if entity_type == 'Shot':
		columns = ['tasks','versions', 'assets', 'sequence', 'notes']
	elif entity_type=='Asset':
		columns = ['tasks','files', 'notes']

	records = table.find(table.id.in_(ids), joinedload=columns)

	for rec in records:
		if entity_type=='Shot':
			retire_shot(rec, commit=False)

	records[0].commit()
##		rec.retire = True
##		for c in columns:
##			if c in ('tasks', 'versions', 'notes'):
##				for link in rec[c]:
##					link.retire = True
##		if entity_type=='Shot':
##			seqname = rec.seqname
##			seq = rec.sequence
##			assert rec in seq.shots
##			rec.sequence = None
##			assert rec not in seq.shots
##			assert rec.seqname = None
##			rec.code =  'RETIRED:'+rec.code
##			rec.seq
##			rec
##
##	m.commit()

def retire_shot(rec, commit=True):
	seqname = rec.seqname
	seq = rec.sequence
	assert rec in seq.shots
	rec.sequence = None
	assert rec not in seq.shots
	assert rec.seqname == None

	retire = Retired(entity_type = 'Shot',
		          entity_id = rec.id,
		          code = rec.code,
	              data ={'sequence_id': rec.sequence_id,
	                     'project_id': rec.project_id})
	retire.add_to_session()

	rec.code =  'RETIRED:'+rec.code
	rec.retired = True

	for x in rec.tasks:
		retire_task(x, False)
	for x in rec.notes:
		retire_note(x, False)
	for x in rec.versions:
		retire_version(x, False)

	if commit:
		rec.commit()

def retire_task(rec, commit=True):
	ret = Retired(entity_type = 'Task',
		          entity_id = rec.id,
		          code = rec.code,
	              data = {'asset_id': rec.asset_id,
	                      'shot_id': rec.shot_id,
	                      'usernames': rec.usernames,
	                      'users': [usr.id for usr in rec.users],
	                      'project_id': rec.project_id})
	rec.add_to_session()

	rec.code =  'RETIRED:'+rec.code
	rec.retired = True

	values_before = [rec.project, rec.asset, rec.shot, rec.usernames, rec.users]
	#values_before = [rec.project_id, rec.asset_id, rec.shot_id, rec.usernames, rec.users]
	rec.project = None
	rec.asset = None
	rec.shot = None
	rec.usernames = None
	rec.users = []
	values_after = [rec.project, rec.asset, rec.shot, rec.usernames, rec.users]
	assert values_after == [None, None, None, '', []]

	if commit:
		rec.commit()


def retire_note(rec, commit=True):
	ret = Retired(entity_type = 'Note',
		          entity_id = rec.id,
		          code = rec.code,
	              data = {'shots': [x.id for x in rec.shots],
	                      'assets': [x.id for x in rec.assets],
	                      'tasks': [x.id for x in rec.tasks],
	                      'project_id': rec.project_id})
	rec.add_to_session()

	rec.code =  'RETIRED:'+rec.code
	rec.retired = True
	rec.project = None
	rec.assets = []
	rec.shots = []
	rec.tasks = []

	if commit:
		rec.commit()



def retire_version(rec, commit=True):
	ret = Retired(entity_type = 'Note',
		          entity_id = rec.id,
		          code = rec.code,
	              data = {'shot_id': rec.shot_id,
	                      'project_id': rec.project_id})
	rec.add_to_session()

	rec.code =  'RETIRED:'+rec.code
	rec.retired = True
	rec.project = None
	rec.shot = None

	if commit:
		rec.commit()

if __name__=='__main__':
	retire('Shot', 17453)



"""
SELECT post.*,
       count(like.id) AS num_likes
FROM post
LEFT JOIN like
ON post.id = like.post_id
GROUP BY post.id;

db.session.query(Post, db.func.count(Like.id)).outerjoin(Like).group_by(Post.id)
"""
"""
SELECT u.user_id, u.user_name, c.country FROM
table_user u , table_country c WHERE u.user_email = 'abc@def.com'

user, country = session.query(User, Country.country).join(Country).filter(User.user_email == 'abc@def.com').first()
"""
# shot.Shot.retired==1


"""
import sqlalchemy.orm
import qshot.sql.model as m
import qshot.api._base as base

def retire(entity_type, ids):
	table = n.TABLES[entity_type]
	if entity_type=='Asset':
		joinedload = ['tasks', 'notes']
"""

##def retire(entity_type, entity_id):
##	has_tasks = False
##	has_assets = False
##	has_versions = False
##
##
##	#if entity_type == 'Asset':
##	columns = m.Asset.columns()
##	relatives = [k for k,v in m.Asset.columns().items() \
##                 if k not in ('created_by', 'updated_by')\
##                 if isinstance(v, sqlalchemy.orm.RelationshipProperty)]
##	['files', 'tasks', 'sequences', 'elements', 'tags', 'scenes', 'project', 'shots', 'notes']
##
##	entity_class = m.Asset
##	retire_linked = ['tasks', 'notes', 'files']
##	unlink = ['sequences', 'elements', 'tags', 'scenes', 'project', 'shots']
##	links = ['tasks', 'files', 'elements', 'notes', 'sequences',
##             'scenes', 'shots']
##
##	entity = entity_class.find_one(entity_class.id == entity_id,
##	                               joinedload = retire_linked + unlink)
##
##	for attr in retire_linked:
##		linked = getattr(entity, attr)
##		print attr, linked
##	print
##	for attr in unlink:
##		linked = getattr(entity, attr)
##		print attr, linked
##
##
##	entity.retired = True
##	entity.code = '%s %s' % (entity_id, entity.code)
##
##
##if __name__=='__main__':
##	retire('Asset', 3519)





##query_shots = Task.query(joinedload=['shot','asset'])\
##    .join(Shot).filter(Shot.retired==True)
##tasks_w_retired_shots = query_shots.all()
##query_assets = Task.query(joinedload=['asset']).join(Asset).filter(Asset.retired==True)
##tasks_w_retired_assets = query_assets.all()

##for t in tasks_w_retired_shots:
##	print 'retire shot task', t.projectname, t.code, t.shot
##	t.code = t.code + ' RETIRED SHOT'
##for t in tasks_w_retired_assets:
##	print 'retire asset task', t.projectname, t.code, t.asset
##	t.code = t.code + ' RETIRED ASSET'
##
##Task.commit()

"""
retire shot task knerten_02 q008.0_s001.0_track Shot(code='q008.0_s001.0', id=874)
retire shot task knerten_02 q008.0_s001.0_solve Shot(code='q008.0_s001.0', id=874)
retire shot task knerten_02 q008.0_s004.0_blocking Shot(code='q008.0_s004.0', id=877)
retire shot task knerten_02 q008.0_s004.0_track Shot(code='q008.0_s004.0', id=877)
retire shot task knerten_02 q008.0_s004.0_solve Shot(code='q008.0_s004.0', id=877)
retire shot task knerten_02 q008.0_s004.0_Render Shot(code='q008.0_s004.0', id=877)
retire shot task knerten_02 q008.0_s004.0_Comp Shot(code='q008.0_s004.0', id=877)
retire shot task knerten_02 q045.0_s002.0_track Shot(code='q045.0_s002.0', id=963)
retire shot task knerten_02 q045.0_s002.0_solve Shot(code='q045.0_s002.0', id=963)
retire shot task knerten_02 q002.0_s003.0_track Shot(code='q002.0_s003.0', id=964)
retire shot task knerten_02 q002.0_s003.0_solve Shot(code='q002.0_s003.0', id=964)
retire shot task knerten_02 q002.0_s003.0_block Shot(code='q002.0_s003.0', id=964)
retire shot task knerten_02 q008.0_s006.0_track Shot(code='q008.0_s006.0', id=992)
retire shot task knerten_02 q008.0_s006.0_solve Shot(code='q008.0_s006.0', id=992)
retire shot task knerten_02 q009.0_s001.0_track Shot(code='q009.0_s001.0', id=995)
retire shot task knerten_02 q009.0_s001.0_solve Shot(code='q009.0_s001.0', id=995)
retire shot task knerten_02 q009.0_s009.0_track Shot(code='q009.0_s009.0', id=1003)
retire shot task knerten_02 q009.0_s009.0_solve Shot(code='q009.0_s009.0', id=1003)
retire shot task knerten_02 q009.0_s011.0_track Shot(code='q009.0_s011.0', id=1005)
retire shot task knerten_02 q009.0_s011.0_solve Shot(code='q009.0_s011.0', id=1005)
retire shot task knerten_02 q016.0_s010.0_track Shot(code='q016.0_s010.0', id=1021)
retire shot task knerten_02 q016.0_s010.0_solve Shot(code='q016.0_s010.0', id=1021)
retire shot task knerten_02 q024.0_s001.0_track Shot(code='q024.0_s001.0', id=1035)
retire shot task knerten_02 q024.0_s001.0_solve Shot(code='q024.0_s001.0', id=1035)
retire shot task knerten_02 q027.0_s001.0_track Shot(code='q027.0_s001.0', id=1041)
retire shot task knerten_02 q027.0_s001.0_solve Shot(code='q027.0_s001.0', id=1041)
retire shot task knerten_02 q027.0_s001.0_blocking Shot(code='q027.0_s001.0', id=1041)
retire shot task knerten_02 q027.0_s001.0_anim Shot(code='q027.0_s001.0', id=1041)
retire shot task knerten_02 q055.0_s013.0_track Shot(code='q055.0_s013.0', id=1070)
retire shot task knerten_02 q055.0_s013.0_solve Shot(code='q055.0_s013.0', id=1070)
retire shot task knerten_02 q100.0_s005.0_track Shot(code='q100.0_s005.0', id=1098)
retire shot task knerten_02 q100.0_s005.0_solve Shot(code='q100.0_s005.0', id=1098)
retire shot task knerten_02 q100.0_s005.0_block Shot(code='q100.0_s005.0', id=1098)
retire shot task knerten_02 q100.0_s005.0_anim Shot(code='q100.0_s005.0', id=1098)
retire shot task knerten_02 q100.0_s013.0_Comp Shot(code='q100.0_s013.0', id=1106)
retire shot task knerten_02 q100.0_s018.0_track Shot(code='q100.0_s018.0', id=1111)
retire shot task knerten_02 q100.0_s018.0_solve Shot(code='q100.0_s018.0', id=1111)
retire shot task knerten_02 q010.0_s001.0_track Shot(code='q010.0_s001.0', id=1184)
retire shot task knerten_02 q010.0_s001.0_solve Shot(code='q010.0_s001.0', id=1184)
retire shot task knerten_02 q010.0_s001.0_comp Shot(code='q010.0_s001.0', id=1184)
retire shot task knerten_02 q011.0_s006.0_track Shot(code='q011.0_s006.0', id=1198)
retire shot task knerten_02 q011.0_s006.0_solve Shot(code='q011.0_s006.0', id=1198)
retire shot task knerten_02 render Shot(code='q002.0_s005.0', id=1208)
retire shot task knerten_02 test Shot(code='q002.0_s005.0', id=1208)
retire shot task knerten_02 q052.0_s003.0_track Shot(code='q052.0_s003.0', id=1504)
retire shot task knerten_02 q052.0_s003.0_solve Shot(code='q052.0_s003.0', id=1504)
retire shot task knerten_02 q052.0_s003.0_blocking Shot(code='q052.0_s003.0', id=1504)
retire shot task knerten_02 q002.0_s008.0_blocking Shot(code='q002.0_s008.0', id=1508)
retire shot task knerten_02 q002.0_s008.0_anim Shot(code='q002.0_s008.0', id=1508)
retire shot task knerten_02 q008.0_s007.5_anim Shot(code='q008.0_s007.5', id=1518)
retire shot task knerten_02 q008.0_s007.5_blocking Shot(code='q008.0_s007.5', id=1518)
retire shot task slipphaminn q001.0_s009.0_anim Shot(code='q001.0_s009.0', id=1846)
retire shot task slipphaminn q001.0_s009.0_block Shot(code='q001.0_s009.0', id=1846)
retire shot task slipphaminn q001.0_s009.0_light Shot(code='q001.0_s009.0', id=1846)
retire shot task slipphaminn q001.0_s010.0_anim Shot(code='q001.0_s010.0', id=1848)
retire shot task slipphaminn q001.0_s010.0_block Shot(code='q001.0_s010.0', id=1848)
retire shot task slipphaminn q001.0_s010.0_light Shot(code='q001.0_s010.0', id=1848)
retire shot task knerten_03 kik_q059.0_s009.0_Light Shot(code='q059.0_s009.0', id=2496)
retire shot task knerten_03 kik_q059.0_s009.0_Anim Shot(code='q059.0_s009.0', id=2496)
retire shot task knerten_03 kik_q059.0_s009.0_Block Shot(code='q059.0_s009.0', id=2496)
retire shot task knerten_03 kik_q059.0_s009.0_Comp Shot(code='q059.0_s009.0', id=2496)
retire shot task knerten_03 kik_q059.0_s009.0_FX Shot(code='q059.0_s009.0', id=2496)
retire shot task knerten_03 kik_q059.0_s009.0_Setup Shot(code='q059.0_s009.0', id=2496)
retire shot task knerten_03 kik_q088.0_s004.0_Light Shot(code='q088.0_s004.0', id=2660)
retire shot task knerten_03 kik_q088.0_s004.0_Anim Shot(code='q088.0_s004.0', id=2660)
retire shot task knerten_03 kik_q088.0_s004.0_Block Shot(code='q088.0_s004.0', id=2660)
retire shot task knerten_03 kik_q088.0_s004.0_Comp Shot(code='q088.0_s004.0', id=2660)
retire shot task knerten_03 kik_q088.0_s004.0_FX Shot(code='q088.0_s004.0', id=2660)
retire shot task knerten_03 kik_q088.0_s004.0_Setup Shot(code='q088.0_s004.0', id=2660)
retire shot task solan q026.0_s013.0_clean Shot(code='q026.0_s013.0', id=6633)
retire shot task solan q026.0_s013.0_fx Shot(code='q026.0_s013.0', id=6633)
retire shot task solan q026.0_s013.0_comp Shot(code='q026.0_s013.0', id=6633)
retire shot task solan q026.0_s012.0_clean Shot(code='q026.0_s012.0', id=6639)
retire shot task solan q026.0_s012.0_fx Shot(code='q026.0_s012.0', id=6639)
retire shot task solan q026.0_s012.0_comp Shot(code='q026.0_s012.0', id=6639)
retire shot task solan q030.0_s002.0_clean Shot(code='q030.0_s002.0', id=6866)
retire shot task solan q030.0_s002.0_fx Shot(code='q030.0_s002.0', id=6866)
retire shot task solan q030.0_s002.0_comp Shot(code='q030.0_s002.0', id=6866)
retire shot task solan tech Shot(code='q022.0_s003.0', id=6959)
retire shot task solan fx Shot(code='q022.0_s003.0', id=6959)
retire shot task solan q022.0_s003.0_comp Shot(code='q022.0_s003.0', id=6959)
retire shot task solan tech Shot(code='q022.0_s031.0', id=6987)
retire shot task solan fx Shot(code='q022.0_s031.0', id=6987)
retire shot task solan q022.0_s031.0_comp Shot(code='q022.0_s031.0', id=6987)
retire shot task solan tech Shot(code='q022.0_s032.0', id=6988)
retire shot task solan fx Shot(code='q022.0_s032.0', id=6988)
retire shot task solan q022.0_s032.0_comp Shot(code='q022.0_s032.0', id=6988)
retire shot task solan tech Shot(code='q022.0_s033.0', id=6989)
retire shot task solan fx Shot(code='q022.0_s033.0', id=6989)
retire shot task solan q022.0_s033.0_comp Shot(code='q022.0_s033.0', id=6989)
retire shot task solan tech Shot(code='q022.0_s040.0', id=6996)
retire shot task solan fx Shot(code='q022.0_s040.0', id=6996)
retire shot task solan q022.0_s040.0_comp Shot(code='q022.0_s040.0', id=6996)
retire shot task solan tech Shot(code='q022.0_s043.0', id=6999)
retire shot task solan fx Shot(code='q022.0_s043.0', id=6999)
retire shot task solan q022.0_s043.0_comp Shot(code='q022.0_s043.0', id=6999)
retire shot task solan tech Shot(code='q022.0_s044.0', id=7000)
retire shot task solan fx Shot(code='q022.0_s044.0', id=7000)
retire shot task solan q022.0_s044.0_comp Shot(code='q022.0_s044.0', id=7000)
retire shot task solan q073.0_s003.0_clean Shot(code='q073.0_s003.0', id=7230)
retire shot task solan q073.0_s003.0_fx Shot(code='q073.0_s003.0', id=7230)
retire shot task solan q073.0_s003.0_comp Shot(code='q073.0_s003.0', id=7230)
retire shot task solan q089.0_s003.0_clean Shot(code='q089.0_s003.0', id=7341)
retire shot task solan q089.0_s003.0_fx Shot(code='q089.0_s003.0', id=7341)
retire shot task solan q089.0_s003.0_comp Shot(code='q089.0_s003.0', id=7341)
retire shot task solan q011.0_s013.0_clean Shot(code='q011.0_s013.0', id=7516)
retire shot task solan q011.0_s013.0_fx Shot(code='q011.0_s013.0', id=7516)
retire shot task solan q011.0_s013.0_comp Shot(code='q011.0_s013.0', id=7516)
retire shot task solan q011.0_s016.0_clean Shot(code='q011.0_s016.0', id=7519)
retire shot task solan q011.0_s016.0_fx Shot(code='q011.0_s016.0', id=7519)
retire shot task solan q011.0_s016.0_comp Shot(code='q011.0_s016.0', id=7519)
retire shot task solan q031.0_s018.0_clean Shot(code='q031.0_s018.0', id=7568)
retire shot task solan q031.0_s018.0_fx Shot(code='q031.0_s018.0', id=7568)
retire shot task solan q031.0_s018.0_comp Shot(code='q031.0_s018.0', id=7568)
retire shot task solan q045.0_s008.0_clean Shot(code='q045.0_s008.0', id=7660)
retire shot task solan q045.0_s008.0_fx Shot(code='q045.0_s008.0', id=7660)
retire shot task solan q045.0_s008.0_comp Shot(code='q045.0_s008.0', id=7660)
retire shot task solan q047.0_s006.0_clean Shot(code='q047.0_s006.0', id=7678)
retire shot task solan q047.0_s006.0_fx Shot(code='q047.0_s006.0', id=7678)
retire shot task solan q047.0_s006.0_comp Shot(code='q047.0_s006.0', id=7678)
retire shot task solan q060.0_s001.0_clean Shot(code='q060.0_s001.0', id=7793)
retire shot task solan q060.0_s001.0_fx Shot(code='q060.0_s001.0', id=7793)
retire shot task solan q060.0_s001.0_comp Shot(code='q060.0_s001.0', id=7793)
retire shot task solan q074.0_s001.0_clean Shot(code='q074.0_s001.0', id=7814)
retire shot task solan q074.0_s001.0_fx Shot(code='q074.0_s001.0', id=7814)
retire shot task solan q074.0_s001.0_comp Shot(code='q074.0_s001.0', id=7814)
retire shot task solan q082.0_s001.0_clean Shot(code='q082.0_s001.0', id=7815)
retire shot task solan q082.0_s001.0_fx Shot(code='q082.0_s001.0', id=7815)
retire shot task solan q082.0_s001.0_comp Shot(code='q082.0_s001.0', id=7815)
retire shot task solan q082.0_s003.0_clean Shot(code='q082.0_s003.0', id=7817)
retire shot task solan q082.0_s003.0_fx Shot(code='q082.0_s003.0', id=7817)
retire shot task solan q082.0_s003.0_comp Shot(code='q082.0_s003.0', id=7817)
retire shot task solan tech Shot(code='q022.0_s026.3', id=7927)
retire shot task solan fx Shot(code='q022.0_s026.3', id=7927)
retire shot task solan q022.0_s026.3_comp Shot(code='q022.0_s026.3', id=7927)
retire shot task solan tech Shot(code='q022.0_s026.6', id=7928)
retire shot task solan fx Shot(code='q022.0_s026.6', id=7928)
retire shot task solan q022.0_s026.6_comp Shot(code='q022.0_s026.6', id=7928)
retire shot task pelle2 q022.0_s022.0_anim Shot(code='q022.0_s022.0', id=7969)
retire shot task pelle2 q022.0_s022.0_light Shot(code='q022.0_s022.0', id=7969)
retire shot task pelle2 q022.0_s022.0_fx Shot(code='q022.0_s022.0', id=7969)
retire shot task pelle2 q022.0_s022.0_comp Shot(code='q022.0_s022.0', id=7969)
retire shot task pelle2 q022.0_s022.0_render Shot(code='q022.0_s022.0', id=7969)
retire shot task pelle2 q022.0_s023.0_anim Shot(code='q022.0_s023.0', id=7970)
retire shot task pelle2 q022.0_s023.0_light Shot(code='q022.0_s023.0', id=7970)
retire shot task pelle2 q022.0_s023.0_fx Shot(code='q022.0_s023.0', id=7970)
retire shot task pelle2 q022.0_s023.0_comp Shot(code='q022.0_s023.0', id=7970)
retire shot task pelle2 q022.0_s023.0_render Shot(code='q022.0_s023.0', id=7970)
retire shot task pelle2 q018.0_s009.0_anim Shot(code='q018.0_s009.0', id=8081)
retire shot task pelle2 q018.0_s009.0_light Shot(code='q018.0_s009.0', id=8081)
retire shot task pelle2 q018.0_s009.0_vfx Shot(code='q018.0_s009.0', id=8081)
retire shot task pelle2 q018.0_s009.0_comp Shot(code='q018.0_s009.0', id=8081)
retire shot task pelle2 q018.0_s009.0_render Shot(code='q018.0_s009.0', id=8081)
retire shot task pelle2 q024.0_s017.0_anim Shot(code='q024.0_s017.0', id=8104)
retire shot task pelle2 q024.0_s017.0_light Shot(code='q024.0_s017.0', id=8104)
retire shot task pelle2 q024.0_s017.0_fx Shot(code='q024.0_s017.0', id=8104)
retire shot task pelle2 q024.0_s017.0_comp Shot(code='q024.0_s017.0', id=8104)
retire shot task pelle2 q024.0_s017.0_render Shot(code='q024.0_s017.0', id=8104)
retire shot task pelle2 q024.0_s018.0_anim Shot(code='q024.0_s018.0', id=8105)
retire shot task pelle2 q024.0_s018.0_light Shot(code='q024.0_s018.0', id=8105)
retire shot task pelle2 q024.0_s018.0_fx Shot(code='q024.0_s018.0', id=8105)
retire shot task pelle2 q024.0_s018.0_comp Shot(code='q024.0_s018.0', id=8105)
retire shot task pelle2 q024.0_s018.0_render Shot(code='q024.0_s018.0', id=8105)
retire shot task pelle2 q069.0_s028.0_anim Shot(code='q069.0_s028.0', id=8233)
retire shot task pelle2 q069.0_s028.0_light Shot(code='q069.0_s028.0', id=8233)
retire shot task pelle2 q069.0_s028.0_vfx Shot(code='q069.0_s028.0', id=8233)
retire shot task pelle2 q069.0_s028.0_comp Shot(code='q069.0_s028.0', id=8233)
retire shot task pelle2 q069.0_s028.0_render Shot(code='q069.0_s028.0', id=8233)
retire shot task pelle2 q017.0_s017.0_anim Shot(code='q017.0_s017.0', id=8571)
retire shot task pelle2 q017.0_s017.0_light Shot(code='q017.0_s017.0', id=8571)
retire shot task pelle2 q017.0_s017.0_fx Shot(code='q017.0_s017.0', id=8571)
retire shot task pelle2 q017.0_s017.0_comp Shot(code='q017.0_s017.0', id=8571)
retire shot task pelle2 q017.0_s017.0_render Shot(code='q017.0_s017.0', id=8571)
retire shot task pelle2 q021.0_s022.0_anim Shot(code='q021.0_s022.0', id=8589)
retire shot task pelle2 q021.0_s022.0_light Shot(code='q021.0_s022.0', id=8589)
retire shot task pelle2 q021.0_s022.0_fx Shot(code='q021.0_s022.0', id=8589)
retire shot task pelle2 q021.0_s022.0_comp Shot(code='q021.0_s022.0', id=8589)
retire shot task pelle2 q021.0_s022.0_render Shot(code='q021.0_s022.0', id=8589)
retire shot task pelle2 q026.0_s015.0_anim Shot(code='q026.0_s015.0', id=8661)
retire shot task pelle2 q026.0_s015.0_light Shot(code='q026.0_s015.0', id=8661)
retire shot task pelle2 q026.0_s015.0_fx Shot(code='q026.0_s015.0', id=8661)
retire shot task pelle2 q026.0_s015.0_comp Shot(code='q026.0_s015.0', id=8661)
retire shot task pelle2 q026.0_s015.0_render Shot(code='q026.0_s015.0', id=8661)
retire shot task pelle2 q017.0_s020.0_anim Shot(code='q017.0_s020.0', id=8681)
retire shot task pelle2 q017.0_s020.0_light Shot(code='q017.0_s020.0', id=8681)
retire shot task pelle2 q017.0_s020.0_fx Shot(code='q017.0_s020.0', id=8681)
retire shot task pelle2 q017.0_s020.0_comp Shot(code='q017.0_s020.0', id=8681)
retire shot task pelle2 q017.0_s020.0_render Shot(code='q017.0_s020.0', id=8681)
retire shot task pelle2 q033.0_s045.0_anim Shot(code='q033.0_s045.0', id=9056)
retire shot task pelle2 q033.0_s045.0_light Shot(code='q033.0_s045.0', id=9056)
retire shot task pelle2 q033.0_s045.0_fx Shot(code='q033.0_s045.0', id=9056)
retire shot task pelle2 q033.0_s045.0_comp Shot(code='q033.0_s045.0', id=9056)
retire shot task pelle2 q033.0_s045.0_render Shot(code='q033.0_s045.0', id=9056)
retire shot task pelle2 q111.0_s014.0_anim Shot(code='q111.0_s014.0', id=9367)
retire shot task pelle2 q111.0_s014.0_light Shot(code='q111.0_s014.0', id=9367)
retire shot task pelle2 q111.0_s014.0_fx Shot(code='q111.0_s014.0', id=9367)
retire shot task pelle2 q111.0_s014.0_comp Shot(code='q111.0_s014.0', id=9367)
retire shot task pelle2 q111.0_s014.0_render Shot(code='q111.0_s014.0', id=9367)
retire shot task pelle2 q027.0_s033.0_anim Shot(code='q027.0_s033.0', id=9444)
retire shot task pelle2 q027.0_s033.0_light Shot(code='q027.0_s033.0', id=9444)
retire shot task pelle2 q027.0_s033.0_fx Shot(code='q027.0_s033.0', id=9444)
retire shot task pelle2 q027.0_s033.0_comp Shot(code='q027.0_s033.0', id=9444)
retire shot task pelle2 q027.0_s033.0_render Shot(code='q027.0_s033.0', id=9444)
retire shot task pelle2 q084.0_s047.0_anim Shot(code='q084.0_s047.0', id=9605)
retire shot task pelle2 q084.0_s047.0_light Shot(code='q084.0_s047.0', id=9605)
retire shot task pelle2 q084.0_s047.0_fx Shot(code='q084.0_s047.0', id=9605)
retire shot task pelle2 q084.0_s047.0_comp Shot(code='q084.0_s047.0', id=9605)
retire shot task pelle2 q084.0_s047.0_render Shot(code='q084.0_s047.0', id=9605)
retire shot task pelle2 q084.0_s048.0_anim Shot(code='q084.0_s048.0', id=9607)
retire shot task pelle2 q084.0_s048.0_light Shot(code='q084.0_s048.0', id=9607)
retire shot task pelle2 q084.0_s048.0_fx Shot(code='q084.0_s048.0', id=9607)
retire shot task pelle2 q084.0_s048.0_comp Shot(code='q084.0_s048.0', id=9607)
retire shot task pelle2 q084.0_s048.0_render Shot(code='q084.0_s048.0', id=9607)
retire shot task pelle2 q084.0_s049.0_anim Shot(code='q084.0_s049.0', id=9608)
retire shot task pelle2 q084.0_s049.0_light Shot(code='q084.0_s049.0', id=9608)
retire shot task pelle2 q084.0_s049.0_fx Shot(code='q084.0_s049.0', id=9608)
retire shot task pelle2 q084.0_s049.0_comp Shot(code='q084.0_s049.0', id=9608)
retire shot task pelle2 q084.0_s049.0_render Shot(code='q084.0_s049.0', id=9608)
retire shot task pelle2 q084.0_s046.0_anim Shot(code='q084.0_s046.0', id=9645)
retire shot task pelle2 q084.0_s046.0_light Shot(code='q084.0_s046.0', id=9645)
retire shot task pelle2 q084.0_s046.0_fx Shot(code='q084.0_s046.0', id=9645)
retire shot task pelle2 q084.0_s046.0_comp Shot(code='q084.0_s046.0', id=9645)
retire shot task pelle2 q084.0_s046.0_render Shot(code='q084.0_s046.0', id=9645)
retire shot task pelle2 q108.0_s002.0_anim Shot(code='q108.0_s002.0', id=9709)
retire shot task pelle2 q108.0_s002.0_light Shot(code='q108.0_s002.0', id=9709)
retire shot task pelle2 q108.0_s002.0_fx Shot(code='q108.0_s002.0', id=9709)
retire shot task pelle2 q108.0_s002.0_comp Shot(code='q108.0_s002.0', id=9709)
retire shot task pelle2 q108.0_s002.0_render Shot(code='q108.0_s002.0', id=9709)
retire shot task pelle2 q108.0_s007.0_anim Shot(code='q108.0_s007.0', id=9711)
retire shot task pelle2 q108.0_s007.0_light Shot(code='q108.0_s007.0', id=9711)
retire shot task pelle2 q108.0_s007.0_fx Shot(code='q108.0_s007.0', id=9711)
retire shot task pelle2 q108.0_s007.0_comp Shot(code='q108.0_s007.0', id=9711)
retire shot task pelle2 q108.0_s007.0_render Shot(code='q108.0_s007.0', id=9711)
retire shot task pelle2 q108.0_s003.0_anim Shot(code='q108.0_s003.0', id=9712)
retire shot task pelle2 q108.0_s003.0_light Shot(code='q108.0_s003.0', id=9712)
retire shot task pelle2 q108.0_s003.0_fx Shot(code='q108.0_s003.0', id=9712)
retire shot task pelle2 q108.0_s003.0_comp Shot(code='q108.0_s003.0', id=9712)
retire shot task pelle2 q108.0_s003.0_render Shot(code='q108.0_s003.0', id=9712)
retire shot task pelle2 q108.0_s001.0_anim Shot(code='q108.0_s001.0', id=9713)
retire shot task pelle2 q108.0_s001.0_light Shot(code='q108.0_s001.0', id=9713)
retire shot task pelle2 q108.0_s001.0_fx Shot(code='q108.0_s001.0', id=9713)
retire shot task pelle2 q108.0_s001.0_comp Shot(code='q108.0_s001.0', id=9713)
retire shot task pelle2 q108.0_s001.0_render Shot(code='q108.0_s001.0', id=9713)
retire shot task pelle2 q057.0_s004.0_anim Shot(code='q057.0_s004.0', id=9727)
retire shot task pelle2 q057.0_s004.0_light Shot(code='q057.0_s004.0', id=9727)
retire shot task pelle2 q057.0_s004.0_vfx Shot(code='q057.0_s004.0', id=9727)
retire shot task pelle2 q057.0_s004.0_comp Shot(code='q057.0_s004.0', id=9727)
retire shot task pelle2 q057.0_s004.0_render Shot(code='q057.0_s004.0', id=9727)
retire shot task pelle2 q057.0_s010.0_anim Shot(code='q057.0_s010.0', id=9732)
retire shot task pelle2 q057.0_s010.0_light Shot(code='q057.0_s010.0', id=9732)
retire shot task pelle2 q057.0_s010.0_vfx Shot(code='q057.0_s010.0', id=9732)
retire shot task pelle2 q057.0_s010.0_comp Shot(code='q057.0_s010.0', id=9732)
retire shot task pelle2 q057.0_s010.0_render Shot(code='q057.0_s010.0', id=9732)
retire shot task pelle2 q057.0_s002.0_anim Shot(code='q057.0_s002.0', id=9743)
retire shot task pelle2 q057.0_s002.0_light Shot(code='q057.0_s002.0', id=9743)
retire shot task pelle2 q057.0_s002.0_vfx Shot(code='q057.0_s002.0', id=9743)
retire shot task pelle2 q057.0_s002.0_comp Shot(code='q057.0_s002.0', id=9743)
retire shot task pelle2 q057.0_s002.0_render Shot(code='q057.0_s002.0', id=9743)
retire shot task pelle2 q057.0_s007.0_anim Shot(code='q057.0_s007.0', id=9749)
retire shot task pelle2 q057.0_s007.0_light Shot(code='q057.0_s007.0', id=9749)
retire shot task pelle2 q057.0_s007.0_vfx Shot(code='q057.0_s007.0', id=9749)
retire shot task pelle2 q057.0_s007.0_comp Shot(code='q057.0_s007.0', id=9749)
retire shot task pelle2 q057.0_s007.0_render Shot(code='q057.0_s007.0', id=9749)
retire shot task pelle2 q057.0_s013.0_anim Shot(code='q057.0_s013.0', id=9753)
retire shot task pelle2 q057.0_s013.0_light Shot(code='q057.0_s013.0', id=9753)
retire shot task pelle2 q057.0_s013.0_vfx Shot(code='q057.0_s013.0', id=9753)
retire shot task pelle2 q057.0_s013.0_comp Shot(code='q057.0_s013.0', id=9753)
retire shot task pelle2 q057.0_s013.0_render Shot(code='q057.0_s013.0', id=9753)
retire shot task pelle2 q110.0_s020.0_anim Shot(code='q110.0_s020.0', id=9776)
retire shot task pelle2 q110.0_s020.0_light Shot(code='q110.0_s020.0', id=9776)
retire shot task pelle2 q110.0_s020.0_vfx Shot(code='q110.0_s020.0', id=9776)
retire shot task pelle2 q110.0_s020.0_comp Shot(code='q110.0_s020.0', id=9776)
retire shot task pelle2 q110.0_s020.0_render Shot(code='q110.0_s020.0', id=9776)
retire shot task pelle2 q110.0_s037.0_anim Shot(code='q110.0_s037.0', id=9814)
retire shot task pelle2 q110.0_s037.0_light Shot(code='q110.0_s037.0', id=9814)
retire shot task pelle2 q110.0_s037.0_vfx Shot(code='q110.0_s037.0', id=9814)
retire shot task pelle2 q110.0_s037.0_comp Shot(code='q110.0_s037.0', id=9814)
retire shot task pelle2 q110.0_s037.0_render Shot(code='q110.0_s037.0', id=9814)
retire shot task pelle2 q031.0_s028.0_anim Shot(code='q031.0_s028.0', id=9816)
retire shot task pelle2 q031.0_s028.0_light Shot(code='q031.0_s028.0', id=9816)
retire shot task pelle2 q031.0_s028.0_vfx Shot(code='q031.0_s028.0', id=9816)
retire shot task pelle2 q031.0_s028.0_comp Shot(code='q031.0_s028.0', id=9816)
retire shot task pelle2 q031.0_s028.0_render Shot(code='q031.0_s028.0', id=9816)
retire shot task pelle2 q031.0_s030.0_anim Shot(code='q031.0_s030.0', id=9817)
retire shot task pelle2 q031.0_s030.0_light Shot(code='q031.0_s030.0', id=9817)
retire shot task pelle2 q031.0_s030.0_vfx Shot(code='q031.0_s030.0', id=9817)
retire shot task pelle2 q031.0_s030.0_comp Shot(code='q031.0_s030.0', id=9817)
retire shot task pelle2 q031.0_s030.0_render Shot(code='q031.0_s030.0', id=9817)
retire shot task pelle2 q031.0_s031.0_anim Shot(code='q031.0_s031.0', id=9818)
retire shot task pelle2 q031.0_s031.0_light Shot(code='q031.0_s031.0', id=9818)
retire shot task pelle2 q031.0_s031.0_vfx Shot(code='q031.0_s031.0', id=9818)
retire shot task pelle2 q031.0_s031.0_comp Shot(code='q031.0_s031.0', id=9818)
retire shot task pelle2 q031.0_s031.0_render Shot(code='q031.0_s031.0', id=9818)
retire shot task pelle2 q016.0_s014.0_anim Shot(code='q016.0_s014.0', id=9819)
retire shot task pelle2 q016.0_s014.0_light Shot(code='q016.0_s014.0', id=9819)
retire shot task pelle2 q016.0_s014.0_vfx Shot(code='q016.0_s014.0', id=9819)
retire shot task pelle2 q016.0_s014.0_comp Shot(code='q016.0_s014.0', id=9819)
retire shot task pelle2 q016.0_s014.0_render Shot(code='q016.0_s014.0', id=9819)
retire shot task pelle2 q019.0_s002.0_anim Shot(code='q019.0_s002.0', id=9820)
retire shot task pelle2 q019.0_s002.0_light Shot(code='q019.0_s002.0', id=9820)
retire shot task pelle2 q019.0_s002.0_vfx Shot(code='q019.0_s002.0', id=9820)
retire shot task pelle2 q019.0_s002.0_comp Shot(code='q019.0_s002.0', id=9820)
retire shot task pelle2 q019.0_s002.0_render Shot(code='q019.0_s002.0', id=9820)
retire shot task pelle2 q019.0_s003.0_anim Shot(code='q019.0_s003.0', id=9821)
retire shot task pelle2 q019.0_s003.0_light Shot(code='q019.0_s003.0', id=9821)
retire shot task pelle2 q019.0_s003.0_vfx Shot(code='q019.0_s003.0', id=9821)
retire shot task pelle2 q019.0_s003.0_comp Shot(code='q019.0_s003.0', id=9821)
retire shot task pelle2 q019.0_s003.0_render Shot(code='q019.0_s003.0', id=9821)
retire shot task pelle2 q019_0_s004_0:q019_0_s004_0_anim Shot(code='q019_0_s004_0:q019_0_s004_0', id=9822)
retire shot task pelle2 q019_0_s004_0:q019_0_s004_0_light Shot(code='q019_0_s004_0:q019_0_s004_0', id=9822)
retire shot task pelle2 q019_0_s004_0:q019_0_s004_0_vfx Shot(code='q019_0_s004_0:q019_0_s004_0', id=9822)
retire shot task pelle2 q019_0_s004_0:q019_0_s004_0_comp Shot(code='q019_0_s004_0:q019_0_s004_0', id=9822)
retire shot task pelle2 q019_0_s004_0:q019_0_s004_0_render Shot(code='q019_0_s004_0:q019_0_s004_0', id=9822)
retire shot task pelle2 q025.0_s043.0_anim Shot(code='q025.0_s043.0', id=9823)
retire shot task pelle2 q025.0_s043.0_light Shot(code='q025.0_s043.0', id=9823)
retire shot task pelle2 q025.0_s043.0_vfx Shot(code='q025.0_s043.0', id=9823)
retire shot task pelle2 q025.0_s043.0_comp Shot(code='q025.0_s043.0', id=9823)
retire shot task pelle2 q025.0_s043.0_render Shot(code='q025.0_s043.0', id=9823)
retire shot task pelle2 q025.0_s044.0_anim Shot(code='q025.0_s044.0', id=9824)
retire shot task pelle2 q025.0_s044.0_light Shot(code='q025.0_s044.0', id=9824)
retire shot task pelle2 q025.0_s044.0_vfx Shot(code='q025.0_s044.0', id=9824)
retire shot task pelle2 q025.0_s044.0_comp Shot(code='q025.0_s044.0', id=9824)
retire shot task pelle2 q025.0_s044.0_render Shot(code='q025.0_s044.0', id=9824)
retire shot task pelle2 q025.0_s046.0_anim Shot(code='q025.0_s046.0', id=9825)
retire shot task pelle2 q025.0_s046.0_light Shot(code='q025.0_s046.0', id=9825)
retire shot task pelle2 q025.0_s046.0_vfx Shot(code='q025.0_s046.0', id=9825)
retire shot task pelle2 q025.0_s046.0_comp Shot(code='q025.0_s046.0', id=9825)
retire shot task pelle2 q025.0_s046.0_render Shot(code='q025.0_s046.0', id=9825)
retire shot task pelle2 q025.0_s047.0_anim Shot(code='q025.0_s047.0', id=9826)
retire shot task pelle2 q025.0_s047.0_light Shot(code='q025.0_s047.0', id=9826)
retire shot task pelle2 q025.0_s047.0_vfx Shot(code='q025.0_s047.0', id=9826)
retire shot task pelle2 q025.0_s047.0_comp Shot(code='q025.0_s047.0', id=9826)
retire shot task pelle2 q025.0_s047.0_render Shot(code='q025.0_s047.0', id=9826)
retire shot task pelle2 q025.0_s045.0_anim Shot(code='q025.0_s045.0', id=9827)
retire shot task pelle2 q025.0_s045.0_light Shot(code='q025.0_s045.0', id=9827)
retire shot task pelle2 q025.0_s045.0_vfx Shot(code='q025.0_s045.0', id=9827)
retire shot task pelle2 q025.0_s045.0_comp Shot(code='q025.0_s045.0', id=9827)
retire shot task pelle2 q025.0_s045.0_render Shot(code='q025.0_s045.0', id=9827)
retire shot task pelle2 q035.0_s019.0_anim Shot(code='q035.0_s019.0', id=9828)
retire shot task pelle2 q035.0_s019.0_light Shot(code='q035.0_s019.0', id=9828)
retire shot task pelle2 q035.0_s019.0_vfx Shot(code='q035.0_s019.0', id=9828)
retire shot task pelle2 q035.0_s019.0_comp Shot(code='q035.0_s019.0', id=9828)
retire shot task pelle2 q035.0_s019.0_render Shot(code='q035.0_s019.0', id=9828)
retire shot task pelle2 q035.0_s039.0_anim Shot(code='q035.0_s039.0', id=9829)
retire shot task pelle2 q035.0_s039.0_light Shot(code='q035.0_s039.0', id=9829)
retire shot task pelle2 q035.0_s039.0_vfx Shot(code='q035.0_s039.0', id=9829)
retire shot task pelle2 q035.0_s039.0_comp Shot(code='q035.0_s039.0', id=9829)
retire shot task pelle2 q035.0_s039.0_render Shot(code='q035.0_s039.0', id=9829)
retire shot task pelle2 q035.0_s040.0_anim Shot(code='q035.0_s040.0', id=9830)
retire shot task pelle2 q035.0_s040.0_light Shot(code='q035.0_s040.0', id=9830)
retire shot task pelle2 q035.0_s040.0_vfx Shot(code='q035.0_s040.0', id=9830)
retire shot task pelle2 q035.0_s040.0_comp Shot(code='q035.0_s040.0', id=9830)
retire shot task pelle2 q035.0_s040.0_render Shot(code='q035.0_s040.0', id=9830)
retire shot task pelle2 q109_0_s014_0_anim Shot(code='q109_0_s014_0', id=9831)
retire shot task pelle2 q109_0_s014_0_light Shot(code='q109_0_s014_0', id=9831)
retire shot task pelle2 q109_0_s014_0_vfx Shot(code='q109_0_s014_0', id=9831)
retire shot task pelle2 q109_0_s014_0_comp Shot(code='q109_0_s014_0', id=9831)
retire shot task pelle2 q109_0_s014_0_render Shot(code='q109_0_s014_0', id=9831)
retire shot task pelle2 q019_0_s004_0_anim Shot(code='q019_0_s004_0', id=9839)
retire shot task pelle2 q019_0_s004_0_light Shot(code='q019_0_s004_0', id=9839)
retire shot task pelle2 q019_0_s004_0_vfx Shot(code='q019_0_s004_0', id=9839)
retire shot task pelle2 q019_0_s004_0_comp Shot(code='q019_0_s004_0', id=9839)
retire shot task pelle2 q019_0_s004_0_render Shot(code='q019_0_s004_0', id=9839)
retire shot task stratos_madcon q001.0_s004.0_anim Shot(code='q001.0_s004.0', id=9847)
retire shot task stratos_madcon q001.0_s004.0_light Shot(code='q001.0_s004.0', id=9847)
retire shot task stratos_madcon q001.0_s004.0_vfx Shot(code='q001.0_s004.0', id=9847)
retire shot task stratos_madcon q001.0_s004.0_comp Shot(code='q001.0_s004.0', id=9847)
retire shot task stratos_madcon q001.0_s004.0_render Shot(code='q001.0_s004.0', id=9847)
retire shot task stratos_madcon q001.0_s007.0_anim Shot(code='q001.0_s007.0', id=9850)
retire shot task stratos_madcon q001.0_s007.0_light Shot(code='q001.0_s007.0', id=9850)
retire shot task stratos_madcon q001.0_s007.0_vfx Shot(code='q001.0_s007.0', id=9850)
retire shot task stratos_madcon q001.0_s007.0_comp Shot(code='q001.0_s007.0', id=9850)
retire shot task stratos_madcon q001.0_s007.0_render Shot(code='q001.0_s007.0', id=9850)
retire shot task knutsen q005.0_s005.0_layout Shot(code='q005.0_s005.0', id=17362)
retire shot task knutsen q005.0_s005.0_block Shot(code='q005.0_s005.0', id=17362)
retire shot task knutsen q005.0_s005.0_anim Shot(code='q005.0_s005.0', id=17362)
retire shot task knutsen q005.0_s005.0_light Shot(code='q005.0_s005.0', id=17362)
retire shot task knutsen q005.0_s005.0_render Shot(code='q005.0_s005.0', id=17362)
retire shot task knutsen q005.0_s005.0_vfx Shot(code='q005.0_s005.0', id=17362)
retire shot task knutsen q005.0_s005.0_comp Shot(code='q005.0_s005.0', id=17362)
retire shot task knutsen q005.0_s006.0_layout Shot(code='q005.0_s006.0', id=17363)
retire shot task knutsen q005.0_s006.0_block Shot(code='q005.0_s006.0', id=17363)
retire shot task knutsen q005.0_s006.0_anim Shot(code='q005.0_s006.0', id=17363)
retire shot task knutsen q005.0_s006.0_light Shot(code='q005.0_s006.0', id=17363)
retire shot task knutsen q005.0_s006.0_render Shot(code='q005.0_s006.0', id=17363)
retire shot task knutsen q005.0_s006.0_vfx Shot(code='q005.0_s006.0', id=17363)
retire shot task knutsen q005.0_s006.0_comp Shot(code='q005.0_s006.0', id=17363)
retire shot task knutsen q005.0_s012.0_layout Shot(code='q005.0_s012.0', id=17369)
retire shot task knutsen q005.0_s012.0_block Shot(code='q005.0_s012.0', id=17369)
retire shot task knutsen q005.0_s012.0_anim Shot(code='q005.0_s012.0', id=17369)
retire shot task knutsen q005.0_s012.0_light Shot(code='q005.0_s012.0', id=17369)
retire shot task knutsen q005.0_s012.0_render Shot(code='q005.0_s012.0', id=17369)
retire shot task knutsen q005.0_s012.0_vfx Shot(code='q005.0_s012.0', id=17369)
retire shot task knutsen q005.0_s012.0_comp Shot(code='q005.0_s012.0', id=17369)
retire shot task knutsen q005.0_s013.0_layout Shot(code='q005.0_s013.0', id=17370)
retire shot task knutsen q005.0_s013.0_block Shot(code='q005.0_s013.0', id=17370)
retire shot task knutsen q005.0_s013.0_anim Shot(code='q005.0_s013.0', id=17370)
retire shot task knutsen q005.0_s013.0_light Shot(code='q005.0_s013.0', id=17370)
retire shot task knutsen q005.0_s013.0_render Shot(code='q005.0_s013.0', id=17370)
retire shot task knutsen q005.0_s013.0_vfx Shot(code='q005.0_s013.0', id=17370)
retire shot task knutsen q005.0_s013.0_comp Shot(code='q005.0_s013.0', id=17370)
retire shot task knutsen q005.0_s023.0_layout Shot(code='q005.0_s023.0', id=17380)
retire shot task knutsen q005.0_s023.0_block Shot(code='q005.0_s023.0', id=17380)
retire shot task knutsen q005.0_s023.0_anim Shot(code='q005.0_s023.0', id=17380)
retire shot task knutsen q005.0_s023.0_light Shot(code='q005.0_s023.0', id=17380)
retire shot task knutsen q005.0_s023.0_render Shot(code='q005.0_s023.0', id=17380)
retire shot task knutsen q005.0_s023.0_vfx Shot(code='q005.0_s023.0', id=17380)
retire shot task knutsen q005.0_s023.0_comp Shot(code='q005.0_s023.0', id=17380)
retire shot task knutsen q005.0_s025.0_layout Shot(code='q005.0_s025.0', id=17382)
retire shot task knutsen q005.0_s025.0_block Shot(code='q005.0_s025.0', id=17382)
retire shot task knutsen q005.0_s025.0_anim Shot(code='q005.0_s025.0', id=17382)
retire shot task knutsen q005.0_s025.0_light Shot(code='q005.0_s025.0', id=17382)
retire shot task knutsen q005.0_s025.0_render Shot(code='q005.0_s025.0', id=17382)
retire shot task knutsen q005.0_s025.0_vfx Shot(code='q005.0_s025.0', id=17382)
retire shot task knutsen q005.0_s025.0_comp Shot(code='q005.0_s025.0', id=17382)
retire shot task knutsen q005.0_s026.0_layout Shot(code='q005.0_s026.0', id=17383)
retire shot task knutsen q005.0_s026.0_block Shot(code='q005.0_s026.0', id=17383)
retire shot task knutsen q005.0_s026.0_anim Shot(code='q005.0_s026.0', id=17383)
retire shot task knutsen q005.0_s026.0_light Shot(code='q005.0_s026.0', id=17383)
retire shot task knutsen q005.0_s026.0_render Shot(code='q005.0_s026.0', id=17383)
retire shot task knutsen q005.0_s026.0_vfx Shot(code='q005.0_s026.0', id=17383)
retire shot task knutsen q005.0_s026.0_comp Shot(code='q005.0_s026.0', id=17383)
retire shot task knutsen q006.0_s003.0_layout Shot(code='q006.0_s003.0', id=17390)
retire shot task knutsen q006.0_s003.0_block Shot(code='q006.0_s003.0', id=17390)
retire shot task knutsen q006.0_s003.0_anim Shot(code='q006.0_s003.0', id=17390)
retire shot task knutsen q006.0_s003.0_light Shot(code='q006.0_s003.0', id=17390)
retire shot task knutsen q006.0_s003.0_render Shot(code='q006.0_s003.0', id=17390)
retire shot task knutsen q006.0_s003.0_vfx Shot(code='q006.0_s003.0', id=17390)
retire shot task knutsen q006.0_s003.0_comp Shot(code='q006.0_s003.0', id=17390)
retire shot task knutsen q016.0_s010.0_layout Shot(code='q016.0_s010.0', id=17406)
retire shot task knutsen q016.0_s010.0_block Shot(code='q016.0_s010.0', id=17406)
retire shot task knutsen q016.0_s010.0_anim Shot(code='q016.0_s010.0', id=17406)
retire shot task knutsen q016.0_s010.0_light Shot(code='q016.0_s010.0', id=17406)
retire shot task knutsen q016.0_s010.0_render Shot(code='q016.0_s010.0', id=17406)
retire shot task knutsen q016.0_s010.0_vfx Shot(code='q016.0_s010.0', id=17406)
retire shot task knutsen q016.0_s010.0_comp Shot(code='q016.0_s010.0', id=17406)
retire shot task knutsen q002.5_s003.0_layout Shot(code='q002.5_s003.0', id=17455)
retire shot task knutsen q002.5_s003.0_block Shot(code='q002.5_s003.0', id=17455)
retire shot task knutsen q002.5_s003.0_anim Shot(code='q002.5_s003.0', id=17455)
retire shot task knutsen q002.5_s003.0_light Shot(code='q002.5_s003.0', id=17455)
retire shot task knutsen q002.5_s003.0_render Shot(code='q002.5_s003.0', id=17455)
retire shot task knutsen q002.5_s003.0_vfx Shot(code='q002.5_s003.0', id=17455)
retire shot task knutsen q002.5_s003.0_comp Shot(code='q002.5_s003.0', id=17455)
retire shot task knutsen q002.5_s004.0_layout Shot(code='q002.5_s004.0', id=17456)
retire shot task knutsen q002.5_s004.0_block Shot(code='q002.5_s004.0', id=17456)
retire shot task knutsen q002.5_s004.0_anim Shot(code='q002.5_s004.0', id=17456)
retire shot task knutsen q002.5_s004.0_light Shot(code='q002.5_s004.0', id=17456)
retire shot task knutsen q002.5_s004.0_render Shot(code='q002.5_s004.0', id=17456)
retire shot task knutsen q002.5_s004.0_vfx Shot(code='q002.5_s004.0', id=17456)
retire shot task knutsen q002.5_s004.0_comp Shot(code='q002.5_s004.0', id=17456)
retire shot task knutsen q002.5_s011.0_layout Shot(code='q002.5_s011.0', id=17463)
retire shot task knutsen q002.5_s011.0_block Shot(code='q002.5_s011.0', id=17463)
retire shot task knutsen q002.5_s011.0_anim Shot(code='q002.5_s011.0', id=17463)
retire shot task knutsen q002.5_s011.0_light Shot(code='q002.5_s011.0', id=17463)
retire shot task knutsen q002.5_s011.0_render Shot(code='q002.5_s011.0', id=17463)
retire shot task knutsen q002.5_s011.0_vfx Shot(code='q002.5_s011.0', id=17463)
retire shot task knutsen q002.5_s011.0_comp Shot(code='q002.5_s011.0', id=17463)
retire shot task knutsen q002.5_s012.0_layout Shot(code='q002.5_s012.0', id=17464)
retire shot task knutsen q002.5_s012.0_block Shot(code='q002.5_s012.0', id=17464)
retire shot task knutsen q002.5_s012.0_anim Shot(code='q002.5_s012.0', id=17464)
retire shot task knutsen q002.5_s012.0_light Shot(code='q002.5_s012.0', id=17464)
retire shot task knutsen q002.5_s012.0_render Shot(code='q002.5_s012.0', id=17464)
retire shot task knutsen q002.5_s012.0_vfx Shot(code='q002.5_s012.0', id=17464)
retire shot task knutsen q002.5_s012.0_comp Shot(code='q002.5_s012.0', id=17464)
retire shot task knutsen q002.5_s014.0_layout Shot(code='q002.5_s014.0', id=17466)
retire shot task knutsen q002.5_s014.0_block Shot(code='q002.5_s014.0', id=17466)
retire shot task knutsen q002.5_s014.0_anim Shot(code='q002.5_s014.0', id=17466)
retire shot task knutsen q002.5_s014.0_light Shot(code='q002.5_s014.0', id=17466)
retire shot task knutsen q002.5_s014.0_render Shot(code='q002.5_s014.0', id=17466)
retire shot task knutsen q002.5_s014.0_vfx Shot(code='q002.5_s014.0', id=17466)
retire shot task knutsen q002.5_s014.0_comp Shot(code='q002.5_s014.0', id=17466)
retire shot task knutsen q002.5_s022.0_layout Shot(code='q002.5_s022.0', id=17474)
retire shot task knutsen q002.5_s022.0_block Shot(code='q002.5_s022.0', id=17474)
retire shot task knutsen q002.5_s022.0_anim Shot(code='q002.5_s022.0', id=17474)
retire shot task knutsen q002.5_s022.0_light Shot(code='q002.5_s022.0', id=17474)
retire shot task knutsen q002.5_s022.0_render Shot(code='q002.5_s022.0', id=17474)
retire shot task knutsen q002.5_s022.0_vfx Shot(code='q002.5_s022.0', id=17474)
retire shot task knutsen q002.5_s022.0_comp Shot(code='q002.5_s022.0', id=17474)
retire shot task knutsen q010.0_s001.0_layout Shot(code='q010.0_s001.0', id=17493)
retire shot task knutsen q010.0_s001.0_block Shot(code='q010.0_s001.0', id=17493)
retire shot task knutsen q010.0_s001.0_anim Shot(code='q010.0_s001.0', id=17493)
retire shot task knutsen q010.0_s001.0_light Shot(code='q010.0_s001.0', id=17493)
retire shot task knutsen q010.0_s001.0_render Shot(code='q010.0_s001.0', id=17493)
retire shot task knutsen q010.0_s001.0_vfx Shot(code='q010.0_s001.0', id=17493)
retire shot task knutsen q010.0_s001.0_comp Shot(code='q010.0_s001.0', id=17493)
retire shot task knutsen q010.0_s004.0_layout Shot(code='q010.0_s004.0', id=17496)
retire shot task knutsen q010.0_s004.0_block Shot(code='q010.0_s004.0', id=17496)
retire shot task knutsen q010.0_s004.0_anim Shot(code='q010.0_s004.0', id=17496)
retire shot task knutsen q010.0_s004.0_light Shot(code='q010.0_s004.0', id=17496)
retire shot task knutsen q010.0_s004.0_render Shot(code='q010.0_s004.0', id=17496)
retire shot task knutsen q010.0_s004.0_vfx Shot(code='q010.0_s004.0', id=17496)
retire shot task knutsen q010.0_s004.0_comp Shot(code='q010.0_s004.0', id=17496)
retire shot task knutsen q010.0_s019.0_layout Shot(code='q010.0_s019.0', id=17511)
retire shot task knutsen q010.0_s019.0_block Shot(code='q010.0_s019.0', id=17511)
retire shot task knutsen q010.0_s019.0_anim Shot(code='q010.0_s019.0', id=17511)
retire shot task knutsen q010.0_s019.0_light Shot(code='q010.0_s019.0', id=17511)
retire shot task knutsen q010.0_s019.0_render Shot(code='q010.0_s019.0', id=17511)
retire shot task knutsen q010.0_s019.0_vfx Shot(code='q010.0_s019.0', id=17511)
retire shot task knutsen q010.0_s019.0_comp Shot(code='q010.0_s019.0', id=17511)
retire asset task pelle2 Design_bie Asset(code='bie', id=2649)
retire asset task pelle2 Model_bie Asset(code='bie', id=2649)
retire asset task pelle2 UV_bie Asset(code='bie', id=2649)
retire asset task pelle2 Texture_bie Asset(code='bie', id=2649)
retire asset task pelle2 Shading_bie Asset(code='bie', id=2649)
retire asset task pelle2 Rig_bie Asset(code='bie', id=2649)
retire asset task pelle2 Skin_bie Asset(code='bie', id=2649)
retire asset task pelle2 CustomRig_bie Asset(code='bie', id=2649)
retire asset task pelle2 FaceRig_bie Asset(code='bie', id=2649)
retire asset task pelle2 Assembly_bie Asset(code='bie', id=2649)
retire asset task pelle2 Hair_bie Asset(code='bie', id=2649)
retire asset task knutsen castle_int_design Asset(code='castle_int', id=4233)
retire asset task knutsen castle_int_proxy Asset(code='castle_int', id=4233)
retire asset task knutsen castle_int_texture Asset(code='castle_int', id=4233)
retire asset task knutsen castle_int_shading Asset(code='castle_int', id=4233)
retire asset task knutsen castle_int_shapes Asset(code='castle_int', id=4233)
retire asset task knutsen castle_int_sim Asset(code='castle_int', id=4233)
retire asset task knutsen castle_int_setdress Asset(code='castle_int', id=4233)
retire asset task knutsen train_ext_design Asset(code='train KILL', id=4238)
retire asset task knutsen train_int_design Asset(code='train_int KILL', id=4239)
retire asset task knutsen trainstation_design Asset(code='trainstation KILL', id=4240)
retire asset task knutsen tunnel_int_design Asset(code='tunnel_int KILL', id=4242)
retire asset task knutsen hval_tivoli_int_design Asset(code='hvaltivoli_int KILL', id=4246)
retire asset task knutsen set_dress_model Asset(code='set_dress', id=4611)
retire asset task knutsen set_dress_rig Asset(code='set_dress', id=4611)
retire asset task knutsen set_dress_texture Asset(code='set_dress', id=4611)
retire asset task knutsen set_dress_shading Asset(code='set_dress', id=4611)
retire asset task knutsen set_dress_proxy Asset(code='set_dress', id=4611)
retire asset task knutsen set_dress_shapes Asset(code='set_dress', id=4611)
retire asset task knutsen set_dress_sim Asset(code='set_dress', id=4611)
retire asset task knutsen set_dress_design Asset(code='set_dress', id=4611)
retire asset task knutsen set_dress_setdress Asset(code='set_dress', id=4611)
retire asset task solan2 generic crowd #9_design Asset(code='generic crowd #9', id=4649)
retire asset task solan2 Ext. Mountain Gorge_design Asset(code='Jo Delete', id=4680)
retire asset task solan2 Gorge_maipo/aukrust Asset(code='Jo Delete', id=4680)
retire asset task solan2 Ext. Slope_design Asset(code='Jo delite', id=4689)
retire asset task solan2 The Map Real size_design Asset(code='Jo delite', id=4696)
retire asset task solan2 paraglider_design Asset(code='Jo Delete', id=4717)
retire asset task knutsen xgKHdquK_design Asset(code='DELETE', id=4795)
retire asset task knutsen xgKHdquK_proxy Asset(code='DELETE', id=4795)
retire asset task knutsen xgKHdquK_model Asset(code='DELETE', id=4795)
retire asset task knutsen xgKHdquK_texture Asset(code='DELETE', id=4795)
retire asset task knutsen xgKHdquK_shading Asset(code='DELETE', id=4795)
retire asset task knutsen xgKHdquK_shapes Asset(code='DELETE', id=4795)
retire asset task knutsen xgKHdquK_rig Asset(code='DELETE', id=4795)
retire asset task knutsen xgKHdquK_sim Asset(code='DELETE', id=4795)
retire asset task knutsen xgKHdquK_setdress Asset(code='DELETE', id=4795)
"""