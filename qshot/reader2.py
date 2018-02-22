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
import qshot
import qshot.lib.helpers as h
import qshot.lib.qpath.pathstr as pathstr
import qshot.sql.model as m
from qshot.sql.session import SESSION
import qshot.entities.version.version as version
import qshot.config as CONFIG
import qshot.config_tasks as config_tasks
import qshot.api.project as api_project
import qshot.sql.helpers as sqh
NO_VALUE = qshot.NO_VALUE
FLUSH = False
COUNT_CALLS = 0
if 1:
	def GET_FUCKSHIT(entity_type, project, filters,
	                 joinedload=None,
	                 step='',
	                 LOAD_ID=None,
	                 limit=CONFIG.TASK_TOTAL,
	                 caller = ''):
		global COUNT_CALLS
		COUNT_CALLS += 1
		if caller:
			caller = ' - '+caller
		#print "\n%s  READ%s" % (COUNT_CALLS,caller)

		tm = time.time()
		if filters == -1: # no_value break
			print 'Warning: load filters not set'
			# no_value break
			filters = {}
		elif filters == NO_VALUE:
			print 'Warning: load filters not set'
			filters = {}
		filters = filters or {}

		if isinstance(project, basestring):
			projectname = project
		else:
			projectname = project['code']

		if entity_type == 'Cut': # 2.3.7 CutPage
			import qshot.apps.conform.load_edl as load_edl
			reload(load_edl)
			return load_edl.load(project, filters)

		if entity_type == 'Playlist': # 2.3.7 CutPage
			#import qshot.api.playlist as api_playlist
			return find_playlist(filters)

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
##			else:
##				import qshot.sql._find.find_shots as OLD_FIND
##				queryset = OLD_FIND.QuerySet(entity_type,
##					                         project = projectname,
##					                        joinedload = joinedload,
##					                        **filters)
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



def get_seqnames(projectname, title=True, status=True, task_status='',
                 order_by='code', caller='', show_omit=False):
	# onl used by EntityPage.get_sequences()
	Q, T = m.Sequence, m.Task
	fields = [Q.id, Q.code]
	if title:
		fields.append(Q.title)
	if status:
		fields.append(Q.status)
	if order_by not in ('code','name','',None):
		fields.append(getattr(Q, order_by))

	if show_omit:
		seqs = Q.find_columns(fields, [Q.projectname==projectname])
	else:
		seqs = Q.find_columns(fields, [Q.projectname==projectname, Q.exclude_omit()])

	if task_status and task_status!='all':
		tasks = T.find_columns([T.sequence_id, T.status],
		                       [T.projectname==projectname,
		                        T.step==task_status,
		                        T.sequence_id != None])
		tasks = dict((t['sequence_id'],t['status']) for t in tasks)
		for q in seqs:
			q['status'] = tasks.get(q['id'])

	if order_by == 'status':
		ordered = []
		for q in seqs:
			status = config_tasks.STATUSES.get(q['status'])
			ordered.append([status.weight, q])
		seqs = [x[1] for x in sorted(ordered)]
	elif order_by not in ('code','name','',None):
		seqs = sorted(seqs, key=lambda x: x[order_by])

	#   TODO: Human sort seqs by name
	#	nicesort = h.natural_sort([x['code'] for x in self.sequences])

	for q in seqs:
		q['entity_type'] = 'Sequence'
	return seqs



if __name__=='__main__':
	get_seqnames('solan2', task_status='shoot')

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




def add_master_version_to_shot(entities, step='date', inject=False,
                               inject_thumbnail=None, execute_db=False):
	import qshot.projectpaths.version_path as version_path
	if inject_thumbnail is None:
		inject_thumbnail = inject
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
##	tm = time.time()
##	if FLUSH:
##		SESSION.flush()
	ids = [s['id'] for s in entities]


##	solan_versions = None
##	if entities[0]['projectname']=='solan2' and step!='animatic':
##		query = m.Version.query(precommit=False).filter(m.Version.shot_id.in_(ids)).all()
##		shoot_version = [v for v in query if v['step']=='shoot' and 'anim' in v.layer]
##		if shoot_version:
##			solan_versions = shoot_version
##		else:
##
##		query = m.Version.query(precommit=False).filter(m.Version.shot_id.in_(ids),
##		                                                m.Version.master==True)

##	if not solan_versions:
	query = m.Version.query(precommit=False).filter(m.Version.shot_id.in_(ids),
                                                    m.Version.master==True)

	try:
		if entities[0]['projectname']=='kongsberg_uae':
			query = m.Version.query(precommit=False).filter(m.Version.shot_id.in_(ids))
	except:
		pass

	if step in ('light','render'): # 2016-05-12
		query = query.filter(m.Version.step.in_(('light','render')))
	elif step not in ('date','status','step', '', None):
		query = query.filter(m.Version.step==step)
	else:
		query = query.filter(m.Version.step.notin_(['water','cache_anim']))

##	raw = sqh.execute(sqh.format_query(versions))
##	if PRINT:
##		print 'VERSION RAW    ',round(time.time()-tm, 4)

	if PRINT:
		sqh.print_query(query)
	tmq = time.time()

##	# goddamn refactor, fuck you
##	FUCK_YOU = True
##	if FUCK_YOU:
##		query_str = sqh.format_query(query)
##		versions = sqh.execute(query_str)
##	else:
##		versions = query.all()

	query_str = sqh.format_query(query)
	versions = sqh.execute(query_str)
	for v in versions:
		v['project'] = api_project.ProjectCache().get_project(v['project_id'])
		v['path_proxy']   = version_path.get_path(v)
		v['path_fullres'] = version_path.get_path(v, fullres=True)


	tmq = round(time.time()-tmq, 4)
	if PRINT:
		print 'VERSION QUERY  ',tmq

	# Okay, let's just refactor this bitch
##	if not FUCK_YOU:
##		tm_raw = time.time()
##		query_str = sqh.format_query(query)
##		versions_raw = sqh.execute(query_str)
##
##		if PRINT:
##			print 'VERSION RAW QUERY 1 -',round(time.time()-tm_raw, 4)
##
##		tm_piss = time.time()
##		ids = [v['id'] for v in versions]
##		if PRINT:
##			print 'VERSION RAW QUERY 2a -',round(time.time()-tm_piss, 4)
##		tm_piss = time.time()
##		for v in versions_raw:
##			if v['id'] not in ids:
##				raise Exception('raw query 1 fuck you')
##		if PRINT:
##			print 'VERSION RAW QUERY 2b -',round(time.time()-tm_piss, 4)
##
##		tm_piss = time.time()
##		ids = [v['id'] for v in versions_raw]
##		for v in versions:
##			if v['id'] not in ids:
##				raise Exception('raw query 2 fuck you')
##		if PRINT:
##			print 'VERSION RAW QUERY 3 -',round(time.time()-tm_piss, 4)
##			print 'VERSION RAW QUERY 4 -',round(time.time()-tm_raw, 4)

	if not step:
		step = 'date'

	# figure out which version is the latest if step==date/step
	if step in ('date','step'):#'status',
		versions_by_shot = dict((v['shot_id'], []) for v in versions)
		for v in versions:
			#if v['step']!='vfx': # hey, we not including vfx at all?
			versions_by_shot[v['shot_id']].append(v)
		if step == 'date':
			versions = []

			for shot_versions in versions_by_shot.values():
				shot_versions = sorted(shot_versions, key=lambda v: v['newest'])
				if shot_versions:
					versions.append(shot_versions[-1])

		elif step == 'step':
			versions = []
			from qshot.config_tasks import STEPS3
			for shot_versions in versions_by_shot.values():
				by_step = []
				# First we sort by step, then - usually - by newest frame.
				# But on Hakkebakke we can't do that, because reasons
				secondary_sort_key = 'newest'
				if v['projectname'] == 'hakkebakke':
					secondary_sort_key = 'code'
				for v in shot_versions:
					# No step, or steps we don't really want. Put them at end of
					# list, so they're only played if nothing else exists
					if v['step'] in (None,'', 'vfx'): # WHAAAAT, sim or vfx
						by_step.append((-1, v['step'], v[secondary_sort_key], v))
					else:
						if not STEPS3['Shot'].get(v['step']):
							by_step.append((666, v['step'], v[secondary_sort_key], v))
						else:
							step = STEPS3['Shot'][v['step']]
						if step in ('step', 'STEP'):
							# Sometimes versions that are added manually get this.
							# Add them first so that we can see them in gui and fix it
							by_step.append((10000, v['step'], v[secondary_sort_key], v))
						else:
							by_step.append((step.weight, v['step'], v[secondary_sort_key], v))
				try:
					versions.append(sorted(by_step)[-1][-1])
				except:
					print 'ERROR *(#*#*(EJHNDHEDHG'

##	if not FUCK_YOU:
##	versions = [v.extract(extract_thumbnails=False) for v in versions]
##	else:
	# Add Version.errors list entry
	import qshot.entities.version.model as vmodel
	for v in versions:
		v['errors'] = vmodel._extract_error_list(v)


##		elif step == 'status':
##			from qshot.config_tasks import STATUSES
##			for shot_versions in versions_by_shot.values():
##				by_status = []
##				for v in shot_versions:
##					if v.status in (None,''):
##						by_status.append((-1, v.status, v.newest, v))
##					else:
##						by_status.append((STATUSES[v.status].weight, v.status, v.newest, v))
##				by_status


	tme = time.time()
##	versions = [v.extract(extract_thumbnails=False) for v in versions]
	tme = round(time.time()-tme, 4)
	if PRINT:
		print 'VERSION EXTRACT',tme

	tm = time.time()
	import qshot.entities.version.summary as summary
	versions = map(summary.get_version_summary2, versions)
	if PRINT:
		print 'VERSION SUMMARY', time.time()-tm
		print 'VERSION TOTAL  ', tmq+tme

	versions_by_shot_id = dict((v['shot_id'],v) for v in versions)
	versions = {}
	for s in entities:
		versions[s['id']] = versions_by_shot_id.get(s['id'])
		if inject:
			s['version_latest'] = versions[s['id']]
			#s['_thumbnail'] = versions[s['id']]['_thumbnail']
			if inject_thumbnail:
				if s['version_latest'] and 'thumbnail' in versions[s['id']]:
					s['thumbnail'] = versions[s['id']]['thumbnail']
				elif s['version_latest'] and versions[s['id']].get('_thumbnail'):
					from qshot import Path
					import datetime
					try:
						versions[s['id']]['thumbnail'] = qshot._extract_thumbnail(versions[s['id']])
						s['thumbnail'] = versions[s['id']]['thumbnail']
					except:
						s['thumbnail'] = {}
				else:
					s['thumbnail'] = {}

	if FLUSH:
		SESSION.close()

	# Stupid man:
	##if all([x is None for x in versions_by_shot_id.values()]):
	##	raise Exception('bug 38721')
	return versions



def add_master_version(entity_type, shots, step, inject=False):
	##	if isinstance(step, dict):
	##		# oh what the fuck
	##		# todo: solve this!
	##		if 'code' in step:
	##			step = step['code']
	##		else:
	##			print 'qshot.reader - step what the fuck'
	##			return

	PRINT = False
	tm = time.time()
	if FLUSH:
		SESSION.flush()
	ids = [s['id'] for s in shots]

	entity_id_attr = m.Version.shot_id
	if entity_type=='Take':
		entity_id_attr = m.Version.take_id

	versions = m.Version.query(precommit=False).filter(entity_id_attr.in_(ids),
	                                                   m.Version.step==step,
	                                                   m.Version.master==True)
##	raw = sqh.execute(sqh.format_query(versions))
##	if PRINT:
##		print 'VERSION RAW    ',round(time.time()-tm, 4)

	tmq = time.time()
	versions = versions.all()
	tmq = round(time.time()-tmq, 4)
	if PRINT:
		print 'VERSION QUERY  ',tmq

	tme = time.time()
	versions = [v.extract(extract_thumbnails=False) for v in versions]
	tme = round(time.time()-tme, 4)
	if PRINT:
		print 'VERSION EXTRACT',tme

	tm = time.time()
	import qshot.entities.version.summary as summary
	versions = map(summary.get_version_summary2, versions)
	if PRINT:
		print 'VERSION SUMMARY', time.time()-tm
		print 'VERSION TOTAL  ', tmq+tme

	if entity_type=='Shot':
		versions_by_parent_id = dict((v['shot_id'],v) for v in versions)
	else:
		versions_by_parent_id = dict((v['take_id'],v) for v in versions)
	versions = {}
	for s in shots:
		versions[s['id']] = versions_by_parent_id.get(s['id'])
		if inject:
			s['version_latest'] = versions[s['id']]

	if FLUSH:
		SESSION.close()

	return versions


def _fetch_linked_tasks(entity_type, entity_list, steps='', columns='', inject=False):
	# used by EntityGrid._loadProgressively()
	if not entity_list:
		return []
	tm = time.time()
	if FLUSH:
		SESSION.flush()
	ids = [s['id'] for s in entity_list]
	link_id_column = ['asset_id','shot_id'][entity_type=='Shot']
	if steps:
		steps = 'AND step in (%s)' % ("'" + "', '".join(steps) + "'")

	tm = time.time()
	# /*updated_by_str, updated_at */
	if not columns:
		# 48471 deprecate Task.duration/duration_str
		columns = ('id, code, projectname, step, status, usernames, %s, _metadata, '
		           'start_date, due_date, duration_str, duration, bid_days, days_adjust, '
		           '_note_count, worked, remaining, status_changed, status_changed_by') % link_id_column
	query = ('SELECT {columns} '
	         'FROM `Task` '
	         'WHERE retired = 0 '
	         '{steps} '
	         'AND {link_id_column} IN ({ids}) ORDER BY code').format(
	                                            columns = columns,
	                                            link_id_column = link_id_column,
	                                            steps = steps,
	                                            ids = ','.join(map(str, ids)))
	tasks = sqh.execute(query)

	tasks_by_id = {}
	for t in tasks:
		t['entity_type'] = 'Task'
		t['hello'] = '393012'
		if t.get('_note_count'):
			t['note_count'] = eval(t['_note_count'])
		else:
			t['note_count'] = None

		tasks_by_id.setdefault(t[link_id_column], [])
		tasks_by_id[t[link_id_column]].append(t)

	tasks = {}
	for e in entity_list:
		tasks[e['id']] = tasks_by_id.get(e['id'], [])
		if inject:
			e['tasks'] = tasks[e['id']]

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
                  joinedload=qshot.NO_VALUE_WHY, conditions=None,
                  step=None, layer=None, status='', uid=None, **swallow):
	import qshot.api.version as version
	import qshot.entities.version.summary as summary
	import qshot.projectpaths.version_path as vpath

	versions = version.find(extract=True, **locals())
	for v in versions:
		new_path = vpath.get_path(v, fullres=True, splitroot=False, compatibility = True)
		v['path_2'] = new_path.replace('\\','/')

##		if result2 != result:
##			rollbar = qshot.get_rollbar()
##			data = {'id': self.ID,
##				    'old_path': result,
##				    'new_path': result2}
##			#rollbar.report_message('warning: Version path mismatch',
##			#	                   'warning',
##			#	                   payload_data = data,
##			#	                   extra_data = data)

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
	if not joinedload or joinedload==qshot.NO_VALUE:
		joinedload = []

	sequences = sequences or kwargs.pop('seqnames', [])

	args = dict(conditions = conditions,
	            fancyfilters = fancyfilters,
	            include_ids = include_ids,
	            project = project,
	            sequences = sequences,
	            linked = linked,
	            text_search = text_search,
	            joinedload = joinedload)
	query2 = api_query.QuerySet('Shot', **args)

##	tm = time.time()
##	raw = sqh.execute(query2.print_(print_=False))
##
##	print 'reader: Shot EXECUTE - %i shots in %s seconds (joinedload %s)' \
##	      % (len(raw), round(time.time()-tm, 4), joinedload)

	shots = query2.all()
##	print 'reader: Shot QUERY   - %i shots in %s seconds (joinedload %s)' \
##	      % (len(shots), round(time.time()-tm, 4), joinedload)

	tm = time.time()

	entities = []
	for e in shots:
		#data = e.extract(extract_thumbnails=not CONFIG.LOAD_SETTINGS['defer_thumbs'])
		data = e.extract(extract_thumbnails=False)
		data.update({
		    'hello': 'edkw30wm',
		    'versions': 'deferred_load',
		    'version_latest': 'deferred_load',
		    'tasks': 'deferred_load',
		    #'thumbnail': 'deferred'
		})
		if data['projectname'] not in ('kongsberg_uae','elias'):# dbconfig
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

		if 'seconds' not in data:
			# sec2str is deprecated because microseconds with leading zeroes come
			# out wrong. For example, 6.041 seconds is returned as 6.41.
			# Also, seconds are already converted by model.Shot.seconds property,
			# so in Qshot 2 it will already have been set. Needs to be implemented in 3.0
			if data['cut_duration'] in (None, ''):
				data['seconds'] = ''
			else:
				data['seconds'] = h.seconds_to_string(float(data['cut_duration']) / 24)
		entities.append(data)

	if 'versions' in joinedload:
		versions = add_master_version_to_shot(entities,
		                                       kwargs.get('step', 'date'), inject=True)

	projectname = project
	if isinstance(project, dict):
		projectname = project['code']

	if FLUSH:
		SESSION.close()
	#print '   shot query done', round(time.time()-tm, 4)
	return entities


def find_tasks_new(filters, limit=CONFIG.TASK_TOTAL):
	"""Used by task page"""
	import qshot.api.task as api_task
	import qshot.sql.base as base

	"""filters contains way too much, so recreate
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

	filters = {'conditions':  filters.get('conditions'),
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
					record[kk] = qshot._extract_thumbnail(v)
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


_SEQ_ASSET_QUERY = """
SELECT Asset_1.id AS "Asset.id",
       Asset_1.code AS "Asset.code",
       Asset_1.shortname AS "Asset.shortname",
       Asset_1.type AS "Asset.type",
       Sequence.id AS "Sequence.id"
FROM Sequence
LEFT OUTER JOIN (`x_sequence_asset` AS x_Seq_Asset_1
                 INNER JOIN Asset AS Asset_1 ON Asset_1.id = x_Seq_Asset_1.Asset_id)
	            ON Sequence.id = x_Seq_Asset_1.Sequence_id
WHERE Sequence.retired = 0
  AND Asset_1.retired = 0
  AND Sequence.id IN  (%s)
ORDER BY Asset_1.type, Asset_1.code"""
# Related query made by `query_custom.filter_shots_by_assets()`:
##	SELECT Sequence.id, Sequence.code FROM Sequence
##	    INNER JOIN x_Sequence_Asset AS x_Sequence_Asset_1 ON Sequence.id = x_Sequence_Asset_1.Sequence_id
##	    INNER JOIN Asset ON Asset.id = x_Sequence_Asset_1.Asset_id
##	 WHERE Sequence.retired = 0
##	    AND Sequence.project_id=999
##	    AND `Asset`.id = 7496
##	 GROUP BY Sequence.id ORDER BY Sequence.code


_SHOT_ASSET_QUERY = """
SELECT Asset_1.id AS "Asset.id",
       Asset_1.code AS "Asset.code",
       Asset_1.shortname AS "Asset.shortname",
       Asset_1.type AS "Asset.type",
       Shot.id AS "Shot.id"
FROM Shot
LEFT OUTER JOIN (x_Shot_Asset AS x_Shot_Asset_1
                 INNER JOIN Asset AS Asset_1 ON Asset_1.id = x_Shot_Asset_1.Asset_id)
	        ON Shot.id = x_Shot_Asset_1.Shot_id
WHERE Shot.retired = 0
  AND Asset_1.retired = 0
  AND Shot.id IN (%s)
  ORDER BY Asset_1.type, Asset_1.code"""
# Similar query made by query_custom.filter_shots_by_assets():


def _shot_asset_entry(ass):
	return {
	    'entity_type': 'Asset',
	    'hello': 'e32-w3039',
	    'id': ass['Asset.id'],
	    'code': ass['Asset.code'],
	    'shortname': ass['Asset.shortname'],
	    'type': ass['Asset.type']}

def shot_fetch_assets(shots, callback):
	tm = time.time()
	if shots[0]['projectname'] in ('elias','kutoppen','knutsen'): #dbconfig
		ids = ','.join([str(x['sequence_id']) for x in shots])
		querystr =  _SEQ_ASSET_QUERY % ids
	else:
		ids = ','.join([str(x['id']) for x in shots])
		querystr =  _SHOT_ASSET_QUERY % ids

	result = sqh.execute(querystr)#, inject={'entitytype': 'Asset'})

	assets = {}
	if shots[0]['projectname'] in ('elias','kutoppen','knutsen'): #dbconfig
		assets_by_seq_id = {}
		for ass in result:
			assets_by_seq_id.setdefault(ass['Sequence.id'], [])
			assets_by_seq_id[ass['Sequence.id']].append(ass)

		for s in shots:
			if s['sequence_id'] in assets_by_seq_id:
				assets.setdefault(s['id'], [])
				for ass in assets_by_seq_id[s['sequence_id']]:
					assets[s['id']].append(_shot_asset_entry(ass))
	else:
		for x in result:
			assets.setdefault(x['Shot.id'], [])
			assets[x['Shot.id']].append({
				               'entity_type': 'Asset',
				               'hello': 'w30ejke309',
				               'id': x['Asset.id'],
				               'code': x['Asset.code'],
				               'shortname': x['Asset.shortname'],
				               'type': x['Asset.type']})
	#print './----/-/-/-/-   Shot>Asset threaded query', round(time.time()-tm, 3)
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

	query_result = sqh.execute(query)#, inject={'entitytype': 'Asset'})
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
