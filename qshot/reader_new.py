"""
Manages communication between the qShot gui and the api.
All requests should go through here
"""
import time
import qshot
from qshot import constants as c
import qshot.api as api
import qshot.api.db as db
import qshot.config.dbconfig as dconf
import qshot.lib.helpers as h
import qshot.lib.qpath.pathstr as pathstr
import qshot.sql.model as m
from qshot.sql.session import SESSION
import qshot.entities.version.version as version
import qshot.config as CONFIG
import qshot.sql.helpers as sqh
_NO_VALUE = qshot._NO_VALUE
PRINT = False

LOAD_COLUMNS = {
    'Version': {
        'thumbnails_only':  ['id', 'shot_id', 'step', 'newest',
                             '_thumbnail', 'length', 'master'],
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
                 'Version._errors',
                 'Version.master',

                 # The following is needed for Rv playback only. Should inject later
                 'Version.source_in',
                 'Version.source_out',
                 #'Version.path_proxy',
                 ]
    }
}
if CONFIG.VERSIONS_IN_SHOTLIST:
	LOAD_COLUMNS['Version']['main'].append('Version.movie_path')


class ShotVersions(object):
	"""Fetch versions on shot"""
	def __init__(self, shots, step, inject=False, inject_thumbnail=None,
	             columns=None, map_entity = False, caller='', strategy='',
	             show_selected_step_only=None, **swallow):
		if swallow:
			qshot.RAISE_HELL('unknown args')
		self.shots = shots
		self.step = step
		if columns=='this_is_so_lame_but_need_it_for_backwards_compatibility':
			self.columns = None
		elif columns:
			self.columns = columns
		else:
			self.columns = LOAD_COLUMNS['Version']['main']

		self.options = {
		    'caller': caller,
		    'inject': inject,
		    'strategy': strategy,
		    'map_entity': map_entity,
		    'inject_thumbnail': inject_thumbnail,
		    'show_selected_step_only': show_selected_step_only
		}
		self.data = self.main()

	def main(self):
		tm = time.time()

		qtm = time.time()
		filters = {'shot_id': [s['id'] for s in self.shots]}
		elist = api.find('Version',
			             columns = self.columns,
			             project = self.shots[0]['project'],
			             query_name = 'q::reader.add_master_version_to_shot',
			             map_entity = self.options['map_entity'],
			             **filters)
		versions_all = elist.execute(expire=True, query_name=self.options['caller'])
		shots_by_id = dict((s['id'],s) for s in self.shots)

##		# 2.7
##		# */*/*/*/*/*/*/*/*/*/*/*/*/*/*/*/*/*/*/*/*/*/*/*/*/*/*/*/*/*/*/*/*/*/*/*/*
##		# .-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-# Diff anchor

		# Always figure out what versions to display when prioritizing by date, so
		# that we can fall back to the latest version if no version exists for selected step
		versions_all_by_shot = {}
		for v in versions_all:
			versions_all_by_shot.setdefault(v['shot_id'], [])
			versions_all_by_shot[v['shot_id']].append(v)
			if self.options['strategy']=='thumbnails':
				# Only fetching a couple of columns, so need to add project here, as
				# it is not done by api:
				v['project'] = shots_by_id[v['shot_id']]['project']
				v['projectname'] = v['project'].code
				v['project_id'] = v['project'].id

		del versions_all

		versions_by_date = {}
		for shot_id, shot_versions in versions_all_by_shot.items():
			v = self._select_version_by_date(shot_versions)
			if v:
				versions_by_date[shot_id] = v

		# This is where the pigs get their wings:
		# Figure out which version to show if prioritizing by date or step
		shot_id, shot_versions, v, newest_step_version, step_versions \
		    = [None for i in range(5)]

		if self.step=='date':
			# Figure out which version to show if prioritizing by date
			versions = versions_by_date.values()
		elif self.step == 'step':
			# Same, if prioritizing by step
			versions = self._select_versions_by_step(versions_all_by_shot)
		else:
			# User specified step
			versions = []
			for shot_id, shot_versions in versions_all_by_shot.items():
				newest_step_version = None
				step_versions = [v for v in shot_versions if v['step']==self.step]
				if step_versions:
					newest_step_version = \
						self._select_version_by_date(step_versions)
				if newest_step_version:
					versions.append(newest_step_version)
					newest_step_version[c.VERSION_HACK_this_is_the_step_we_want] = True
				elif not self.options['show_selected_step_only']:
					newest_version = versions_by_date.get(v['shot_id'])
					newest_version[c.VERSION_HACK_this_is_the_step_we_want] = False
					versions.append(newest_version)

		del(self.step, shot_id, shot_versions, v, newest_step_version, step_versions)

		if self.options['strategy']!='thumbnails':
			# PlayList branch

			#for v in versions:
			add_stuff_to_versions(versions, get_summary=True,
			                       set_project=False, extract_errors=True)
			"""
			for v in versions:
				v['errors'] = vmodel._extract_error_list(v)
				summary.get_version_summary2(v)
				#v['project'] = shots_by_id[v['shot_id']]['project']
				#v['projectname'] = v['project']['code']

				#project = shots_by_id[v['shot_id']]['project']
				_add_data_to_version(v)
			"""

		versions_all_by_shot_id = dict((v['shot_id'],v) for v in versions)
		versions = []
		for shot_id, shot in shots_by_id.items():
			v = versions_all_by_shot_id.get(shot_id)
			if v:
				versions.append(v)
				#if not versions[shot_id]:
				#	versions[shot_id] = 'FUCK YOUR UGLY FACE'
			if self.options['inject']:
				shot['version_latest'] = v

		return versions

	def _select_version_by_date(self, shot_versions):
		projectname = shot_versions[0]['projectname']
		# `sort_column` - Which column to sort versions by. Usually newest
		#(date of newest frame in image sequence)
		sort_column = dconf.playback_by_date__order_by.getconf(projectname)

		# Playable steps that should be ignored (unless nothing else is available).
		# Usually vfx, cloth sim and other renders that only show parts of the image
		exclude_steps = dconf.playback_by_date__exclude_steps.getconf(projectname)

		max_length = max([v['length'] for v in shot_versions])

		# How to prioritize versionstypes when showing versionstypes by date in shotlist
		priority_order = ['master', 'not_master', 'test_renders', 'excluded_steps']
		versionstypes = dict((pr, []) for pr in priority_order)

		shot_versions = sorted(shot_versions, key=lambda v: v[sort_column])
		for v in shot_versions:
			if v['step'] in dconf.playback_by_date__exclude_steps.getconf(projectname):
				# Versions whose steps are ignored (usually Vfxm Cloth Sim, etc)
				versionstypes['excluded_steps'].append(v)

			elif (v['step'] in dconf.version_steps__has_preview_still.getconf(projectname)
				and v['length']==1 and max_length > 1):
				# looks like this is just as single frame test render.
				versionstypes['test_renders'].append(v)

			elif v['master']:
				# This is what we want!
				versionstypes['master'].append(v)

			else:
				# Version.master has been set to False. We only show these when no
				# masters can be found
				versionstypes['not_master'].append(v)

		for prio in priority_order:
			if versionstypes[prio]:
				return versionstypes[prio][-1]

	def _select_versions_by_step(self, versions_all_by_shot):
		versions = []
		from qshot.config.tasks import STEPS3
		for shot_versions in versions_all_by_shot.values():
			by_step = []
			# First we sort by step, then by newest frame.
			secondary_sort_key = 'newest'
			if shot_versions[0]['projectname'] == 'hakkebakke':
				# But on Hakkebakke we can't do that, because reasons
				secondary_sort_key = 'code'

			for v in shot_versions:
				# No step, or steps we don't really want. Put them at end of
				# list, so they're only played if nothing else exists
				if v['step'] in (None,'', 'assetsim', 'vfx'): # WHAAAAT, sim or vfx
					by_step.append((-1, v['step'], v[secondary_sort_key], v))
				elif v['step'] in ('step', 'STEP'):
					# Sometimes versions that are added manually get this.
					# Add them first so that we can see them in gui and fix it
					# No idea if this bug still exists, actually...
					by_step.append((10000, v['step'], v[secondary_sort_key], v))
				else:
					if not STEPS3['Shot'].get(v['step']):
						by_step.append((666, v['step'], v[secondary_sort_key], v))
					else:
						self.step = STEPS3['Shot'][v['step']]
					by_step.append((self.step.weight, v['step'], v[secondary_sort_key], v))
			versions.append(sorted(by_step)[-1][-1])
		return versions

	def _add_thumbnaildata(self, s, versions):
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

# dev branch  (January 10th, 2019 2:15am)
def __add_data_to_version(version):
	import qshot.projectpaths.version_path as version_path
	if 'project' not in version:
		project = api_project.ProjectCache().get_project(version['project_id'])

	# Add paths to the version
	if 'path_proxy' not in version:
		version['path_proxy']   = version_path.get_path(version, fullres=False)
		version['path_fullres'] = version_path.get_path(version, fullres=True)



# playlist branch - probably deprecated, October 22 2018

import qshot.projectpaths.version_path as version_path
def add_stuff_to_versions(versions, set_project=False, get_summary=False, extract_errors=False):
	"""
	Gather various behind-the-scenes setting of data on version in one place.
	Used by ``ShotVersions``, ``READ_find_versions`` and ``find_playlist``."""
	if get_summary:
		import qshot.entities.version.summary as vsummary
	if extract_errors:
		import qshot.entities.version.model as vmodel
	if set_project:
		projectcache = api.cache.ProjectCache()

	for v in versions:
		## Add project
		if set_project:
			assert 'projectname' not in v
			v['project'] = projectcache.get(v['project']['id'])
			v['projectname'] = v['project'].code
		else:
			assert all([x in v for x in ('project', 'project_id', 'projectname')])

		if get_summary:
			vsummary.get_version_summary2(v)

		if extract_errors:
			v['errors'] = vmodel._extract_error_list(v)

		# Add paths to the version
		if 'path_root' in v:
			v['path_proxy'] = api.version.get_path(v, fullres=False)
			v['path_fullres'] = api.version.get_path(v, fullres=True)

			path_proxy2   = version_path.get_path(v, fullres=False)
			path_fullres2 = version_path.get_path(v, fullres=True)

			assert v['path_proxy'] == path_proxy2
			assert v['path_fullres'] == path_fullres2


def add_master_version_to_shot(shots,
                               step = 'date',
                               inject = False,
                               columns = None,
                               caller = '',
                               map_entity = None,
                               strategy = 'all',
                               show_selected_step_only = False,
                               **swallow):
	args = locals().copy(); del args['swallow']
	shotversions = ShotVersions(**args)
	return dict((v['shot_id'], v) for v in shotversions.data)


def READ_find_versions(filters, query_name='q::READ_find_versions'):
	"""Fetchs versions for the Version page. Injects some shot data and adds summary column"""
	import qshot.entities.version.summary as summary

	tm = time.time()
	qq_linked = filters.pop('qq_linked', None)
	if qq_linked:
		# OH GOD, such free and spirited hacking. Just you WAIT for Qshot 4!

		# When running this from Version page (when filtering bu SHot/Tasks, we get
		# "Don't know how to join from Shot.id; please use select_from() to establish the left entity/selectable of this join"
		#shots = api.QuerySet('Shot', qq_linked=qq_linked,
		#                     #columns=['Shot.id'],
		#                     query_name='q::findVersions_filterShotTasks',
		#                     secret_argument='findVersions_filterShotTasks')
		#shot_ids = [s[0] for s in shots.query_all()]
		#shot_ids = [s['id'] for s in shots.query_all()]
		shots = api.find('Shot', qq_linked=qq_linked, map_entity=False)
		shot_ids = [s['id'] for s in shots]
		filters['conditions']['conditions'].append(['shot_id', 'is', shot_ids])

	versions = api._gui_find('Version',
	                         conditions = filters['conditions'],
	                         project = filters['project'],
	                         qq_linked = filters.get('qq_linked'),
	                         query_name = query_name,
	                         text_search = filters.get('text_search'))

	# add some shot data
	# if we're filtering by shot related data, this could be optimized even
	# more, since we'll be asking for the same shots twice
	if versions:
		shot_ids = [v['shot_id'] for v in versions if v['shot_id']]
		if shot_ids:
			shot_ids = ','.join(map(str, set(shot_ids)))
			tm = time.time()
			shots_on_versions = db.execute(
				'SELECT code,id,seqname,cut_duration FROM Shot WHERE id IN (%s)' % shot_ids)
			##print '    Shots in versions query: %s sec' % round(time.time()-tm, 3)
			shots_on_versions = dict((sv['id'], sv) for sv in shots_on_versions)
			for v in versions:
				if qshot._QGRID_ENTITY: # @ent_or_dict
					v.set_relationship_attr('shot',
										    shots_on_versions.get(v['shot_id']))
					v.shot['entity_type'] = 'Shot'
				else:
					v['shot'] = shots_on_versions.get(v['shot_id'])
					if v['shot']:
						v['shot']['entity_type'] = 'Shot'
		else:
			for v in versions:
				v['shot'] = None

	for v in versions:
		summary.get_version_summary2(v)
	add_stuff_to_versions(versions)
	return versions


def find_shots(conditions = None,
               project = None,
               qq_linked = None,
               text_search = '',
               fancyfilters = None,
               include_ids = None,
               caller = '',
               query_name = ''):
	tm = time.time()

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

	# do query
	shotlist = api._gui_find('Shot', **args)
	isinstance(shotlist, api.ShotList)

##	import reader4
##	shotlist = reader4.find_2018_w_properties('Shot', **args)

	for entity in shotlist:
		#func = entity.update_data if qshot._QGRID_ENTITY else entity.update
		entity.update({
		    'hello':     'reader_new.find_shots(92921)',
		    'hello-defer':'reader_new.find_shots(98989899)',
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
			try:
				entity['seconds'] = h.sec2str(float(entity['cut_duration']) / 24,
				                              shortname=True, decimals=1)
			except:
				h.sec2str(float(entity['cut_duration']) / 24,
				          shortname=True, decimals=1)

	if len(shotlist):
		assert c.CUSTOM_COLUMNS # ide helper
		shotlist.fetch_custom_columns()
	return shotlist

def find_cutitems(**kwargs):
	return _find_play_cut_items('CutItem', **kwargs)

def find_playitems(**kwargs):
	return _find_play_cut_items('PlayItem', **kwargs)

def _find_play_cut_items(entity_type,
                         conditions = None,
                         project = None,
                         caller = '',
                         query_name = ''):
	items = api._gui_find(entity_type, conditions=conditions)
	version_ids = [x['version_id'] for x in items]

	versions = api._gui_find('Version', [['id', 'is', version_ids]])
	add_stuff_to_versions(versions)
	versions = dict((v['id'], v) for v in versions)

	if entity_type=='Cutitem':
		cutlist = api._gui_find('Cutlist', conditions=conditions)
		if cutlist and len(cutlist)==1:
			cl = cutlist[0]
			for item in items:
				for k in ['audio', 'audio_date', 'edl', 'edl_date', 'movie',
					      'movie_date', 'revision_number', 'xml', 'xml_date']:
					if k in ('audio', 'edl', 'movie', 'xml'):
						item['Cutlist.'+k] = cl[k].replace('\\', '/').replace('N:/sabeltann/','')
					else:
						item['Cutlist.'+k] = cl[k]
				item['link_type'] = None # hack
		else:
			for item in items:
				for k in ['audio', 'audio_date', 'edl', 'edl_date', 'movie',
					      'movie_date', 'revision_number', 'xml', 'xml_date', 'link_type']:
					item['Cutlist.'+k] = None

	for item in items:
		item['seconds'] = '{0:.1f}'.format(item['duration'] / 24.0) if item['duration'] else ''
		item['cut_duration'] = item['duration']
		item['version'] = versions.get(item['version_id'])
		if item['version']:
			for k in  ['code', 'layer', 'length', 'master', 'movie_path', 'name', 'newest', 'oldest',
			           'path_base', 'path_fullres', 'path_proxy', 'path_root',
			           'rotate', 'size', 'source_in', 'source_out', 'status', 'step', 'tagstr']:
				if item['version'][k] and k in ('audio', 'path_base', 'path_root',
				                                'path_proxy', 'path_fullres'):
					item['Version.'+k] = item['version'][k].replace('\\', '/').replace('N:/sabeltann/','')
				else:
					item['Version.'+k] = item['version'][k]

	import reader2
	shotlist = [{'id': x['shot_id'], 'projectname': x['projectname'],
	             'project': x['project'], 'code': x['shotname']}
	            for x in items if x['shot_id']]
	tasks = reader2._fetch_linked_tasks('Shot', shotlist)

	for item in items:
		item['_tasks'] = tasks['tasks_by_entity'].get(item['shot_id'], [])
		for t in item['_tasks']:
			item['task:%s'%t['step']] = t
	return items

def find_tasks(filters, limit=None, query_name=''):
	"""Used by task page"""
	import qshot.sql.base as base
	import qshot.api.project as api_project

	filters = {'conditions': filters['conditions'],
		       'dates':       filters.get('dates'),
		       'text_search': filters.get('text_search')}

	result = api._gui_find('Task',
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
	#print 'find_tasks: execute %s sec #378383', round(time.time()-tm, 3)
	return result


if __name__=='__main__':
	SHOTS = [{'code': u'q502.0_s001.0', 'id': 35049},
	         {'code': u'q502.0_s002.0', 'id': 35050},
	         {'code': u'q502.0_s003.0', 'id': 35051},
	         {'code': u'q502.0_s004.0', 'id': 35052},
	         {'code': u'q502.0_s006.0', 'id': 35065},
	         {'code': u'q502.0_s010.0', 'id': 35069},
	         {'code': u'q502.0_s011.0', 'id': 35070},
	         {'code': u'q502.0_s012.0', 'id': 35071},
	         {'code': u'q502.0_s014.0', 'id': 36646},
	         {'code': u'q502.0_s014.5', 'id': 37216},
	         {'code': u'q502.0_s015.0', 'id': 36673},
	         {'code': u'q502.0_s016.0', 'id': 36729},
	         {'code': u'q502.0_s017.0', 'id': 36771},
	         {'code': u'q502.0_s018.0', 'id': 36947},
	         {'code': u'q502.0_s020.0', 'id': 36953},
	         {'code': u'q502.0_s022.0', 'id': 36961},
	         {'code': u'q502.0_s023.0', 'id': 36957},
	         {'code': u'q502.0_s024.0', 'id': 36956},
	         {'code': u'q502.0_s025.0', 'id': 36954},
	         {'code': u'q502.0_s026.0', 'id': 36955},
	         {'code': u'q502.0_s027.0', 'id': 36958},
	         {'code': u'q502.0_s028.0', 'id': 36959},
	         {'code': u'q502.0_s029.0', 'id': 36960},
	         {'code': u'q502.0_s032.0', 'id': 36962},
	         {'code': u'q502.0_s034.0', 'id': 37072},
	         {'code': u'q502.0_s035.0', 'id': 37073},
	         {'code': u'q502.0_s036.0', 'id': 37074}]
	prj = api.ProjectCache.get('sabeltann')
	for s in SHOTS:
		s.update({'entity_type': 'Shot', 'project': prj})
	v = add_master_version_to_shot(SHOTS, map_entity=False)
	v