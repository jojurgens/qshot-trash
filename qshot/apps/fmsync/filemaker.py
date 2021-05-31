# -*- coding: utf-8 -*-
from __future__ import print_function
import time
import MySQLdb
import MySQLdb.cursors
from sync_hours_helpers import _log1, _log2, _log3, _log_error, _log_warn

CURSOR = None
CONNECTION = None

class Credentials(object):
	@classmethod
	def qshot_test(cls):
		from qshot.sql.database import DATABASE_SETTINGS
		ip = DATABASE_SETTINGS['mysql_hostname']
		user = DATABASE_SETTINGS['mysql_user']
		pw = DATABASE_SETTINGS['mysql_password']
		db = 'qshot4'#+'_dev'
		return [ip, user, pw, db]

	@classmethod
	def fm(cls):
		ip = "10.40.10.1"
		user = "qa_filemaker_jo"
		pw = "j0k3RKhy10eEvpfinTE4rqsL"
		db = "qa_filemaker"
		return [ip, user, pw, db]

	@classmethod
	def fm_test(cls):
		raise RuntimeError('slkdlsdlskldkd')
		ip = "10.40.10.1"
		user = "qa_filemaker_jo"
		pw = "j0k3RKhy10eEvpfinTE4rqsL"
		db = 'qa_filemaker_dev'
		return [ip, user, pw, db]

def connect_fm():
	tm = time.time()
	global CURSOR, CONNECTION
	CONNECTION = MySQLdb.connect(cursorclass=MySQLdb.cursors.DictCursor,
	                             charset="utf8",
	                             *Credentials.fm())

	CURSOR = CONNECTION.cursor()
	_log2('Filemaker: Connected in {:.2f} seconds'.format(time.time()-tm))
	return CONNECTION

def execute_fm_query(querystr, commit=False, use_default_connection=True, quiet=False):
	tm = time.time()
	if use_default_connection:
		if not CURSOR:
			connect_fm()
		cursor = CURSOR
		connection = CONNECTION
		close = False
	else:
		connection = connect_fm()
		cursor = connection.cursor()
		close = True

	try:
		cursor.execute(querystr)
	except MySQLdb.OperationalError:
		connect_fm()
		cursor = CURSOR
		cursor.execute(querystr)
	result = cursor.fetchall()

	querystr = querystr.replace('\n', ' ').replace('\t', ' ')
	if not quiet:
		if querystr.lower().startswith('select'):
			_log2(u'FM: Found {count} row{s} in {tm:.2f} seconds with query "{query}"'
				  .format(count=len(result), s='' if len(result)==1 else '',
						  tm=time.time()-tm, query=querystr))
		else:
			_log2(u'FM: Executed query in {tm:.2f} seconds - "{q}"'
				  .format(tm=time.time(), q=querystr))

	if commit:
		connection.commit()

	if close:
		connection.close()
	return result

def get_activities(project_id=None, step_actitivies=None, entity_type='',
				   asset_type='', ended=False, sort_steps=False):
	from qshot.config.tasks import get_steps_all
	from qshot import api
	steps = get_steps_all()

	clauses = ["qs_step IS NOT NULL AND qs_step != ''"]
	if project_id:
		clauses.append('project_id=%i' % project_id)
	if entity_type:
		clauses.append("qs_entity_type='%s'" % entity_type)

	if step_actitivies is True:
		clauses.append("qs_entity_type IS NOT NULL AND qs_entity_type NOT IN ('', '-none')")
	elif entity_type:
		clauses.append("qs_entity_type='%s'" % entity_type)
	elif step_actitivies is False:
		clauses.append("(qs_entity_type IS NULL OR qs_entity_type IN ('', '-none'))")

	if asset_type:
		if asset_type.lower() not in ('char', 'prop', 'set'):
			asset_type = 'prop'
		clauses.append("qs_asset_type='%s'" % asset_type)

	if not ended:
		clauses.append("ended_task=0")

	query = 'SELECT * FROM Qa_activities WHERE \n  ' + '\n  AND '.join(clauses)
	print(query)

	activities = execute_fm_query(query)

	for ac in activities:
		if ac['qs_step'] in (None, '', '-none'):
			qshot.RAISE_HELL('Activity has no step')
		else:
			ac['step_obj'] = steps[ac['qs_step']]

	if sort_steps:
		#if not all(['step_obj'] in ac for ac in result[])
		activities = sorted(activities, key=lambda ac: [ac['qs_entity_type'],
														ac['project_id'],
														ac['step_obj'].weight])
	return activities

if __name__=='__main__':
	get_activities(project_id=138, step_actitivies=True, sort_steps=True)

"""
id	project_id	NAME	TYPE	step	qs_entity_type	qs_asset_type	qs_step
559	138	CHAR: CLOTH	animasjon	cloth
296	191	CHAR: DRAPE	animasjon	cloth
125	208	CHAR: FUR	animasjon	groom
293	191	CHAR: GROOM	animasjon	groom
113	208	CHAR: LOOK	animasjon	look	Asset	char	look
110	208	CHAR: MODEL	animasjon	model	Asset	char	model
116	208	CHAR: RIG	animasjon	rig
122	208	CHAR: SHAPES	animasjon	shapes
317	191	PROP: LOOK	animasjon	look
191	205	PROP: MODEL	animasjon	model
586	138	PROP: MODEL PREVIZ	animasjon	model
320	191	PROP: RIG	animasjon	rig
305	191	SET: LOOK	animasjon	look
302	191	SET: MODEL	animasjon	model
574	138	SET: MODEL PREVIZ	animasjon	model
308	191	SET: RIG	animasjon	rig
311	191	SET: SETDRESS	animasjon	setdress

107	208	SEQ: ANIM	animasjon	anim
1014	320	SEQ: ASSET SIM	animasjon	assfx
188	205	SEQ: COMP	animasjon	comp
853	140	SEQ: LAYOUT	animasjon	layout
119	208	SEQ: LIGHT	animasjon	ligh

"""
def set_qshot_values():
	shitballs = [
		('CHAR: MODEL',  'Asset',    'char', 'model'),
		#CHAR MODEL
		#CHAR SHAPES
		#CHAR: CLOTH
		#CHAR: DRAPE
		('CHAR: LOOK',   'Asset',    'char', 'look'),
		('CHAR: RIG',    'Asset',    'char', 'look'),
		('CHAR: FUR',    'Asset',    'char', 'fur'),
		('CHAR: FUR',    'Asset',    'char', 'fur'),
		('CHAR: SHAPES', 'Asset',    'char', 'Shapes'),

		('PROP: MODEL',  'Asset',    'prop', 'model'),
		('PROP: LOOK',   'Asset',    'prop', 'look'),
		('PROP: RIG',    'Asset',    'prop', 'look'),
		('PROP: FUR',    'Asset',    'prop', 'groom'),
		('PROP: SHAPES', 'Asset',    'prop', 'shapes'),
		('SET: MODEL',   'Asset',    'set',  'model'),
		('SET: LOOK',    'Asset',    'set',  'look'),
		('SET: RIG',     'Asset',    'set',  'look'),
		('SET: FUR',     'Asset',    'set',  'groom'),
		('SET: SHAPES',  'Asset',    'set',  'Shapes'),
		('SEQ: LAYOUT',  'Sequence', '',     'layout'),
		('SEQ: ANIM',    'Sequence', '',     'anim'),
		('SEQ: LIGHT',   'Sequence', '',     'light'),
		('SEQ: COMP',    'Sequence', '',     'comp'),
	]

	for name, enttype, asstype, step in shitballs:
		query = ("SELECT project_id, COUNT(id) FROM  qa_activities"
				 " WHERE `Name`='%s' GROUP BY project_id" % name)
		rows = execute_fm_query(query, quiet=True)
		if any([row['COUNT(id)']>1 for row in rows]):
			print('Too many: %s' % name)
		else:
			#print('%s: %i rows' % (name,  len(rows)))
			stmnt = ("UPDATE qa_activities SET qs_entity_type='{enttype}',"
					 " qs_asset_type='{asstype}', qs_step='{step}'"
					 " WHERE `Name`='{name}'; # {count}"
					 .format(count=len(rows), **locals()))
			print(stmnt)


##from qshot import api
##users = api.execute_query('SELECT shortname, fm FROM User WHERE fm IS NOT NULL')
##users = dict((x['fm'], x['shortname']) for x in users)
##for fm, shortname in users.items():
##	print("UPDATE qa_hours SET qs_username='%s' WHERE `sheet_employee_id`=%i;" % (shortname, fm))

"""
if __name__=='__main__':
	projects = execute_fm_query('SELECT name, id FROM qa_projects')
	projects = dict((x['id'], x['name']) for x in projects)
	for fm, prname in projects.items():
		try:
			print("UPDATE qa_activities SET qs_projectname='%s' WHERE project_id=%i;" % (prname.encode("utf8"), fm))
		except:
			pass

from qshot import api
projects = api.execute_query('SELECT code, fm FROM Project WHERE fm IS NOT NULL')
projects = dict((x['fm'], x['code']) for x in projects)
for fm, prname in projects.items():
	print("UPDATE qa_activities SET qs_projectname='%s' WHERE project_id=%i;" % (prname, fm))
	print("UPDATE qa_hours SET qs_projectname='%s' WHERE project_id=%i;" % (prname, fm))


UPDATE qa_activities SET qs_projectname='-none' WHERE qs_projectname IS NULL OR qs_projectname='';
UPDATE qa_activities SET qs_entity_type='-none' WHERE qs_entity_type IS NULL OR qs_entity_type='';
UPDATE qa_activities SET qs_asset_type='-none' WHERE qs_asset_type IS NULL OR qs_asset_type='';
UPDATE qa_activities SET qs_step='-none' WHERE qs_step IS NULL OR qs_step='';
"""