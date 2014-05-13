# ------------------------------------------------------------------------------
# set sys.path
import imp, os, sys
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
# ------------------------------------------------------------------------------

from qshot.api._base import resolve_entity
from qshot.sql.model import *
import qshot.sql.model as m


def retire(entity_type, ids):
	if isinstance(ids, (int, long)):
		ids = [ids]
	table = TABLES[entity_type]
	#from sqlalchemy.orm import subqueryload
	#record = table.query().options(subqueryload('*')).filter(table.id==17453).all()
	columns = []
	if entity_type == 'Sequence':
		columns = ['tasks','shots', 'notes']
	if entity_type == 'Shot':
		columns = ['tasks','versions', 'assets', 'sequence', 'notes']
	elif entity_type=='Asset':
		columns = ['tasks','files', 'notes']

	records = table.find(table.id.in_(ids), joinedload=columns)

	for rec in records:
		if entity_type=='Shot':
			retire_shot(rec, commit=False)
		if entity_type=='Sequence':
			retire_sequence(rec, commit=False)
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

def retire_sequence(rec, commit=True):
	for s in rec.shots:
		retire_shot(s, False)
	for t in rec.tasks:
		retire_task(t, False)

	retire = Retired(entity_type = 'Sequence',
	                 entity_id = rec.id,
	                 code = rec.code,
	                 data = {'project_id': rec.project_id})
	retire.add_to_session()

	rec.project = None
	rec.retired = True
	rec.code =  'RETIRED:'+rec.code
	rec.commit()

def retire_shot(rec, commit=True):

	retire = Retired(entity_type = 'Shot',
		          entity_id = rec.id,
		          code = rec.code,
	              data ={'sequence_id': rec.sequence_id,
	                     'tasks': [x.id for x in rec.notes],
	                     'notes': [x.id for x in rec.notes],
	                     'versions': [x.id for x in rec.versions],
	                     'project_id': rec.project_id})

	seqname = rec.seqname
	seq = rec.sequence
	assert rec in seq.shots
	rec.sequence = None
	assert rec not in seq.shots
	assert rec.seqname == None
	retire.add_to_session()

	rec.code =  'RETIRED:'+rec.code
	rec.retired = True

	for x in rec.notes:
		retire_note(x, False)
	for x in rec.tasks:
		retire_task(x, False)
	for x in rec.versions:
		retire_version(x, False)

	if commit:
		rec.commit()

def retire_task(rec, commit=True):
	retire = Retired(entity_type = 'Task',
		          entity_id = rec.id,
		          code = rec.code,
	              data = {'asset_id': rec.asset_id,
	                      'shot_id': rec.shot_id,
	                      'usernames': rec.usernames,
	                      'users': [usr.id for usr in rec.users],
	                      'notes': [n.id for n in rec.notes],
	                      'project_id': rec.project_id})
	retire.add_to_session()

	rec.code =  'RETIRED:'+rec.code
	rec.retired = True

	values_before = [rec.project, rec.asset, rec.shot, rec.usernames, rec.users]
	#values_before = [rec.project_id, rec.asset_id, rec.shot_id, rec.usernames, rec.users]
	rec.project = None
	rec.asset = None
	rec.shot = None
	rec.usernames = None
	rec.users = []

	for x in rec.notes:
		retire_note(x, False)

	values_after = [rec.project, rec.asset, rec.shot, rec.usernames, rec.users]
	assert values_after == [None, None, None, '', []]

	if commit:
		rec.commit()


def retire_note(rec, commit=True):
	retire = Retired(entity_type = 'Note',
		          entity_id = rec.id,
		          code = rec.code,
	              data = {'shots': [x.id for x in rec.shots],
	                      'assets': [x.id for x in rec.assets],
	                      'tasks': [x.id for x in rec.tasks],
	                      'project_id': rec.project_id})
	retire.add_to_session()

	rec.code =  'RETIRED:'+rec.code
	rec.retired = True
	rec.project = None
	rec.assets = []
	rec.shots = []
	rec.tasks = []

	if commit:
		rec.commit()



def retire_version(rec, commit=True):
	retire = Retired(entity_type = 'Note',
		          entity_id = rec.id,
		          code = rec.code,
	              data = {'shot_id': rec.shot_id,
	                      'take_id': rec.shot_id,
	                      'project_id': rec.project_id})
	retire.add_to_session()

	rec.code =  'RETIRED:'+rec.code
	rec.retired = True
	rec.project = None
	rec.shot = None
	rec.take = None

	if commit:
		rec.commit()

if __name__=='__main__':
	retire('Sequence', 1678)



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
