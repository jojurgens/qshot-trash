import qshot
import qshot.sql.model as m
import qshot.api.db as db

def __task_set_thumbnail_shot_testing():
	shots = api.find('Shot', project_id=project_ids)
	shots.tasks
	shots.versions
##	print 'QUERY 2:\n%s\n\n' % sqh.format_query(query_shot)
	#shots = query_shot.execute()

##	query_tasks = api.find('Task',
##	                       m.Task.shot_id != None,
##	                       project_id=project_ids)
##	tasks = query_tasks.execute()
##
##	query_versions = api.find('Version',
##	                                    m.Version.shot_id != None,
##	                                    project_id=project_ids)
##	versions = query_versions.execute()
##	shots_by_id = dict((s['id'],s) for s in shots)
##
##	for s in shots:
##		s['tasks'] = []
##		s['versions'] = []
##	for t in tasks:
##		t['shot'] = shots_by_id.get(t['shot_id'], [])
##		if t['shot']:
##			t['shot']['tasks'].append(t)
##
##	for v in versions:
##		v['shot'] = shots_by_id.get(v['shot_id'], [])
##		if v['shot']:
##			v['shot']['versions'].append(v)

	if not (task_thumb and version_thumb)\
			   or  task_thumb.get('thumbnail_created_at') != version_thumb.get('thumbnail_created_at'):
		CHANGES.append({'id': task['id'],
				                '__code': task['code'],
				                '__projectname': task['projectname'],
				                #'__hello': 'a',
				                #'__record': task,
				                #'_thumbnail_old': task['_thumbnail'],
				                '_thumbnail': str(version_thumb)})
		if printt:
			PRINT( 'Set version thumbnail on', api.repr_(task))

##			elif SHOT_HAS_THUMBNAIL and shot['_thumbnail']:
##				shot_thumb = eval_thumbstr(shot['_thumbnail'])
##
##				if task_thumb and shot_thumb:
##					for k in task_thumb.keys():
##						if task_thumb[k] != shot_thumb[k]:
##							print 'mismatch',task['code'], k
##
##				if task_thumb != shot_thumb:
##					CHANGES.append({'id': task['id'],
##					                '__code': task['code'],
##					                '__projectname': task['projectname'],
##					                #'__record': task,
##					                #'__hello': 'b',
##					                #'_thumbnail_old': task['_thumbnail'],
##					                '_thumbnail': shot['_thumbnail']})
##					print '%s\n%s\n' % (task['_thumbnail'],shot['_thumbnail'])
##					if printt:
##						print 'Set shot thumbnail on', api_find.repr_(task)
	elif printt:
		PRINT( 'NO THUMBNAIL %s' % api.repr_(task))
		NO_THUMBNAILS.append(task.id)
	PRINT( 'LEN CHANGES 2 %s' %len(CHANGES))
	
	
	##	from qshot import Path
	##	import pprint
	##	f = Path(__file__).parent / 'task_set_thumbnail_shot.py'
	##	f.write(pprint.pformat(CHANGES))	
	# --------------------------------------------------------------------------

	def eval_thumbstr(text):
		if text not in (None,'','None'):
			1
			
	
def __find_dupe_tasks(app=None):

	# Delete dupes
	"""
		# Delete dupes
		ids = []
		for bunch in dupes:
			for t in bunch[1:]:
				print t.code, t.sequence_id, t.shot_id, t.link_type, t.status, t.usernames
				ids.append(t.id)
		raw_input(recs = m.Task.find(m.Task.id.in_(ids)))
		import qshot.api.retire as ret
		for rec in recs:
			ret.retire_task(rec)
	"""
	# Alternative solution:
	"""
	check_dupes = db.execute(("SELECT COUNT(CODE), CODE FROM  task "
	                           "WHERE projectname='elias' AND LINK_TYPE='Shot' "
	                           "AND shot_id IS NOT NULL "
	                           "GROUP BY CODE"))
	dupes = []
	for c in check_dupes:
		if c['COUNT(CODE)'] > 1:
			dupes.append(str(c['CODE']))
	shots = m.Task.find(m.Task.projectname=='elias', m.Task.code.in_(dupes))
	if dupes:
		pri nt '-'*50
		pri nt 'DUPLICATE TASKS:'
		pri nt '\n'.join(dupes)
		rai se Exception('Found duplicate tasks')
	else:   
		pri nt 'No dupes'
		#

	from qshot.lib.gmail import GMail, Message
	gmail = GMail('Qshot <qshotmail@gmail.com>','Qvisten123')
	message = Message(to = 'jo@qvisten.no,jojurgens@gmail.com', subject = 'QSHOT ERROR: Duplicate Tasks',
		              text = ('This is an auto generated massage from your friend Python.\n\n' 'There are duplicate tasks in the database. Please do something!\n\n'+\
	                          '\n'.join(dupes)), sender = 'Qshot <qshotmail@gmail.com>')
	gmail.send(message)
	"""
		
def update(entity_type, changes,
           commit=None,
           declarative=True,
           execute_raw_sql = False,
           events=None,
           return_records=False):
	if declarative and execute_raw_sql:
		raise qshot.ArgumentError('declarative and execute_raw_sql cannot both be True')
	if not declarative and not execute_raw_sql:
		raise qshot.ArgumentError('declarative and execute_raw_sql cannot both be False')
	# etc

	if not declarative and events:
		raise qshot.ArgumentError('events cannot be used when declarative is False')

	result = {'columns': [], 'changed': {}, 'unchanged': [], 'records': None}
	if not changes:
		return result

	table = m.TABLES[entity_type]
	columns = table.columns().keys()

	if declarative:
		entities_by_id = _update_declarative(changes, entity_type, columns, result, commit, events)
	elif execute_raw_sql:
		_update_raw(changes, columns, table, commit)

##	else:
##		for change in changes:
##			for k, value in change.items():
##				if k == 'id' or k.startswith('__'):# not in columns:
##					continue
##				if k in columns:
##					update = table.__table__.update()\
##				        .where(table.id==change['id'])\
##				        .values({'_thumbnail': 'asdasd'})#k: value,
##						#.values(_thumbnail='asssdd23d')#k: value,
##						#.values({'_thumbnail': 'asdasd'})#k: value,
##					print update
##				else:
##					print 'Not a column:', k


	if return_records:
		if declarative:
			result['records'] = entities_by_id.values()
		else:
			ids = list(set([x['id'] for x in changes]))
			result['records'] = api.find(entity_type, id=ids).records
			print [r._thumbnail for r in result['records']]
	return result

def _update_raw(changes, columns, table, commit):
	statements = []
	for change in changes:
		for k, value in change.items():
			if k == 'id' or k.startswith('__'):# not in columns:
				continue
			if k in columns:
				statement = ('UPDATE {tablename} SET '
				             '{column}="{value}" '
				             'WHERE id={id};').format(tablename=table.__tablename__,
				                                      column=k, value=value,
				                                      id=change['id'])
			statements.append(statement)
	#print '\n'.join(statements)
	if commit:
		for statement in statements:
			db.execute(statement)

def _update_declarative(changes, entity_type, columns, result, commit, events):
	ids = sorted(set([c['id'] for c in changes]))
	query = api.find(entity_type, id=ids)
	entities_by_id = dict((t.id,t) for t in query.records)

	for change in changes:
		for k, value in change.items():
			if k == 'id' or k.startswith('__'):# not in columns:
				continue
			if k in columns:
				print '%s\n%s\n%s\n' % (entity.code, value_orig, value)
				ID = (entity.projectname, entity.link_type, entity.code)
				setattr(entity, k, value)
				#result['records'].append(entity)
				result['columns'].append([entity.id, k, value_orig, value, ID])
				result['changed'].setdefault(entity.id, {})
				result['changed'][entity.id][k] = [value_orig, value, ID]
			else:
				result['unchanged'].append([entity.id, k, value_orig, ID])

	if commit:
		current_events_setting = qshot.sql.events.NO_EVENTS2
		qshot.sql.events.NO_EVENTS2 = not events
		_commit()
		qshot.sql.events.NO_EVENTS2 = current_events_setting
	return entities_by_id



def __set_seqtask_biddays():
	from qshot.sql.model import Task
	import qshot.apps.schedule.tripletex_import2 as trip
	tasks = Task.find(Task.link_type=='Sequence',
	                  Task.projectname=='elias',
	                  Task.step.in_(['layout','anim']),
	                  joinedload=['sequence'])

	def _update_shots(seqtask, bid_days):
		shottasks = Task.find(Task.shot_id.in_([x.id for x in seqtask.sequence.shots]),
		                      Task.step==t.step)
		for st in shottasks:
			if round(bid_days,3) != round(st.bid_days,3):
				print '   ',st, st.bid_days, '>', bid_days
				st.bid_days = bid_days

	for t in tasks:
		bid_days = t.sequence.cut_duration / 24 / trip.SEC_PER_DAY[t.step]
		if t.bid_days:
			if round(bid_days,3) != round(t.bid_days,3):
				print t.code, t.bid_days, '>', bid_days
				t.bid_days = bid_days
				_update_shots(t, bid_days)
				#print 'UPDATE Task SET bid_days=%s WHERE id=%i;' % (bid_days, t.id)
				#t.bid_days = bid_days

		else:
			if t.bid_days != bid_days:
				print t.code, t.bid_days, '>', bid_days
				t.bid_days = bid_days
				_update_shots(t, bid_days)

	#trip.set_seq_length()
	Task.commit()
	
	
def __shot_set_thumbnail_from_version(projectnames=None, commit=False, events=False):
	qshot.sql.events.NO_EVENTS2 = not events
	from qshot.entities.version.version import get_latest_version

	def doBANG(s):
		versions_by_step = {}
		for v in s.versions:
			versions_by_step.setdefault(v.step, [])
			versions_by_step[v.step].append(v)
		step_versions = versions_by_step['comp']
		#for step, step_versions in versions_by_step.items():
		step_versions_data = [v.extract() for v in step_versions]
		master = get_latest_version('comp', step_versions_data)

		if master and v._thumbnail:
			s._thumbnail = master['_thumbnail']
##				for v in versions_by_step[v.step]:
##					v.version_count = len(versions_by_step[v.step])
##					v.master = v.id==master['id']
	if not projectnames:
		projects = db.execute("SELECT projectname FROM `Version` GROUP BY projectname")
		# WHERE projectname != 'pelle2' AND projectname != 'solan'
		projects = [pr['projectname'] for pr in projects]
	else:
		projects = projectnames

	for pr in projects: # pr = 'big_buck_bunny'
		shots = m.Shot.find(m.Shot.projectname==pr, joinedload=['versions'])
		y = 0
		for s in shots:
			try:
				doBANG(s)
			except Exception as err:
				print err
				print s
				print

			if y == 100:
				_commit()
				y = 0
			y += 1
	_commit()
	qshot.sql.events.NO_EVENTS2 = False
	
	
	
	
PROJECT_COMMANDS = [
		'cleanup_task_users',
		'task_set_thumbnail_asset',
		'c',
		'note_set_thumbnail',
		'note_set_links', # slow
		'update_sequence_summaries',
		'version_set_shotseqname',# fuck slow
		'set_seq_tasks',
	]
	
	
if __name__=='__main__':
		set_task_code('kutoppen')
		find_dupe_tasks()
		cleanup_task_users('olsenbanden_2017')
		task_set_thumbnail_asset('olsenbanden_2017')
		task_set_thumbnail_shot('olsenbanden_2017')
		task_set_thumbnail_shot('olsenbanden_2017')
		note_set_thumbnail('olsenbanden_2017')
		version_set_shotseqname('olsenbanden_2017')
		#version_set_shotseqname('solan3')
		#for prj in ('elias','hakkebakke'):
		#	cleanup_task_users(prj)
		#	note_set_thumbnail(projectname=prj)
		#	task_set_thumbnail_asset(prj)
		#	task_set_thumbnail_shot(prj) # slow
		#	update_sequence_summaries(prj)
		#	note_set_links('elias') # slow
		#	version_set_shotseqname(prj) # fuck slow
	
		cleanup_task_users('olsenbanden_2016') # fast
		#task_set_note_count() # slow but important
		##	#cleanup_files() # skip this	