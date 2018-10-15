import time
from UserList import UserList
import qshot
import qshot.config.dbconfig as dconf
import qshot.sql.model as m
import qshot.sql.helpers as sqh
import qshot.api.find as api
PRINT = False

class ShotVersions(object):
	"""Fetch versions on shot"""
	def __init__(self, shots, step, inject=False, inject_thumbnail=None,
	             show_selected_step_only=None):
		inject_thumbnail, step = self.__validate_args(inject, inject_thumbnail, step)

		self.shots = shots
		self.step = step
		self.options = {
		    'inject': inject,
		    'inject_thumbnail': inject_thumbnail,
		    'show_selected_step_only': show_selected_step_only
		}
		self.data = self.main()

	def main(self):
		import qshot.entities.version.model as vmodel
		import qshot.entities.version.summary as summary
		shots_by_id = dict((e['id'], e) for e in self.shots)

		# Don't filter by master column! We need to fetch all versions
		# and then figure out which one to use. This is a bit heavier, but it's the
		# only way we can ensure that we have at least something to play?
		filters = [m.Version.shot_id.in_(shots_by_id.keys())]

		# Always get *all* versions
		##if self.step in ('light','render'): # 2016-05-12
		##	filters.append(m.Version.self.step.in_(('light','render')))
		##elif self.step not in ('date','status','step', '', None):
		##	filters.append(m.Version.self.step==self.step)
		##else:
		##	filters.append(m.Version.self.step.notin_(['water','cache_anim']))

		# Execute db query
		query = m.Version.query(precommit=False).filter(*filters).order_by(m.Version.newest)

		query_str = sqh.format_query(query)
		versions_all = sqh.execute(query_str)
		#print '\n'.join(['{code} ({newest})'.format(**v) for v in versions_all])
		del filters, query_str, query

		# 2.7
		# */*/*/*/*/*/*/*/*/*/*/*/*/*/*/*/*/*/*/*/*/*/*/*/*/*/*/*/*/*/*/*/*/*/*/*/*
		# .-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-.-# Diff anchor

		# Always figure out what versions to display when prioritizing by date, so
		# that we can fall back to the latest version if no version exists for selected self.step
		versions_all_by_shot = {}
		for v in versions_all:
			versions_all_by_shot.setdefault(v['shot_id'], [])
			versions_all_by_shot[v['shot_id']].append(v)
		del versions_all

		versions_by_date = {}
		for shot_id, shot_versions in versions_all_by_shot.items():
			v = self._select_version_by_date(shot_versions)
			if v:
				versions_by_date[v['shot_id']] = v

		# this is where the pigs get wings Figure out which version to show if prioritizing by date or self.step
		shot_id, shot_versions, v, newest_step_version, step_versions = [None for i in range(5)]
		if self.step=='date':
			# Figure out which version to show if prioritizing by date
			versions = versions_by_date.values()
		elif self.step == 'step':
			# Same, if prioritizing by self.step
			versions = self._select_versions_by_step(versions_all_by_shot, self.step)
		else:
			# User specified self.step
			versions = []
			for shot_id, shot_versions in versions_all_by_shot.items():
				newest_step_version = None
				step_versions = [v for v in shot_versions if v['step']==self.step]
				if step_versions:
					newest_step_version = self._select_version_by_date(step_versions)
				if newest_step_version:
					versions.append(newest_step_version)
					newest_step_version[qshot.C.VERSION_HACK_this_is_the_step_we_want] = True
				elif not self.options['show_selected_step_only']:
					newest_version = versions_by_date.get(v['shot_id'])
					newest_version[qshot.C.VERSION_HACK_this_is_the_step_we_want] = False
					versions.append(newest_version)

		del(self.step, shot_id, shot_versions, v, newest_step_version, step_versions)

		for v in versions:
			v['errors'] = vmodel._extract_error_list(v)
			summary.get_version_summary2(v)
			project = shots_by_id[v['shot_id']]['project']
			self._add_paths_to_version(project, v)

		versions_all_by_shot_id = dict((v['shot_id'],v) for v in versions)
		versions = {}
		for shot_id, shot in shots_by_id.items():
			versions[shot_id] = versions_all_by_shot_id.get(shot_id)
			#if not versions[shot_id]:
			#	versions[shot_id] = 'FUCK YOUR UGLY FACE'
			if self.options['inject']:
				shot['version_latest'] = versions[shot_id]
				#s['_thumbnail'] = versions[s['id']]['_thumbnail']
				######################if self.options['inject_thumbnail']:
				######################	self._add_thumbnaildata(s, versions)

		#_add_paths_to_versions(s['project'], versions.values())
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

		for v in sorted(shot_versions, key=lambda v: sort_column):
			if v['step'] in dconf.playback_by_date__exclude_steps.getconf(v['projectname']):
				# Versions whose steps are ignored (usually Vfxm Cloth Sim, etc)
				versionstypes['excluded_steps'].append(v)

			elif (v['step'] in dconf.version_steps__has_preview_still.getconf(v['projectname'])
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
				##versions = sorted(versionstypes[prio], key=lambda x: x['newest'])
				##return versions
				return versionstypes[prio][-1]

	def _select_versions_by_step(self, versions_all_by_shot, v):
		versions = []
		from qshot.config_tasks import STEPS3
		for shot_versions in versions_all_by_shot.values():
			by_step = []
			# First we sort by self.step, then by newest frame.
			secondary_sort_key = 'newest'
			if shot_versions[0]['projectname'] == 'hakkebakke':
				# But on Hakkebakke we can't do that, because reasons
				secondary_sort_key = 'code'

			for v in shot_versions:
				# No step, or steps we don't really want. Put them at end of
				# list, so they're only played if nothing else exists
				if v['step'] in (None,'', 'assetsim', 'vfx'): # WHAAAAT, sim or vfx
					by_step.append((-1, v['step'], v[secondary_sort_key], v))
				elif v['step'] == 'step':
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

	def _add_paths_to_version(self, project, v):
		import qshot.api.project as api_project
		import qshot.projectpaths.version_path as version_path
		#project = api_project.ProjectCache().get_project(v['project_id'])
		#projectcache = api_project.ProjectCache()

		#for v in versions:
		#	v['project']      = project
		#	v['path_proxy']   = version_path.get_path(v)
		#	v['path_fullres'] = version_path.get_path(v, fullres=True)

		#for v in versions:
		# Add project
		v['project'] = project
		v['projectname'] = v['project']['code']

		# Add paths to the version
		if 'path_root' in v:
			v['path_proxy']   = version_path.get_path(v, fullres=False)
			v['path_fullres'] = version_path.get_path(v, fullres=True)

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

	def __validate_args(self, inject, inject_thumbnail, step):
		if inject_thumbnail is None:
			inject_thumbnail = inject
		if isinstance(step, basestring) and '{' in step:
			# oh what the fuck
			qshot.RAISE_HELL('step is str/dict')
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
			qshot.RAISE_HELL('step is dict')
			if 'code' in step:
				step = step['code']
			else:
				qshot.RAISE_HELL('qshot.reader - step what the fuck 2: %s' % step)
				return {}

		if inject_thumbnail is None and step not in ('date', 'step'):
			qshot.RAISE_HELL('inject_thumbnail is None')

		return inject_thumbnail, step


def add_master_version_to_shot(shots,
                               step = 'date',
                               inject = False,
                               inject_thumbnail = None,
                               show_selected_step_only = None):
	shotversions = ShotVersions(shots, step, inject,
	                           inject_thumbnail,
	                           show_selected_step_only)
	return shotversions.data