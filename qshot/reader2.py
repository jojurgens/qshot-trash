"""
Manages communication between the qShot gui and the api.
All requests should go through here
"""

"""
SELECT Shot.id AS shot_id,
       COUNT(Asset_1.id) AS asset_count,
       Asset_1.id AS Asset_1_id,
       Asset_1.code AS Asset_1_code
FROM Shot
LEFT OUTER JOIN (x_Shot_Asset AS x_Shot_Asset_1
                 JOIN Asset AS Asset_1 ON Asset_1.id = x_Shot_Asset_1.Asset_id) ON Shot.id = x_Shot_Asset_1.Shot_id
WHERE Shot.retired != 1
  AND Shot.id IN (22003, 22002)
  AND Asset_1.type = 'char'
GROUP BY Shot.id
"""

import time
import qshot
import qshot.lib.helpers as h
import qshot.lib.qpath.pathstr as pathstr
import qshot.sql.model as m
from qshot.sql.session import SESSION
import qshot.entities.version.version as version
import qshot.config as CONFIG
from qshot.api.project import ProjectCache
import qshot.sql.helpers as sqh
NO_VALUE = qshot.NO_VALUE
FLUSH = False
if 1:
	def GET_FUCKSHIT(entity_type, project, filters,
	                 joinedload=None,
	                 step='',
	                 LOAD_ID=None,
	                 limit=CONFIG.TASK_TOTAL):
		tm = time.time()
		if filters == -1: # no_value break
			print 'Warning: load filters not set'
			'no_value break'
			filters = {}
		elif filters == NO_VALUE:
			print 'Warning: load filters not set'
			filters = {}
		filters = filters or {}

		if isinstance(project, basestring):
			projectname = project
		else:
			projectname = project['code']

		# SHOT
		if entity_type=='Shot':
			result = find_shots(project = projectname,
			                    joinedload = joinedload,
			                    step = step,
			                    **filters)
		# TAKE
		elif entity_type=='Take':
			raise Exception('NEW STYLE FUCKMONKEY')

		# VERSION
		elif entity_type=='Version':
			result = find_versions(project=projectname, **filters)

		# PROJECT
		elif entity_type=='Project':
			import qshot.entities.project.find as f
			result = f.find(filters)

		# TASK
		elif entity_type=='Task':
			if CONFIG.LOAD_SETTINGS['tasks']:
				result = find_tasks_new(filters, limit)
			else:
				result = find_tasks_old(filters)

		# ASSETFILE
		elif entity_type=='Assetfile':
			import qshot.api.gallery as api_gallery
			reload(api_gallery)
			result_api = api_gallery.find(**filters)
			return result_api

			"""
			if 'qshot-dev' in __file__:
				import qshot.api.query
				queryset = qshot.api.query.QuerySet(entity_type,
					                                project = projectname,
					                                joinedload = joinedload,
					                                **filters)
				tm = time.time()
				db_entities = queryset.query.all()
				print 'DO NEW QUERY', round(time.time()-tm, 3)
				result = [e.extract() for e in db_entities]

				for i, e in enumerate(result):
					for k, v in e.items():
						if 'path' in k and isinstance(v,basestring) and '\\' in v and not v.startswith('\\'):
							e[k] = v.replace('\\','/')

				if len(result) != len(result_api):
					if ['link_type', 'is', [u'Shot']] in filters['conditions']['conditions']:
						print 'gallery mismatch', len(result), len(result_api)
					else:
						print 'gallery NOT FUCKING SAMWE', len(result), len(result_api)

			else:
				print 'gallery same size'
			"""
		# OTHERS
		else:
			if isinstance(filters, int):
				print 'WARNING: filters is int'
				filters = {}
			if entity_type=='Scene':
				joinedload = ['tasks']

			if CONFIG.DECREPATE_OLD_FIND:
				import qshot.api.query as api_query
				queryset = api_query.QuerySet(entity_type,
				                              project = projectname,
				                              joinedload = joinedload,
				                              **filters)
			else:
				import qshot.sql._find.find_shots as OLD_FIND
				queryset = OLD_FIND.QuerySet(entity_type,
					                         project = projectname,
					                        joinedload = joinedload,
					                        **filters)
			tm = time.time()
			db_entities = queryset.query.all()
##					import qshot.sql.helpers as sqh
##					tm = time.time()
##					raw = sqh.execute(sqh.format_query(queryset.query))
##					print 'RAW QUERY  ', round(time.time()-tm, 3)

##				tm = time.time()
			result = [e.extract() for e in db_entities]
##				print 'SQA EXTRACT', round(time.time()-tm, 3)

			# temp hack here, haha
			for i, e in enumerate(result):
				for k, v in e.items():
					if 'path' in k and isinstance(v,basestring) and '\\' in v and not v.startswith('\\'):
						e[k] = v.replace('\\','/')

##			if CONFIG.DECREPATE_OLD_FIND___ensure_it_works:
##				import qshot.api.query as api_query
##				new_query = api_query.QuerySet(entity_type,
##				                               project = projectname,
##				                              joinedload = joinedload,
##				                              **filters)
##				new_result = new_query.all()
##				if new_query.query.count() != len(result):
##					raise ArithmeticError('query kuk')
##				if len(new_result) != len(result):
##					raise ArithmeticError('query kuk')
##				print 'NEW QUERY SSAME'
		return result



def get_seqnames(projectname, title=False, status=False, caller=''):
	# onl used by EntityPage.get_sequences()
	Q = m.Sequence
	fields = [Q.id, Q.code]
	if title:
		fields.append(Q.title)
	if status:
		fields.append(Q.status)
	if projectname=='solan2':
		fields.append(Q.old_name)
	return Q.find_columns(fields, [Q.projectname==projectname, Q.exclude_omit()])



def get_shots_in_sequences(sequences, versions=False, tasks=False, step='', assets='NOT IMPLEMENTED'):
	# Only used by Sequence>Rv
	# quick and ugly and hacky.

	seq_ids = [e['id'] for e in sequences]
	seqnames = [e['code'] for e in sequences]

	shots = find_shots(
	              project = sequences[0]['projectname'],
	              step = step,
	              seqnames = [e['code'] for e in sequences],
	              joinedload=['versions'])
	return shots



def add_master_version_to_shot(entities, step, inject=False):
	"""Called by find_shots"""
	if isinstance(step, basestring) and '{' in step:
		# oh what the fuck
		try:
			step = eval(step)
			step = step['code']
		except:
			if "'anim'" in step:
				step = 'anim'
			else:
				print 'qshot.reader - step what the fuck 1', step
				return {}

	if isinstance(step, dict):
		# oh what the fuck fuck
		# todo: solve this!
		if 'code' in step:
			step = step['code']
		else:
			print 'qshot.reader - step what the fuck 2', step
			return {}

	PRINT = False
	tm = time.time()
	if FLUSH:
		SESSION.flush()
	ids = [s['id'] for s in entities]

	fancyfind_args = {}
	if CONFIG.FANCY_EXECUTE_LINKED_VERSIONS:
# new way
		import qshot.api.find as api_find
		fancyfind_args['shot_id'] = ids
		if entities[0]['projectname'] != 'kongsberg_uae':
			fancyfind_args['master'] = True

		if step not in ('date','status','step'):
			fancyfind_args['step'] = step

		tm = time.time()
		fancyquery = api_find.fancyfind('Version',  **fancyfind_args)
		fancyquery.execute()
		tm_all = time.time()-tm

		tm = time.time()
		column_names = ['Version.id',
	                    'Version.shot_id',
	                    'Version.code',
	                    'Version.step',
	                    'Version.status',
	                    'Version.newest',
	                    'Version.oldest',
	                    'Version._thumbnail',
	                    'Version.missing_frameranges',
	                    'Version.size',
	                    'Version.length',
	                    'Version.filetypes']
		fancyquery = api_find.fancyfind('Version',
		                                column_names = column_names,
		                                **fancyfind_args)
		fancyquery.execute()
		tm_columns = time.time()-tm
		if CONFIG.FANCY_PRINT:
			print 'LinkedVersions all    ', round(tm_all, 3)
			print 'LinkedVersions columns', round(tm_columns, 3)
			print 'LinkedVersions diff   ', round(tm_all-tm_columns, 3)

	if not CONFIG.FANCY_EXECUTE_LINKED_VERSIONS or CONFIG.FANCY_EXECUTE_LINKED_VERSIONS_COMPARE_WITH_OLD:
# old way
		oldquery = m.Version.query(precommit=False).filter(m.Version.shot_id.in_(ids))

		if entities[0]['projectname'] != 'kongsberg_uae':
			oldquery = oldquery.filter(m.Version.master==True)

	if step not in ('date','status','step'):
			oldquery = oldquery.filter(m.Version.step==step)

	if PRINT:
		sqh.print_query(query)

	if CONFIG.FANCY_EXECUTE_LINKED_VERSIONS:
# new way
		tm = time.time()
		versions = fancyquery.execute('versions')
		tm_fancy =  time.time()-tm
	else:
# old way
		versions = oldquery.all()

	if CONFIG.FANCY_EXECUTE_LINKED_VERSIONS_COMPARE_WITH_OLD:
# assert old/new same
		tm = time.time()
		versions_old = oldquery.all()
		tm_old = time.time()-tm

		#print 'VERSIONS old/new, diff:', round(tm_old, 3), round(tm_fancy, 3),'>', round(tm_old-tm_fancy, 3)
		versions_old_dict = dict((v.id, v) for v in versions_old)
		versions_new_dict = dict((v['id'], v) for v in versions)
		assert sorted(versions_old_dict.keys()) == sorted(versions_new_dict.keys())

	# figure out which version is the latest if step==date/step
	if step in ('date','step'):#'status',
		versions_by_shot = dict((v['shot_id'], []) for v in versions)
		for v in versions:
			if v['step'] != 'sim':
				versions_by_shot[v['shot_id']].append(v)
		if step == 'date':
			versions = []
			#print [(v.code,v['newest']) for v in versions_by_shot[17359]]
			for shot_versions in versions_by_shot.values():
				shot_versions = sorted(shot_versions, key=lambda v: v['newest'])
				if shot_versions:
				versions.append(shot_versions[-1])

		elif step == 'step':
			versions = []
			from qshot.config_tasks import STEPS3
			for shot_versions in versions_by_shot.values():
				by_step = []
				for v in shot_versions:
					if v['step'] in (None,'', 'sim'):
						by_step.append((-1, v['step'], v['newest'], v))
					else:
						step = STEPS3['Shot'][v['step']]
						by_step.append((step.weight, v['step'], v['newest'], v))
				versions.append(sorted(by_step)[-1][-1])

	if not CONFIG.FANCY_EXECUTE_LINKED_VERSIONS:
	versions = [v.extract(extract_thumbnails=False) for v in versions]

##		elif step == 'status':
##			from qshot.config_tasks import STATUSES
##			for shot_versions in versions_by_shot.values():
##				by_status = []
##				for v in shot_versions:
##					if v.status in (None,''):
##						by_status.append((-1, v.status, v['newest'], v))
##					else:
##						by_status.append((STATUSES[v.status].weight, v.status, v['newest'], v))
##				by_status

	tm = time.time()
	import qshot.entities.version.summary as summary
	versions = map(summary.get_version_summary2, versions)

	versions_by_shot_id = dict((v['shot_id'],v) for v in versions)
	versions = {}
	for s in entities:
		# THIS NEEDS TESTING!!!!
		version_on_current_shot = versions_by_shot_id.get(s['id'])
		if version_on_current_shot:
		versions[s['id']] = versions_by_shot_id.get(s['id'])
		if inject:
			s['version_latest'] = versions[s['id']]
			#s['_thumbnail'] = versions[s['id']]['_thumbnail']
			if s['version_latest'] and 'thumbnail' in versions[s['id']]:
				s['thumbnail'] = versions[s['id']]['thumbnail']
			else:
				s['thumbnail'] = {}
		else:
			s['version_latest'] = None
			s['thumbnail'] = None


	if all([x is None for x in versions_by_shot_id.values()]):
		versions # bug 38721
	return versions



##def add_master_version(entity_type, shots, step, inject=False):
##	##	if isinstance(step, dict):
##	##		# oh what the fuck
##	##		# todo: solve this!
##	##		if 'code' in step:
##	##			step = step['code']
##	##		else:
##	##			print 'qshot.reader - step what the fuck'
##	##			return
##
##	PRINT = False
##	tm = time.time()
##	if FLUSH:
##		SESSION.flush()
##	ids = [s['id'] for s in shots]
##
##	entity_id_attr = m.Version.shot_id
##	if entity_type=='Take':
##		entity_id_attr = m.Version.take_id
##
##	versions = m.Version.query(precommit=False).filter(entity_id_attr.in_(ids),
##	                                                   m.Version.step==step,
##	                                                   m.Version.master==True)
####	raw = sqh.execute(sqh.format_query(versions))
####	if PRINT:
####		print 'VERSION RAW    ',round(time.time()-tm, 4)
##
##	tmq = time.time()
##	versions = versions.all()
##	tmq = round(time.time()-tmq, 4)
##	if PRINT:
##		print 'VERSION QUERY  ',tmq
##
##	tme = time.time()
##	versions = [v.extract(extract_thumbnails=False) for v in versions]
##	tme = round(time.time()-tme, 4)
##	if PRINT:
##		print 'VERSION EXTRACT',tme
##
##	tm = time.time()
##	import qshot.entities.version.summary as summary
##	versions = map(summary.get_version_summary2, versions)
##	if PRINT:
##		print 'VERSION SUMMARY', time.time()-tm
##
##	if PRINT:
##		print 'VERSION TOTAL  ', tmq+tme
##	if entity_type=='Shot':
##		versions_by_parent_id = dict((v['shot_id'],v) for v in versions)
##	else:
##		versions_by_parent_id = dict((v['take_id'],v) for v in versions)
##	versions = {}
##	for s in shots:
##		versions[s['id']] = versions_by_parent_id.get(s['id'])
##		if inject:
##			s['version_latest'] = versions[s['id']]
##
##	if FLUSH:
##		SESSION.close()
##
##	return versions


def _fetch_linked_tasks(entity_type, entity_list):
	# used by EntityGrid._load_progressively()
	if not entity_list:
		return []
	tm = time.time()
	if FLUSH:
		SESSION.flush()
	ids = [s['id'] for s in entity_list]
	link_id_column = ['asset_id','shot_id'][entity_type=='Shot']

	tm = time.time()
	# /*updated_by_str, updated_at */
	query = ('SELECT id, code, projectname, step, status, usernames, {link_id_column}, _metadata, '
	         'start_date, due_date, duration_str, duration, bid_days, _note_count '
	         'FROM `Task` '
	         'WHERE (retired != 1 OR retired IS NULL) '
	         'AND {link_id_column} IN ({ids}) ORDER BY code').format(
	                                            link_id_column = link_id_column,
	                                            ids = ','.join(map(str, ids)))
	tasks = sqh.execute(query)

	tasks_by_id = {}
	for t in tasks:
		t['entity_type'] = 'Task'
		t['hello'] = '393012'
		if t['_note_count']:
			t['note_count'] = eval(t['_note_count'])
		else:
			t['note_count'] = None

		#del(t['_note_count'])
		tasks_by_id.setdefault(t[link_id_column], [])
		tasks_by_id[t[link_id_column]].append(t)

	tasks = {}
	for e in entity_list:
		tasks[e['id']] = tasks_by_id.get(e['id'], [])

	if FLUSH:
		SESSION.close()
	return tasks

def count_notes(task_ids): # not in use
	sqh.execute('''SELECT Note.id, Note.type, Note.closed
	FROM Note
	INNER JOIN x_note_task
	ON x_note_task.Note_id=Note.id
	WHERE x_note_task.Task_id IN (%s)
		AND (Note.closed = 0 OR Note.closed IS NULL)''')


def find_versions(project=None, sequences=None, linked=None, text_search='',
                  joinedload=qshot.NO_VALUE_WHY, conditions=None, step='', uid=None):
	import qshot.api.find as api_find
	import qshot.api.version as api_version
	import qshot.entities.version.summary as summary

	if CONFIG.FANCY_VERSIONS:
	tm = time.time()
		versions_new = api_version.find(extract=True, fancy_execute=True, **locals())
		versions_new = versions_new.execute()
		tm_new = round(time.time()-tm, 3)

		versions = versions_new

		# add some shot data
		if versions:
			shot_ids = [v['shot_id'] for v in versions]
			if shot_ids:
				shot_ids = ','.join(map(str, set(shot_ids)))
				tm = time.time()
				shots_on_versions = api_find.execute_query(
					'SELECT code,id FROM Shot WHERE id IN (%s)' % shot_ids)
				print 'Shots in versions', round(time.time()-tm, 3)
				shots_on_versions = dict((sv['id'], sv) for sv in shots_on_versions)
				for v in versions:
					#if v['shot_id'] in shots_on_versions:
					v['shot'] = shots_on_versions.get(v['shot_id'])
					v['shot']['entity_type'] = 'Shot'
			else:
				for v in versions:
					v['shot'] = None

		if CONFIG.FANCY_VERSIONS_DEBUG:
			tm = time.time()
			versions_old = api_version.find(extract=True, **locals())
			tm_old = time.time()-tm
			old_dict = dict((v['id'], v)    for v in versions_old)
			new_dict = dict((v['id'], v) for v in versions_new)
			assert sorted(old_dict.keys()) == sorted(new_dict.keys())

			print 'Version page old', round(tm_old, 3)
			print 'Version page new', round(tm_new, 3), 'diff',round(tm_old-tm_new, 3)
		else:
			print 'Version page new', round(tm_new, 3)
		print '-'*90
	else:
		versions = api_version.find(extract=True, **locals())

##	tm = time.time()
##
##	# OH MY GOD WHAT THE FUCK
##	#versions = version.find(extract=True, **locals())
##	#print 'VERSION QUERY',round(time.time()-tm, 4)

	if CONFIG.IS_DEV:
		versions = map(summary.get_version_summary2, versions)
	else:
		try:
			versions = map(summary.get_version_summary2, versions)
		except:
			pass
	return versions

def find_takes(fancyfilters=None,
               text_search='', joinedload=-1):
	import qshot.scratch as scratch
	return scratch.find_takes(fancyfilters, joinedload)

# todo: why joinedload, fancyfilters NO_VALUE
def find_shots(conditions = None,
               project = None,
               sequences = None,
               linked = None,
               text_search = '',
               joinedload = qshot.NO_VALUE_WHY,
               fancyfilters = qshot.NO_VALUE_WHY,
               include_ids = None,
               **kwargs):
	tm = time.time()
	if FLUSH:
		SESSION.flush()
	import qshot.api.query as api_query
	import qshot.api.find as api_find
	if not joinedload or joinedload==qshot.NO_VALUE:
		joinedload = []

	if 'seqnames' in kwargs:
		print 'Deprecated argument: seqnames' # breakpoint
	sequences = sequences or kwargs.pop('seqnames', [])

	args = dict(conditions = conditions,
	            fancyfilters = fancyfilters,
	            include_ids = include_ids,
	            project = project,
	            sequences = sequences,
	            linked = linked,
	            text_search = text_search,
	            called_from = 'reader',
	            joinedload = joinedload)

	shots_query = None
	if CONFIG.OLD_SCHOOL or CONFIG.FANCY_FIND_SHOT__COMPARE_TO_OLD:
# old school
		query2 = api_query.QuerySet('Shot', **args)
		shots = query2.all()
		shotdata = [s.extract(extract_thumbnails=False) for s in shots]
		shotdata_old = shotdata

	elif CONFIG.FANCY_EXECUTE:
# new school
		shots_query = api_find.fancyfind('Shot', **args)
		shotdata = shots_query.execute('shots')

	if CONFIG.FANCY_FIND_SHOT__COMPARE_TO_OLD:
# new style assert that Using Query and fancyfind are the same
		shots_ff_dict   = dict((s.id,s) for s in shots_query.records)
		shots_old_query = api_query.QuerySet('Shot', **args)
		shots_old_dict  = dict((s.id,s) for s in shots_old_query.all())

		for ID in shots_ff_dict:
			if ID not in shots_old_dict:
				raise Exception('FANCY MISMATCH 1 %s %s', ID, shots_ff[ID])

		for ID in shots_old_dict:
			if ID not in shots_ff_dict:
				raise Exception('FANCY MISMATCH 2 %s %s', ID, shots_old_dict[ID])
		print 'FANCY SAME'

##	if CONFIG.FANCY_EXECUTE:
##		if not shots_query:
##			shots_query = api_find.fancyfind('Shot', **args)
##		shotdata = shots_query.execute('shots')

	tm = time.time()

	entities = []
	for data in shotdata:
		data.update({
		    'hello': 'edkw30wm',
		    'versions': 'deferred_load',
		    'version_latest': 'deferred_load',
		    'tasks': 'deferred_load',
		})
##		if data['projectname']!='kongsberg_uae': PROJECTCONFIG.status_thumbnails
		data['thumbnail'] = 'deferred'
		try:
			if sequences:
				if ('solan' not in project or project=='solan2')\
			       or sequences[0]['code']=='q349.8':
					data['_thumbnail'] = 'deferred'
			elif ('solan' not in project or project=='solan2'):
				data['_thumbnail'] = 'deferred'
		except:
			pass

		data['audio_offset_frames'] = data['audio_offset'] # do we neeed this?

		if data['cut_duration'] in (None, ''):
			data['seconds'] = ''
		else:
			data['seconds'] = h.sec2str(float(data['cut_duration']) / 24, shortname=True, decimals=1)
		entities.append(data)

	if 'versions' in joinedload:
		add_master_version_to_shot(entities,
		                           kwargs.get('step', 'date'), inject=True)

##	projectname = project
##	if isinstance(project, dict):
##		projectname = project['code']
##
##	if FLUSH:
##		SESSION.close()
##	#print '   shot query done', round(time.time()-tm, 4)
	return entities


def find_tasks_new(filters, limit=CONFIG.TASK_TOTAL):
	import qshot.api.task as api_task
	import qshot.sql.base as base

	filters = {'conditions': filters['conditions'],
	           'dates':       filters.get('dates'),
	           'text_search': filters.get('text_search')}
	query = api_task.find(caller='Main Grid.load', api_version=1, **filters)

	tm = time.time()
	if CONFIG.TASK_TOTAL:
		count = query.query.count()
##		limit = 0
##		print 'COUNT %i %s' % (count, round(time.time()-tm, 3))
##		if count > CONFIG.TASK_TOTAL:
##			limit = CONFIG.TASK_TOTAL
##		if limit:
		if limit:
			query.query = query.query.limit(limit)

	statement = query.format_query()

	import qshot.sql.helpers as sqh
	raw_result = sqh.execute(statement)
	#print 'RAW QUERY', round(time.time()-tm, 3)

	tm = time.time()

	import datetime
	from qshot import Path
	for record in raw_result:
		record['entity_type'] = 'Task'
		if not record['project_id'] or \
		   (not record['shot_id'] and not not record['shot_id']):
			# Orphan task! These are old leftovers from Shotgun
			print 'Error: Task %s has no project and/or shot/asset' % record
			continue
		else:
			projects = ProjectCache().get_project(record['project_id'])
			record['project'] = projects

		if record['link_type'] == 'Shot':
			record['linked_entity'] = {'entity_type': 'Shot', 'id': record['shot_id']}
		else:
			record['linked_entity'] = {'entity_type': 'Asset', 'id': record['asset_id']}

		for k,v in record.items():
			kk = k[1:]
			if kk == 'thumbnail':
				defer = CONFIG.LOAD_SETTINGS['task_thumbnails']['defer']
				if CONFIG.LOAD_SETTINGS['tasks']\
				   and (defer == 'all' or defer <= len(raw_result)):
					record[kk] = 'deferred'
				else:
					record[kk] = base.extract_thumbnail(v)
			else:
				if k.startswith('_'):
					if v:
						try:
							record[kk] = eval(v)
						except:
							try:
								record[kk] = v.split(',')
							except:
								record[kk] = None
					else:
						record[kk] = None
	print 'RAW extract', round(time.time()-tm, 3)

	tm = time.time()

	statement = statement.split('\nFROM ')[1]

##	if CONFIG.debug['show_request_as_tooltip']:
##		import pprint
##		self.view2().setToolTip('%s<pre>%s\n\nSELECT * FROM %s</pre>'
##		                        % (round(time.time()-tm, 3), pprint.pformat(filters), statement))

	if CONFIG.TASK_TOTAL:
		result = QueryResult({
		    'api_version': 1,
		    'query':      query,
		    'load_id':    None, #return_settings['load_id'],
		    'datatype':   'dict',
		    'records':    None,
		    'data':       raw_result,
		    'count':      len(raw_result),
		    'total_count':count,
		    'limit':      limit,
		    'offset':     0,
		    'args':       None,
		    'time':       None,
		    'start_date': None,#query_start_date,
		    'end_date':   None,#_dt.datetime.now(),
		    'statement': statement
		})
		return result
	else:
		return raw_result

from UserList import UserList
class QueryResult(UserList):
	def __init__(self, result):

		defaults = {'api_version': 1,
		            'args': None,
		            'count': None,
		            'data': None,
		            'datatype': 'dict',
		            'limit': 0,
		            'load_id': None,
		            'offset': 0,
		            'query': None,
		            'records': None,
		            'start_date': None,
		            'end_date': None,
		            'statement': '',
		            'time': None,
		            'total_count': None}
		for k,v in defaults.items():
			if k not in result:
				result[k] = v
		if not result['count'] and result['data']:
			result['count'] = len(result['data'])
			if not result['total_count']:
				result['total_count'] = result['count']

		self.__dict__ = result


def find_tasks_old(filters):
	import qshot.api.task as api_task
	filters = {
	    'conditions': filters['conditions'],
	    'dates': filters.get('dates'),
	    'text_search': filters.get('text_search')
	}
	query = api_task.find(caller='Main Grid.load',  **filters)
	result = query.extract()
	return result


if __name__=='__main__':
	p2_shots = find_shots(project='pelle2',
	                      sequences=[{'code': u'q001.0', 'id': 912, 'title': u'intro'}],
	                      joinedload=['versions'])
	rt_shots = find_shots(project='rulletrappen',
	                      sequences=[{'code': u'q001.0', 'id': 1653L, 'title': u'intro'}],
	                      joinedload=['versions'])
	print p2_shots[0]['audio'], p2_shots[0]['audio'].exists(), '\n', rt_shots[0]['audio'], rt_shots[0]['audio'].exists()
	p2_shots