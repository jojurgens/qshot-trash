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

def add_master_version_to_shot(entities, step, inject=False):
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

	if step not in ('date','status','step'):
		query = query.filter(m.Version.step==step)
##	raw = sqh.execute(sqh.format_query(versions))
##	if PRINT:
##		print 'VERSION RAW    ',round(time.time()-tm, 4)

	if PRINT:
		sqh.print_query(query)
	tmq = time.time()
	versions = query.all()
	tmq = round(time.time()-tmq, 4)
	if PRINT:
		print 'VERSION QUERY  ',tmq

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
				for v in shot_versions:
					# no step, or steps we dont really want. Put them at end of list, so they're
					# only played if nothing else exists
					if v['step'] in (None,'', 'vfx'): # WHAAAAT, sim or vfx
						by_step.append((-1, v['step'], v['newest'], v))
					else:
						if not STEPS3['Shot'].get(v['step']):
							by_step.append((666, v['step'], v['newest'], v))
						else:
							step = STEPS3['Shot'][v['step']]
						by_step.append((step.weight, v['step'], v['newest'], v))
				try:
					versions.append(sorted(by_step)[-1][-1])
				except:
					print 'ERROR *(#*#*(EJHNDHEDHG'
	versions = [v.extract(extract_thumbnails=False) for v in versions]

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
	#versions = [v.extract(extract_thumbnails=False) for v in versions]
	tme = round(time.time()-tme, 4)
	if PRINT:
		print 'VERSION EXTRACT',tme

	tm = time.time()
	import qshot.entities.version.summary as summary
	versions = map(summary.get_version_summary2, versions)
	if PRINT:
		print 'VERSION SUMMARY', time.time()-tm

	if PRINT:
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
				else:
					s['thumbnail'] = {}

	if FLUSH:
		SESSION.close()
	if all([x is None for x in versions_by_shot_id.values()]):
		versions # bug 38721
	return versions





def find_versions(project=None, sequences=None, linked=None, text_search='',
                  joinedload=qshot.NO_VALUE_WHY, conditions=None, step='', uid=None):
	import qshot.api.version as version
	import qshot.entities.version.summary as summary


	versions = version.find(extract=True, **locals())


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
		if data['projectname']!='kongsberg_uae':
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