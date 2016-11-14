"""
Manages communication between the Qshot gui and the api.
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
WHERE Shot.retired = 0
  AND Shot.id IN (22003, 22002)
  AND Asset_1.type = 'char'
GROUP BY Shot.id

# fetch assets on shots:
SELECT Asset_1.id AS "Asset.id",
       Asset_1.code AS "Asset.code",
       Asset_1.type AS "Asset.type",
       Shot.id AS "Shot.id",
       Shot.code AS "Shot.code"
FROM Shot
LEFT OUTER JOIN (x_Shot_Asset AS x_Shot_Asset_1
                 INNER JOIN Asset AS Asset_1
                 ON Asset_1.id = x_Shot_Asset_1.Asset_id)
	 ON Shot.id = x_Shot_Asset_1.Shot_id
WHERE Shot.retired = 0
  AND Asset_1.retired = 0
  AND Shot.id IN (22506, 22507, 22508, 22509, 24449, 22511, 22512, 22513, 22514, 22515, 24462, 22516, 22517, 22518, 22519, 22520, 22521, 22522, 22523, 22524, 22525, 22526, 22527, 22528, 22529, 22530, 22531, 22532, 22533, 22534, 22535, 22536, 22537, 22538, 22539, 23785, 23786, 22544, 22545, 22546, 22547, 22548, 22549, 22550, 22551, 22552, 22553, 22554, 22555, 22556, 22557, 22558, 24444, 22559, 22560, 22561, 22562)


"""
import time
import datetime as dt

import qshot
import qshot.config as CONFIG
import qshot.api as api
import qshot.api.db as db
import qshot.sql.model as m
import qshot.config_tasks as cnft
import qshot.reader_new as read3

import qshot.loggers as loggers
PRTIME= loggers.print_timing

NO_VALUE = qshot.NO_VALUE
COUNT_CALLS = 0
if 1:
	def GET_FUCKSHIT(entity_type, project, filters,
	                 step = '',
	                 LOAD_ID = None,
	                 limit = None,
	                 caller = '',
	                 query_name = '',
	                 load_secret = '',
	                 reader_call_balooba  =  '',
	                 loadObject=None):
		global COUNT_CALLS
		COUNT_CALLS += 1
		if reader_call_balooba:
			reader_call_balooba = ' - '+reader_call_balooba
		if CONFIG.debug['print_query_timing']:
			print "\n%s calls to read%s" % (COUNT_CALLS,reader_call_balooba)

		if not load_secret:
			print "WARNING reader2 load_secret"

		caller += 'reader.GET_FUCKSHIT > '

		if entity_type == 'Config':
			return get_dbconfig(filters, loadObject)

		if filters == -1: # no_value break
			print 'Warning: load filters not set'
			# no_value break
			filters = {}
		elif filters == NO_VALUE:
			print 'Warning: load filters not set'
			filters = {}
		filters = filters or {}

		if project == 'Qvisten': # hack
			project = 'All'

		if isinstance(project, basestring):
			projectname = project
		else:
			projectname = project['code']

		# CUT
		if entity_type == 'Cut':
			raise qshot.ArgumentError('Cut')

		# PLAYLIST
		if entity_type == 'Playlist':
			return find_playlist(filters)

		# SHOT
		if entity_type=='Shot':
			result = read3.find_shots(project = projectname,
			                          caller = caller,
			                          query_name = query_name,
			                          **filters)
		# SEQUENCE
		elif entity_type=='Sequence':
			result = api.find('Sequence', filters,
			                  projectname=projectname,
			                  query_name=query_name)
			result.execute(True, caller)

		# TAKE
		elif entity_type=='Take':
			raise Exception('NEW STYLE FUCKMONKEY')

		# VERSION
		elif entity_type=='Version':
			# 2015-12-28 - pray that we dont need projectname, cause Task page
			# doesn't have it - project=projectname,
			result = read3.READ_find_versions(query_name=query_name, **filters)

		# PROJECT
		elif entity_type=='Project':
			import qshot.entities.project.find as project_find
			result = project_find.find(filters, query_name=query_name)

		# TASK
		elif entity_type=='Task':
			result = read3.find_tasks(filters, limit=limit, query_name=query_name)

		# ASSETFILE
		elif entity_type==qshot.ASSETFILE:
			result = api.gallery.find(query_name=query_name,
			                          **filters)#query_name = 'GET_FUCKSHIT Gallery',

##		# MOVIE
##		elif entity_type=='Movie':
##			result = api.find('Movie', filters,
##			                  query_name=query_name)

		# OTHERS
		else:
			if entity_type not in ('Asset','Movie','Computer','User'):
				raise Exception('yeah okay') # just checkin'
			for k in ['custom_search_filter', ]:
				filters.pop(k, None)
			if not filters and not projectname:
				raise qshot.FilterError('This would have been a biiiiig query. Try some filters!')
			result = api.find(entity_type, filters,
			                  project = projectname,
			                  query_name=query_name)

		return result
##		# OTHERS
##		else:
##			if isinstance(filters, int):
##				raise TypeError('filters is int')
##			queryset = api.query.Qu erySet(entity_type,
##			                              query_name=query_name,
##			                              project = projectname,
##		                                  **filters)
##
##			records = queryset.query.all()
##			result = [e.extract() for e in records]
##
##			# temp hack here, haha
##			for i, e in enumerate(result):
##				for k, v in e.items():
##					if 'path' in k and isinstance(v,basestring) \
##					   and '\\' in v and not v.startswith('\\'):
##						e[k] = v.replace('\\','/')
##		return result

def get_dbconfig(filters, loadObject):
	query = 'SELECT * FROM Config WHERE retired=0'
	predicates = []
	if filters and filters.get('text'):
		if filters['column']:
			predicates.append("%s LIKE '%%%s%%'" % (filters['column'], filters['text']))
		else:
			for k in ('projectname','category','code','description','value'):
				predicates.append("%s LIKE '%%%s%%'" % (k, filters['text']))
			#query += ' OR '.join(predicates)
	if predicates:
		query += ' AND ' +  ' OR '.join(predicates)

	data = db.execute(query)
	for d in data:
		d['entity_type'] = 'Config'
	if loadObject:
		loadObject.did_query_ding_dong('reader2.GET_FUCKSHIT config',
		                               query=query, data=data)
	return data

def get_seqnames(project, title=True, status=True, task_status='',
                 order_by='code', caller='', show_omit=False):
	# onl used by EntityPage.get_sequences()
	#query = "SELECT id, code, title, status, FROM Sequence WHERE projectname=='%s' "
	if isinstance(project, basestring):
		project = api.resolve(project)
	projectname = project['code']

	Q, T = m.Sequence, m.Task
	fields = [Q.id, Q.code]
	if title:
		fields.append(Q.title)
	if status:
		fields.append(Q.status)
	if projectname=='solan2':
		fields.append(Q.old_name)

	if show_omit:
		seq_query = Q.find_columns(fields,
	                       [Q.projectname==projectname, Q.exclude_omit()],
	                       return_query=True)
	else:
		seq_query = Q.find_columns(fields,
	                       [Q.projectname==projectname],
	                       return_query=True)
	connection = db.ConnectionWrapper(auto_close=False)
	seqs = connection.execute(seq_query,
	                          query_name = 'q::reader.get_seqnames')

	if task_status and task_status!='all':
		task_query = T.find_columns([T.sequence_id, T.status],
		                            [T.projectname==projectname,
		                             T.step==task_status,
		                             T.sequence_id != None],
		                            return_query=True)

		tasks = connection.execute(task_query,
		                           caller = caller,
		                           query_name = 'q::reader.get_seqnames (task_query)')
		tasks = dict((t['sequence_id'],t['status']) for t in tasks)
		for q in seqs:
			q['status'] = tasks.get(q['id'])
	connection.close()

	if order_by == 'status':
		ordered = []
		for q in seqs:
			status = cnft.STATUSES.get(q['status'])
			ordered.append([status.weight, q])
		seqs = [x[1] for x in sorted(ordered)]
	for q in seqs:
		q['entity_type'] = 'Sequence'
		q['project'] = project
	return seqs

if __name__=='__main__':
	get_seqnames('hakkebakke', task_status = 'ip')

# unittest 78393
# Called by _TaskMixin.fetch_tasks
def _fetch_linked_tasks(link_type,
                        entity_list,
                        step = None,
                        status = None,
                        user = None,
                        inject = False,
                        columns = None,
                        caller = '',
                        prnt = False,
                        _return_locals = False):
	# used by EntityGrid._load_progressively()
	tm = time.time()
	if not entity_list:
		return {}
	if caller not in ('_TaskMixin.fetch_tasks',
	                  'Grid._loadProgressively',
	                  'conform.load_edl._load_tasks',
	                  '_loadProgressively (instaLoadTasks)'):
		caller # breakpoint 2015-04-27

	# hopefully works w api 2: dont fail on nonezero
	if entity_list\
	   and (isinstance(entity_list[0], dict)\
	        or 'Entity' in unicode(entity_list[0])):
		ids = [x['id'] for x in entity_list]
	elif isinstance(entity_list[0], (int,long)):
		ids = entity_list
	else:
		raise TypeError('entity_list must be dict, EntityList, list of entities or ids')

	if not ids:
		if inject:
			for e in entity_list:
				e['tasks'] = []
		return {}

	link_id_column = '%s_id' % link_type.lower()

	if columns=='all':
		columns = '*'
	elif isinstance(columns, (list,tuple)) and columns:
		columns = ','.join(columns)
	elif not columns:
		columns = ('id, code, step, status, usernames, %s, remaining, status_changed, '
		           '_note_count, bid_days, projectname ') % link_id_column

	if step is not None:
		if isinstance(step, (list,tuple)):
			step = 'AND step in (%s)' % ("'" + "', '".join(step) + "'")
		else:
			step = "AND step = '%s'" % step
	else:
		step = ''

	if status is not None:
		if isinstance(status, (list,tuple)):
			status = 'AND status in (%s)' % ("'" + "', '".join(status) + "'")
		else:
			status = "AND status = '%s'" % status
	else:
		status = ''

	query = ('SELECT {columns} '
	         '\n FROM `Task`'
	         '\n WHERE retired = 0'
	         '\n {step}'
	         '\n {status}'
	         '\n AND {link_id_column} IN ({ids}) ORDER BY code').format(
	             columns = columns,
	             step = step,
	             status = status,
	             link_id_column = link_id_column,
	             ids = ','.join(map(str, ids)))
	query = query.replace('\n \n','\n')
	tm = time.time()
	tasks = db.execute(query,
	                   query_name = 'q::reader._fetch_linked_tasks #348239')
	if prnt:
		print '* Linked tasks query', round(time.time()-tm, 3)

	tasks_by_entity = {}
	entity_list = dict((x['id'],x) for x in entity_list)
	for t in tasks:
		parent_entity = entity_list[t[link_id_column]]
		if '_note_count' in t:
			note_count = (eval(t['_note_count'])
			              if t['_note_count'] else None)
		else:
			note_count = None

		t.update({
		    'entity_type': 'Task',
		    'hello':       '393012',
		    'note_count':   note_count,
		    'projectname':  parent_entity['projectname'],
		    'project':      parent_entity['project'],
		    'link_type':    link_type,
		    link_type.lower()+'name': parent_entity['code'], # shotname, seqname, assetname etc
		    '------891st34---'+link_type.lower(): parent_entity # shot, sequence, asset, etc
		})
		tasks_by_entity.setdefault(parent_entity['id'], [])
		tasks_by_entity[parent_entity['id']].append(t)

		if inject:
			parent_entity['tasks'] = tasks_by_entity.get(parent_entity['id'], [])

	for id in entity_list.keys():
		if id not in tasks_by_entity:
			tasks_by_entity[id] = []

	result = {'data':     tasks,
	          'tasks_by_entity': tasks_by_entity,
	          'columns':  columns,
	          'querystr': query,
	          'timing':   time.time()-tm,
	          'date':     dt.datetime.now(),
	          'count':    len(tasks),
	          'hello':    '093kspuja'

		}
	return result



##		if t.get('_note_count'):
##			t['note_count'] = eval(t['_note_count'])
##		else:
##			t['note_count'] = None
##
##		tasks_by_entity.setdefault(t[link_id_column], [])
##		tasks_by_entity[t[link_id_column]].append(t)

##	tasks = {}
##	for e in entity_list:
##		tasks[e['id']] = tasks_by_entity.get(e['id'], [])
##		for t in tasks[e['id']]:
##			t.update({
##			    'projectname': e['projectname'],
##			    'project_id': e['project_id'],
##			    'project': e['project'],
##			    'link_type': entity_type,
##			    entity_type.lower()+'name': e['code'],
##			    entity_type.lower(): e
##			})
##		if inject:
##			e['tasks'] = tasks_by_entity.get(e['id'], [])

def _fetch_more_taskdata(task_id):
	query = ('SELECT code, _metadata, '
	         'start_date, due_date, duration_str, duration, worked, remaining '
	         'FROM `Task` WHERE id = %i ' % task_id)
	return db.execute(query)[0]




def count_notes(task_ids): # not in use
	db.execute('''
	SELECT Note.id, Note.type, Note.closed
	    FROM Note
	    INNER JOIN x_note_task
	    ON x_note_task.Note_id=Note.id
	    WHERE x_note_task.Task_id IN (%s)
	        AND (Note.closed = 0 OR Note.closed IS NULL)''')


##def find_takes(fancyfilters=None, text_search=''):
##	import qshot.scratch as scratch
##	return scratch.find_takes(fancyfilters)

"""

from 2.5.4 - move where it belongs
filters contains way too much, so recreate
	{'asset_only': False,
	 'asset_steps': [],
	 'conditions': {'conditions': [['projectname', 'is', [u'odd']],
								   ['status', 'is', ['rev']],
								   ['link_type', 'is', ['Asset', 'Shot']],
								   ['step',
									'is_not',
									['breakdown', 'shoot', 'xsheet']]],
					'operator': 'and'},
	 'dates': {},
	 'default_projects': False,
	 'my_tasks': False,
	 'project': [u'odd'],
	 'shot_only': False,
	 'shot_steps': [],
	 'status': ['rev'],
	 'step_asset': [],
	 'step_shot': [],
	 'text_search': u'',
	 'users': [],
	 'work_only': True}
"""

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


def find_playlist(filters):
	#print 'FITTEFJERT'
	if not filters:
		return []
	entries = m.Playlistentry.find(
	    m.Playlistentry.playlist_id==filters['HACK-playlist_id'],
	    joinedload=['shot','version'])
	for i, ent in enumerate(entries):
		ent = ent.extract()
		ent['shot'] = ent['shot'].extract()
		ent['version'] = ent['version'].extract()
		ent['_thumbnail'] = ent['version']['_thumbnail']
		entries[i] = ent

	return entries



def shot_fetch_assets(shots, callback):
	shot_ids = ','.join([str(x['id']) for x in shots])
	tm = time.time()
##	query = """
##SELECT Asset_1.id AS "Asset.id",
##       Asset_1.code AS "Asset.code",
##       Asset_1.type AS "Asset.type",
##       Shot.id AS "Shot.id",
##       Shot.code AS "Shot.code"
##FROM Shot
##LEFT OUTER JOIN (x_Shot_Asset AS x_Shot_Asset_1
##                 INNER JOIN Asset AS Asset_1
##                     ON Asset_1.id = x_Shot_Asset_1.Asset_id)
##	        ON Shot.id = x_Shot_Asset_1.Shot_id
##WHERE Shot.retired = 0
##  AND Asset_1.retired = 0
##  AND Shot.id IN (%s) """ % shot_ids

	query = """
SELECT Asset_1.id AS "Asset.id",
       Asset_1.code AS "Asset.code",
       Asset_1.shortname AS "Asset.shortname",
       Asset_1.type AS "Asset.type",
       Shot.id AS "Shot.id"
FROM Shot
LEFT OUTER JOIN (x_Shot_Asset AS x_Shot_Asset_1
                 INNER JOIN Asset AS Asset_1

                     ON Asset_1.id = x_Shot_Asset_1.Asset_id)
	        ON Shot.id = x_Shot_Asset_1.Shot_id
WHERE Shot.retired = 0
  AND Asset_1.retired = 0
  AND Shot.id IN (%s)
  ORDER BY Asset_1.type, Asset_1.code""" % shot_ids

	result = db.execute(query)#, inject={'entitytype': 'Asset'})

	assets = {}
	for x in result:
		assets.setdefault(x['Shot.id'], [])
		assets[x['Shot.id']].append({
		                   'entity_type': 'Asset',
		                   'hello': 'w30ejke309',
		                   'id': x['Asset.id'],
		                   'code': x['Asset.code'],
		                   'shortname': x['Asset.shortname'],
		                   'type': x['Asset.type']})
	print './----/-/-/-/-   Shot>Asset threaded query', round(time.time()-tm, 3)

	callback(assets)



def asset_fetch_shotcount(projectname, assets, callback):
	ids = ','.join([str(x['id']) for x in assets])
	tm = time.time()
	if projectname in ('knutsen','elias'): # dbconfig
		query = """
		SELECT x_Sequence_Asset.Asset_id, COUNT(Sequence.id) AS shot_count,
		       Sequence.code AS seqname, Sequence.cut_duration
		 FROM Sequence, x_Sequence_Asset
		WHERE x_Sequence_Asset.Asset_id IN (%s)
		AND Sequence.id = x_Sequence_Asset.Sequence_id
		GROUP BY x_Sequence_Asset.Asset_id, Sequence.code""" % ids
	else:
		query = """
		SELECT x_Shot_Asset.Asset_id,
		Shot.seqname AS seqname, Shot.cut_duration
		 FROM Shot, x_Shot_Asset
		WHERE x_Shot_Asset.Asset_id IN (%s)
		AND Shot.id = x_Shot_Asset.Shot_id
		GROUP BY x_Shot_Asset.Asset_id, Shot.id""" % ids

	query_result = db.execute(query)#, inject={'entitytype': 'Asset'})
	#shotcounts = dict((x['Asset_id'],0) for x in query_result)
	#result = dict((ass['id'],{'shot_count':0}) for ass in assets)
	result = {'shot_count': dict((ass['id'],0) for ass in assets),
	          'frames':     dict((ass['id'],0) for ass in assets),}

	for row in query_result:
		id = row['Asset_id']
		result['shot_count'][id] += 1
		#print result['frames'][id], '+', row['cut_duration'],'=',result['frames'][id] + row['cut_duration']
		result['frames'][id]     += row['cut_duration']

		if projectname not in ('knutsen','elias'):
			result.setdefault(row['seqname'], {})
			result[row['seqname']].setdefault(id, 0)
			result[row['seqname']][id] += 1

	result['text'] = {}
	typ = 'seq' if projectname in ('elias','knutsen') else 'shot'
	for id, shotcount in result['shot_count'].items():
		if result['frames'][id] > 3600:
			length = '{0:.1f} min'.format((float(result['frames'][id]) / 24) / 60)
		else:
			length = '{0:01d} sec'.format(result['frames'][id] / 24)

		result['text'][id] = '%i %s%s\n%s' % (shotcount, typ,
		                                      '' if shotcount==1 else 's',
		                                      length)

	result['shot_count_data'] = result['shot_count']
	result['shot_count'] = result['text']

	print './----/-/-/-/-   Asset>shotcount threaded query', round(time.time()-tm, 3)

	callback(result)


# gives wrong shit on shots; smaller query
##def asset_fetch_shotcount(projectname, assets, callback):
##	ids = ','.join([str(x['id']) for x in assets])
##	tm = time.time()
##	if projectname in ('knutsen','elias'): # dbconfig
##		query = """
##		SELECT x_Sequence_Asset.Asset_id, COUNT(Sequence.id) AS shot_count,
##		       Sequence.code AS seqname, Sequence.cut_duration
##		 FROM Sequence, x_Sequence_Asset
##		WHERE x_Sequence_Asset.Asset_id IN (%s)
##		AND Sequence.id = x_Sequence_Asset.Sequence_id
##		GROUP BY x_Sequence_Asset.Asset_id, Sequence.code""" % ids
##	else:
##		query = """
##		SELECT x_Shot_Asset.Asset_id, COUNT(Shot.id) AS shot_count,
##		Shot.seqname AS seqname, Shot.cut_duration
##		 FROM Shot, x_Shot_Asset
##		WHERE x_Shot_Asset.Asset_id IN (%s)
##		AND Shot.id = x_Shot_Asset.Shot_id
##		GROUP BY x_Shot_Asset.Asset_id, Shot.id""" % ids
##
##	query_result = sqh.execute(query)#, inject={'entitytype': 'Asset'})
##	#shotcounts = dict((x['Asset_id'],0) for x in query_result)
##	#result = dict((ass['id'],{'shot_count':0}) for ass in assets)
##	result = {'shot_count': dict((ass['id'],0) for ass in assets),
##	          'frames':     dict((ass['id'],0) for ass in assets),}
##
##	for row in query_result:
##		id = row['Asset_id']
##		result['shot_count'][id] += row['shot_count']
##		print result['frames'][id], '+', row['cut_duration'],'=',result['frames'][id] += row['cut_duration']
##		result['frames'][id]     += row['cut_duration']
##
##		if projectname not in ('knutsen','elias'):
##			result.setdefault(row['seqname'], {})
##			result[row['seqname']].setdefault(id, 0)
##			result[row['seqname']][id] += 1
##
##	result['text'] = {}
##	typ = 'seq' if projectname in ('elias','knutsen') else 'shot'
##	for id, shotcount in result['shot_count'].items():
##		if result['frames'][id] > 3600:
##			length = '{0:.1f} min'.format((float(result['frames'][id]) / 24) / 60)
##		else:
##			length = '{0:01d} sec'.format(result['frames'][id] / 24)
##
##		result['text'][id] = '%i %s%s\n%s' % (shotcount, typ,
##		                                      's' if shotcount==1 else '',
##		                                      length)
##
##	result['shot_count_data'] = result['shot_count']
##	result['shot_count'] = result['text']
##
##	print './----/-/-/-/-   Asset>shotcount threaded query', round(time.time()-tm, 3)
##
##	callback(result)
		



def load_takes(self, projectname, filters, step, load_id):
	tm = time.time()
	import qshot.api.find as api
	SHIT = {}
	if isinstance(filters, dict) and 'fancyfilters' in filters:
		# hmm, ShotDetails fancyfilters are wrongly formatted
		filters['fancyfilters'].append(['status','is_not', 'planned'])
	if QCONFIG.debug['reload_take_find']:
		reload(api)

##	result_takes = api.find('Take', filters,
##	                        load_id = load_id,
##	                        return_new = True)

	result_takes = api.fancyfind('Take', filters, load_id = load_id)

	for take in result_takes.data:
		#for s in t['shots']:
		take['_thumbnail'] = 'deferred'
		#take['version_latest'] = 'deferred_load'
		if take.get('shots'):
			shoot_task = [t for t in take['shots'][0]['tasks'] \
						  if t['step'] == 'shoot']
			if shoot_task:
				take['Shoot Status'] = shoot_task[0]['status']
				for k in ('id seqname title tagstr '
						  'shoot_week location cut_duration '
						  'sm_camera sm_moco sm_mattepaint sm_vfx '
						  'vfx_chromakey vfx_mattepainting vfx_setextension '
						  'vfx_rigremoval vfx_tracking vfx_cg vfx_roto '
						  'vfx_prep vfx_comp').split(' '):
					if k in take['shots'][0]:
						take['Shot>'+k] = take['shots'][0][k]

	__tm_load_shot = time.time()
	self._afterLoad(result_takes.data,
		                 emit_selection_changed=False,
		                 caller='TATATATTATATA.load_takes')
	__tm_load_shot = time.time()-tm

	from qshot.sql.model import Version
	columns = ['Version.id', 'Version.code', 'Version.projectname', 'Version.project_id',
		       'Version.step', 'Version.status', 'Version.newest', 'Version.take_id',
		       'Version.oldest', 'Version.days', 'Version.path_base', 'Version._thumbnail',
		       'Version.missing_frameranges', 'Version.size', 'Version.length']

	# todo 2.4 - fetching both shoot and denoise here
	result_versions = api.fancyfind('Version',
		                            fancyfilters = [['take_id', 'is',  [x['id'] for x in result_takes.data]],
	                                                ['step', 'is', ['shoot','denoise']]],
		                            load_id = load_id,
		                            column_names = columns)

	versions = {}
	for v in result_versions.data:
		versions.setdefault(v['take_id'], [])
		versions[v['take_id']].append(v)
	for take_id, take_versions in versions.items():
		take_versions = sorted(take_versions, key=lambda x: x['newest'])
		versions[take_id] = take_versions[-1]

	self.inject_column('version_latest', versions, load_id=load_id)

	# inject version thumbnails
	__tm_inject = time.time()
	thumbnails = []
	for take_id, v in versions.items():
		if v and v['_thumbnail']:
			thumbnails.append([take_id, 'thumbnail', v['_thumbnail']])
	self.inject2(thumbnails, load_id=load_id)
	__tm_inject = time.time()-__tm_inject

##	__tm_processEvents = time.time()
##	QtGui.QApplication.processEvents()
##	__tm_processEvents = time.time()-__tm_processEvents


##	SHIT = {
##	    'query take':      round(result_takes._timing['execute'],3),
##	    'query_versions':  round(result_versions._timing['execute'],3),
		#'count versions':  result_versions['count'],
		#'count takes':     result_takes['count'],
##	    'load_grid':       round(__tm_load_shot,3),
##	    'inject_versions': round(__tm_inject,3),
##	}


##	# get versions
##	result_versions_old = api.find('Version',
##	                           fancyfilters = ['take_id', 'is',  [x['id'] for x in data]],
##	                           load_id = load_id,
##	                           order_by='newest',
##	                           return_new = True)
##	SHIT['query_versions_old'] = round(result_versions_old['time'],3)
##	print '\n',load_id
##	for k in sorted(SHIT.keys()):
##		print k.ljust(20,'.')+str(SHIT[k])