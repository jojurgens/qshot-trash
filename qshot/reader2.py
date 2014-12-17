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
import qshot.api.project as api_project
import qshot.sql.helpers as sqh

if CONFIG.OLD_SCHOOL:
	import qshot.reader_old as shotreader
else:
	import qshot.reader_new as shotreader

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
				import qshot.a pi.query
				queryset = qshot.a pi.query.QuerySet(entity_type,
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

			if CONFIG.DEPRECATE_OLD_FIND:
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

##			if CONFIG.DEPRECATE_OLD_FIND___ensure_it_works:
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


def add_master_version_to_shot(entities, step='date', inject=False, inject_thumbnail=None):
	if inject_thumbnail is None:
		inject_thumbnail = inject
			# NEED TO FIX THIS FROM 2.4
			if inject_thumbnail:
				if s['version_latest'] and 'thumbnail' in versions[s['id']]:
					s['thumbnail'] = versions[s['id']]['thumbnail']
				else:
					s['thumbnail'] = {}
	return shotreader.add_master_version_to_shot(entities, step, inject)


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
	         'start_date, due_date, duration_str, duration, bid_days, _note_count, worked, remaining '
	         'FROM `Task` '
	         'WHERE retired = 0 '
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

		tasks_by_id.setdefault(t[link_id_column], [])
		tasks_by_id[t[link_id_column]].append(t)

	tasks = {}
	for e in entity_list:
		tasks[e['id']] = tasks_by_id.get(e['id'], [])

	if FLUSH:
		SESSION.close()
	return tasks


def count_notes(task_ids): # not in use
	sqh.execute('''
	SELECT Note.id, Note.type, Note.closed
	    FROM Note
	    INNER JOIN x_note_task
	    ON x_note_task.Note_id=Note.id
	    WHERE x_note_task.Task_id IN (%s)
	        AND (Note.closed = 0 OR Note.closed IS NULL)''')


def find_versions(project=None, sequences=None, linked=None, text_search='',
                  joinedload=qshot.NO_VALUE_WHY, conditions=None, step='', uid=None):
	return shotreader.find_versions(**locals())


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
	kwargs.update(locals())
	kwargs.pop('kwargs')
	return shotreader.find_shots(**kwargs)


def find_tasks_new(filters, limit=CONFIG.TASK_TOTAL):
	"""Used by task page"""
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
			projects = api_project.ProjectCache().get_project(record['project_id'])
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