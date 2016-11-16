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
WHERE Shot.retired = 0
  AND Shot.id IN (22003, 22002)
  AND Asset_1.type = 'char'
GROUP BY Shot.id
"""
# ------------------------------------------------------------------------------
import os,sys
if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------

import time
import qshot
import qshot.api as api
import qshot.api.db as db
import qshot.lib.helpers as h
import qshot.lib.qpath.pathstr as pathstr
import qshot.sql.model as m
from qshot.sql.session import SESSION
import qshot.entities.version.version as version
import qshot.config as CONFIG
import qshot.sql.helpers as sqh
NO_VALUE = qshot.NO_VALUE


LOAD_COLUMNS = {
    'Version': {
        'main': ['Version.id',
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

                 # some more, to make Shots work and all. Fix later
                 'Version.project_id', # could inject it, but fuckit
                 'Version.path_root',
                 'Version.path_base',
                 'Version._filetypes',

                 # The following is needed for Rv playback only. Should inject later
                 'Version.source_in',
                 'Version.source_out', 
                 #'Version.path_proxy',
                 ]
    }
}
if CONFIG.VERSIONS_IN_SHOTLIST:
	LOAD_COLUMNS['Version']['main'].append('Version.movie_path')


def add_master_version_to_shot(entities, step,
                               inject=False,
                               inject_thumbnail=None,
                               columns = False,
                               caller = '',
                               prnt = False):
	"""Called by find_shots"""
	tm = time.time()

	# careful with argument order; ShotQueryResult.fetch_master_versions is different
	if 'ShotQueryResult.fetch_master_versions' not in caller\
	   and caller not in ('_loadProgressively__versions','maintenance.sequence_thumbnail'):
		caller # breakpoint
	if inject_thumbnail is None:
		inject_thumbnail = inject
	if not entities:
		return []
	caller += 'reader_new.add_master_version_to_shot >'

	step = step or 'date'
	if isinstance(step, basestring) and '{' in step:
		raise qshot.ArgumentError('This is NOT supposed to happen any longer, you shit')

	if isinstance(step, dict):
		raise qshot.ArgumentError('This is NOT supposed to happen any longer, you shit')
##		# oh what the fuck fuck
##		# todo: solve this!
##		if 'code' in step:
##			step = step['code']
##		else:
##			print 'qshot.reader - step what the fuck 2', step
##			return {}

	fancyfind_args = {'shot_id': [s['id'] for s in entities]}
	if entities[0]['projectname'] != 'kongsberg_uae': # dbconfig
		fancyfind_args['master'] = True

	if step not in ('date','status','step'):# huh?
		fancyfind_args['step'] = step

	elist = api.find('Version',
		             columns = columns,
		             project = entities[0]['project'],
		             query_name = 'q::reader.add_master_version_to_shot',
		             **fancyfind_args)
	versions = elist.execute(expire=True, query_name=caller)

	# ho ho hum; make sure we only got ONE version per entity - if not, that
	# should be fixed in Qshot gui
##	more_than_one_version_for_shot = {}
##	for v in versions:
##		more_than_one_version_for_shot.setdefault(v['shot_id'], [])
##		more_than_one_version_for_shot[v['shot_id']].append(v)
##	for v in more_than_one_version_for_shot.values():
##		if len(v)>1:
##			print 'tsioasduifuigsdf' # breakpoint 2015-03-12

	# figure out which version is the latest if step==date/step
	if step in ('date','step'):#'status',
		versions_by_shot = dict((v['shot_id'], []) for v in versions)
		for v in versions:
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
					if v['step'] in (None,'', 'vfx'):
						by_step.append((-1, v['step'], v['newest'], v))
					else:
						if not STEPS3['Shot'].get(v['step']):
							by_step.append((666, v['step'], v['newest'], v))
						else:
							step = STEPS3['Shot'][v['step']]
						by_step.append((step.weight, v['step'], v['newest'], v))
				try:
					# this was in 2.3; probably not needed
					versions.append(sorted(by_step)[-1][-1])
				except:
					print 'ERROR *(#*#*(EJHNDHEDHG'

	# ho ho hum; make sure we only got ONE version per entity

	import qshot.entities.version.summary as summary
	versions = map(summary.get_version_summary2, versions)

	versions_by_shot_id = dict((v['shot_id'],v) for v in versions)
	versions = {}
	for s in entities:
		# THIS NEEDS TESTING!!!!
		latest_version = versions_by_shot_id.get(s['id']) # breakpoint
		if latest_version:
			# 3.0 CHANGED: Add project data, since that will always be the same as the shot and
			# we're not fetching that by default
##			latest_version.update_data({
##				'project': s['project'],
##				'projectname': s['projectname'],
##				'project_id': s['project_id']})
			versions[s['id']] = latest_version
			if inject:
				s['version_latest'] = latest_version
				if inject_thumbnail:
					if s['version_latest'] and 'thumbnail' in latest_version:
						s['thumbnail'] = latest_version['thumbnail']
					else:
						s['thumbnail'] = {}
		else:
			s['version_latest'] = {}
			s['thumbnail'] = None

	if all([x is None for x in versions_by_shot_id.values()]):# breakpoint
		print Exception('all versions are None') # bug 38721 breakpoint

	if prnt:
		print '* Linked versions query', round(time.time()-tm, 3)
	return versions

def __speedtest_debug_version_query(fancyfind_args):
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
		            'Version.length']

	# test same with specified column names
	fancyquery2 = api.find('Version',
		                   column_names = column_names,
		                   **fancyfind_args)
	tm_columns = time.time()
	versions = fancyquery2.execute(query_name = 'q::add_master_version_to_shot')
	tm_columns =  time.time()-tm_columns


	# test same with specified column names
	fancyquery4 = api.find('Version',
		                   column_names = ['Version.shot_id','Version._thumbnail'],
		                   **fancyfind_args)
	tm_two = time.time()
	versions = fancyquery4.execute('versions')
	tm_two =  time.time()-tm_two

	tm_all1 = time.time()
	fancyquery = api.find('Version',  **fancyfind_args)
	fancyquery.execute(query_name = 'q::add_master_version_to_shot')
	tm_all1 = time.time()-tm_all1

	tm_all2 = time.time()
	fancyquery = api.find('Version',  **fancyfind_args)
	fancyquery.execute(query_name = 'q::add_master_version_to_shot')
	tm_all2 = time.time()-tm_all2

	versions = fancyquery.data

	print 'VERSION QUERY columns/two, all 1/2: %s/%s, %s/%s' \
		  % (round(tm_columns, 4), round(tm_two, 4),
		     round(tm_all1, 4), round(tm_all2, 4))


def READ_find_versions(project=None, sequences=None, linked=None, text_search='',
                       layer = '', status='',  step='', conditions=None,
                       query_name='', uid=None):
	if uid:
		raise Exception('uid')
	if linked:
		raise Exception('linked')

	import qshot.entities.version.summary as summary

	tm = time.time()
	versions = api.find('Version',
		                conditions = conditions,
		                project = project,
		                #linked = linked,
		                query_name = 'q::READ_find_versions',
		                text_search = text_search)
	#versions.execute(True)
	#tm_new = round(time.time()-tm, 3)

	# add some shot data
	# if we're filtering by shot related data, this could be optimized even
	# more, since we'll be asking for the same shots twice
	if versions:
		shot_ids = [v['shot_id'] for v in versions]
		if shot_ids:
			shot_ids = ','.join(map(str, set(shot_ids)))
			tm = time.time()
			shots_on_versions = db.execute(
				'SELECT code,id,seqname,cut_duration FROM Shot WHERE id IN (%s)' % shot_ids)
			print '    Shots in versions query: %s sec', round(time.time()-tm, 3)
			shots_on_versions = dict((sv['id'], sv) for sv in shots_on_versions)
			for v in versions:
				if qshot.QGRID_ENTITY: # @ent_or_dict # fastgrid
					#if isinstance(v, dict):
					v.set_relationship_attr('shot',
										    shots_on_versions.get(v['shot_id']))
					v.shot['entity_type'] = 'Shot'
				else:
					v.set_relationship_attr('shot',
										    shots_on_versions.get(v['shot_id']),
										    inject_hack_shit = True)
					v.shot['entity_type'] = 'Shot'

		else:
			for v in versions:
				v['shot'] = None

	for v in versions:
		summary.get_version_summary2(v)
	return versions


# todo: why fancyfilters NO_VALUE
def find_shots(conditions = None,
               project = None,
               #sequences = None,
               qq_linked = None,
               text_search = '',
               fancyfilters = None,
               include_ids = None,
               caller = '',
               query_name = '',
               loadObject = None):#,
	#           **swallow):
	tm = time.time()
	#import qshot.api.query as api_query

	# bug 2015-07-06: conditions are emptied during query execution
	args = dict(conditions = conditions,
		        fancyfilters = fancyfilters,
		        include_ids = include_ids,
		        project = project,
		        #sequences = sequences,
		        qq_linked = qq_linked,
		        text_search = text_search,
		        caller = caller,
		        query_name = query_name)

	if loadObject:
		loadObject.do_query_ding_dong('reader_new.find_shots', **args)

	# do query
	shotlist = api.find('Shot', **args)

	for entity in shotlist:
		func = entity.update_data if qshot.QGRID_ENTITY else entity.update
		func({
			'hello':     'reader_new.find_shots(92921)',
			'hello-defer':     'reader_new.find_shots(98989899)',
			'tasks':     'deferred_load',
			'versions':  'deferred_load',
			'thumbnail': 'deferred',
			'version_latest': 'deferred_load'
		})

		try:
			if sequences:
				# what's this good for?
				if ('solan' not in project or project=='solan2')\
				   or sequences[0]['code']=='q349.8':
					entity['_thumbnail'] = 'deferred' # b
			elif ('solan' not in project or project=='solan2'):
				entity['_thumbnail'] = 'deferred'
		except:
			pass

		entity['audio_offset_frames'] = entity['audio_offset'] # do we neeed this?

		if entity['cut_duration'] in (None, ''):
			entity['seconds'] = ''
		else:
			entity['seconds'] = h.sec2str(float(entity['cut_duration']) / 24, shortname=True, decimals=1)

	return shotlist

if __name__=='__main__':
	find_shots({'conditions': [{'_hello': u'Shot/knutsen/seqlist/e891',
		                        'conditions': ['id', 'is',
		                                       [{'code': u'q010.0',
		                                         'entity_type': 'Sequence',
		                                         'id': 1679}]],
		                        'join_path': 'sequence.Sequence',
		                        'operator': 'all'}]})


def find_tasks(filters, limit=None, query_name=''):
	"""Used by task page"""
	import qshot.sql.base as base
	import qshot.api.project as api_project

	filters = {'conditions': filters['conditions'],
		       'dates':       filters.get('dates'),
		       'text_search': filters.get('text_search')}

	result = api.find('Task',
		              caller='Main Grid.load',
		              query_name=query_name,
		              **filters)

	if CONFIG.TASK_LIMIT_BANG:
		if limit and result.count > limit: # ugly
			result.limit(limit) # gonna fail, fix later
			result._queryset.query.count()

	tm = time.time()

	import datetime
	from qshot import Path
	tasks = result.execute()
	print 'find_tasks: execute', round(time.time()-tm, 3)
	tm = time.time()
# fastgrid disabled
##	for task in tasks:
##		task.__dict__['_thumbnail_'] = task.__dict__.pop('_thumbnail')
##		record['entity_type'] = 'Task'
##
##		for k,v in record.items():
##			kk = k[1:]
##			if kk == 'thumbnail':
##				defer = CONFIG.LOAD_SETTINGS['task_thumbnails']['defer']
##				if CONFIG.LOAD_SETTINGS['tasks']\
##				   and (defer == 'all' or defer <= len(raw_result)):
##					record[kk] = 'deferred'
##				else:
##					record[kk] = base.extract_thumbnail(v)
##	print 'find_tasks: extract', round(time.time()-tm, 3)

	return result