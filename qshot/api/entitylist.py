__all__ = ['ENTITY_TYPES', '_get_class',

           'AssetEntity', 'AssetList', 'ConfigEntity', 'ConfigList', 'GalleryEntity',
           'GalleryList', 'MovieEntity', 'MovieList', 'NoteEntity', 'NoteList',
           'ProjectEntity', 'ProjectList', 'SequenceEntity', 'SequenceList', 'ShotEntity',
           'ShotList', 'TakeEntity', 'TakeList', 'TaskEntity', 'TaskList', 'UserEntity',
           'UserList', 'VersionEntity', 'VersionList', 'dict_to_entity']
__all__.append('ENTITY_TYPES')

import time
import qshot
from entitylist_base import EntityList, Entity
import _all as _api
import _base
import db as _db
import qshot.entities.version.model as vmodel

def __mixins(): pass

class _TaskMixin(object):
	"""Inherited by Entity and EntityList classes that need tasks - such as
	ShotList/ShotEntity, AssetList/AssetEntity, etc"""

	_debug_task_property = True
	@property
	def tasks(self): # unittest @iwueiwu
		#if self._debug_task_property:
		#	raise Exception('ajsdhljhdljksadhlajksdhlakjdhlkajs')
		if not hasattr(self, '_tasks'):
			self._tasks = self.fetch_tasks()
		self._debug_task_property = True # huh?
		return self._tasks

	# unittest 78393
	# todo: handle when empty shotlist, no tasks, etc
	# calls reader2._fetch_linked_tasks()
	def fetch_tasks(self, columns='all',
	                step = None,
	                status = None,
	                user = None,
	                print_=False,
	                _inject_debug_data=None,
	                caller=''):
		# todo, real filters! - maint.task_set_thumbnail_shot() needs better task fetching
		etype = self.entity_type.lower()
		import qshot.reader2 as read

		entities = self
		if isinstance(self, Entity):
			entities = [self]
		TM = tm = time.time()

		taskresult = read._fetch_linked_tasks(self.entity_type, entities,
		                                      step = step, status = status,
		                                      user = user,
		                                      columns = columns,
		                                      caller = '_TaskMixin.fetch_tasks',
		                                      _return_locals = True)
		if not taskresult:
			return []
		all_tasks = TaskList()._inject_data(taskresult['data'])

		if _inject_debug_data:
			all_tasks._inject_debug_data = _inject_debug_data
			for t in all_tasks:
				t._inject_debug_data = _inject_debug_data
		if print_:
			print '    fetch_tasks A inject: %s sec' % (round(time.time()-tm, 3))
		tm = time.time()

		# Merge tasks and shots so that tasks have a shot entry.
		# Whatabout shots.tasks - no it DOES NOT get; fetch methods should do that - I think...???!!!x@@x03
		# TODO 2016-06-27: Dont do this if we have any filters, or make it an option
		enttype = self.entity_type.lower()
		if step or status or user:
			print 'Warning: Merging incomplete tasklist into %s' % self.repr_object()
		_base.merge_parents_children(parents        = entities,
		                             attr_on_parent = 'tasks',
		                             children       = all_tasks,#taskresult['data'],
		                             attr_on_child  = enttype,
		                             match_on       = enttype+'_id')
		if print_: print '    fetch_tasks B merge: %s sec' % (round(time.time()-tm, 3))

		if print_:
			print '    fetch_tasks C cast: %s sec' % round(time.time()-tm, 3)
			print 'fetch %i tasks: %s sec total' % (len(all_tasks), round(time.time()-TM, 3))
		return all_tasks


	def get_tasks_by_step(self, step):
		"""Get list of tasks with given step."""
		self._debug_task_property = False
		return [t for t in self.tasks if t.step==step]


	def get_tasks_by_status(self, status):
		"""Get list of tasks with given status."""
		self._debug_task_property = False
		return [t for t in self.tasks if t.status==status]





class _ShotParentMixin(object):
	"""Mixin for classes that can be parents of shots"""
	# Project.fetch_shots()
	# Sequence.fetch_shots()
	# Scene.fetch_shots()

	@property
	def shots(self):
		if not hasattr(self, '_shots'):
			self._shots = self.fetch_shots()
		return self._shots

	def fetch_shots(self):
		# todo: figure out this is o2m or m2m
		if self.entity_type in ('Project','Sequence','Scene','Version'):
			if isinstance(self, EntityList):
				# 2016.06-m2m
				return self._fetch_one_to_many('Shot', backref=True)
			else:
				return self._fetch_children('Shot')
		else:
			# TEST THIS
			return self._fetch_many_to_many('Shot')



def __entities(): pass

class ProjectEntity(Entity):
	entity_type = 'Project'

	def get_steps(self, entity_type, playable_only=False):
		"""
		Returns a list of ``qshot.config_tasks.Step`` instances for the
		pipeline steps that are in use for given ``entity_type`` on this project.
		::

		  >>> api.find_one('Project', code='big_buck_bunny').get_steps('Asset')
		  [design, model, uv, shading, texture, rig, facerig, customrig, skin]
		  ...
		  >>> api.find_one('Project', code='big_buck_bunny').get_steps('Shot')
		  [setup, block, anim, light, vfx, comp]
		"""
		if playable_only and entity_type == 'Asset':
			raise qshot.ArgumentError('Asset steps have no playable setting')
		import qshot.config_tasks
		return qshot.config_tasks.STEPS3.get(entity_type, self.code, playable_only)



class ProjectList(EntityList):
	entity_type = 'Project'
	_repr_columns = ['id', 'name', 'code', 'status', 'project_type',
	                 'technique', 'year', 'path_root']
	# __entity_class__ = ProjectEntity


class UserEntity(Entity):
	entity_type = 'User'

class UserList(EntityList):
	entity_type = 'User'
	# __entity_class__ = UserEntity

class ConfigEntity(Entity):
	entity_type = 'Config'

class ConfigList(EntityList):
	entity_type = 'Config'


class AssetEntity(Entity, _TaskMixin, _ShotParentMixin):
	entity_type = 'Asset'
	def __init__(self, *args, **kwargs):
		super(AssetEntity, self).__init__(*args, **kwargs)
		self._path = None

	@property
	def path(self):
		if not self._path:
			import qshot.projectpaths.assetpath as asp
			project = self.project
			self._path = asp.AssetPath(projectname = project['code'],
			                           project_type = "project['project_type']",
			                           #project_client = "project['client']",
			                           projectdir = project['path_root'],
			                           code = self['code'],
			                           asset_type = self['type'],
			                           root = self['path_root'],
			                           master = self['path_ref'],
			                           projectdata = project,
			                           assetdata = self)
		return self._path

	@property
	def path_meta(self):
		if self._path_meta:
			return eval(self._path_meta)
		return {}


class AssetList(EntityList, _TaskMixin, _ShotParentMixin):
	entity_type = 'Asset'
	_repr_columns = ['id', 'type', 'code', 'status', 'path_root', 'updated_at']

	# __entity_class__ = AssetEntity

##	def fetch_shots(self):
##		import entitylist_scratch
##		return entitylist_scratch._fetch_many_to_many(self)

def __seq_shot_take_version(): pass

class SequenceEntity(Entity, _TaskMixin, _ShotParentMixin):
	entity_type = 'Sequence'

	@property
	def path(self):
		if not getattr(self, '_path', None):
			import qshot.projectpaths.seqpath as seqp
			project = self.project
			self._path = seqp.SeqPath(projectname = project['code'],
			                          code = self['code'])
		return self._path

class SequenceList(EntityList, _TaskMixin, _ShotParentMixin):
	entity_type = 'Sequence'
	# __entity_class__ = SequenceEntity




class ShotEntity(Entity, _TaskMixin):
	entity_type = 'Shot'
	# fastgrid
	_meta = {
	    'custom_columns': ['audio_offset_frames',
	                       'version_latest',
	                       'seconds']
	}
	# /fastgrid

	def __init__(self, data):
		super(ShotEntity, self).__init__(data)

	def _get_task(self, step, status):
		"""Get *single* task of given step."""
		if step:
			tasks = self.get_tasks_by_step(step)
		else:
			tasks = self.get_tasks_by_status(status)
		if len(tasks)>1:
			raise qshot.FindOneError('Found %i tasks with step %s on %s'\
			                         % (len(tasks), step, self))
		if tasks:
			return tasks[0]
		return None

	def get_task_by_step(self, step):
		return self._get_task(step, None)

	def get_task_by_status(self, status):
		return self._get_task(None, status)

	@property
	def takes(self):
		if not hasattr(self, '_takes'):
			raise qshot.QueryError('Not implemented: takes is m2m. Feth takes on ShotList')
		return self._takes

	@property
	def sequence(self):
		return self._sequence




class ShotList(EntityList, _TaskMixin):
	entity_type = 'Shot'
	# __entity_class__ = ShotEntity
	_repr_columns = ['id', 'code', 'cut_in', 'cut_out', 'cut_duration',
	                 'project', 'sequence', 'updated_at']

	def __init__(self, *args, **kwargs):
		super(ShotList, self).__init__(*args, **kwargs)

	#  2016.06-m2m
	# def _fetch_one_to_many_1(self, entity_type):
	@property
	def frames(self):
		dur = 0
		for x in self:
			if not x.cut_duration:
				raise ValueError('cut_duration not set on all shots')
			dur += x.cut_duration
		return int(dur)

	# --------------------------------------------------------------------------
	# Relation properties and fetch methods


	@property
	def versions(self):
		return getattr(self, '_versions', self.fetch_versions())

	def fetch_versions(self):
		return self._fetch_one_to_many('Version') #  2016.06-m2m

	@property
	def movies(self):
		return getattr(self, '_movies', self.fetch_movies())

	def fetch_movies(self):
		return self._fetch_one_to_many('Movie')

	def fetch_sequences(self):
		other_side = self._fetch_many_other_side(
		    'Sequence', SequenceList, 'sequence_id')
		_base.merge_parents_children(other_side, None, self, 'sequence', 'sequence_id')
		return other_side

	def fetch_master_versions(self, step='date',
	                          columns = None,
	                          inject = True,
	                          inject_thumbnail = None,
	                          caller = ''):
		caller += 'ShotQueryResult.fetch_master_versions > '
		import qshot.reader_new as read
		return read.add_master_version_to_shot(self, step, inject,
		                                       inject_thumbnail, columns, caller)

	@property
	def takes(self):
		return self._fetch_or_return_fetched('takes')

	def fetch_takes(self):
		# blaahhrrgh - Takes are m2m, though in real life theyre only o2m - maybe
		# just inject takes into shots
		return self._fetch_many_to_many('Take')

	"""
	def sequence_dict(self):
		""Orders shots in ``ShotList`` into dict keyed by sequence name""
		c = dict((s.seqname,[]) for s in shots)
		for s in shots:
			seqs[s.seqname].append(s)
		seqs = dict((q, sorted(s, key=lambda x: x.code)) for q,s in seqs.items())
	"""



class MovieEntity(Entity):
	entity_type = 'Movie'

	@property
	def info(self):
		if self._info:
			return eval(self._info)
		return {}

	@property
	def size(self):
		if self.size_bytes:
			import qshot.lib.qpath.pathstr as pathstr
			return pathstr.size_pretty(None, self.size_bytes)

	def set_movie_info(self):
		"""Uses MediaInfo to store various information about the movie. Equivalent
		to ``api.movie.set_movie_info``."""
		import movie
		movie.set_movie_info(self)


class MovieList(EntityList):
	entity_type = 'Movie'
	# __entity_class__ = MovieEntity

	def __init__(self, *args, **kwargs):
		super(MovieList, self).__init__(*args, **kwargs)

	def set_movie_info(self):
		"""Uses MediaInfo to store various information about the movies in list.
		Same as ``api.movie.set_movie_info``."""
		import movie
		movie.set_movie_info(self)

class VersionEntity(Entity):
	entity_type = 'Version'
	_meta = {'custom_columns': ['thumbnail', 'age', 'path_proxy', 'path_fullres', ]}
	#             'virtual_columns': ['shot','take','sequence']}

	def __init__(self, *args, **kwargs):
		Entity.__init__(self, *args, **kwargs)
		self.path_proxy = self.path() # backw compatibility
		self.path_fullres = self.path(True) # backw compatibility

	@property
	def sequence(self):
		return self._get_parent('Sequence')

	@property
	def shot(self):
		print 'VersionEntity.shot()'
		return self._get_parent('Shot')

	@property
	def take(self):
		return self._get_parent('Take')

	@qshot.catch_errors
	def path(self, fullres=False, splitroot=False):
		# fastgrid
		try:
			import qshot.api.version as api_version
			return api_version.get_path(self, fullres=fullres, splitroot=splitroot)
		except Exception as err:
			return repr(err)

	def edit_info(self, separator=''):
		return _api.version.extract_edit_info(self)

	@classmethod
	def find(cls, *args):
		if len(args) not in (1,2):
			raise qshot.ArgumentError('id or code, projectname')
		if len(args) == 1 and isinstance(args[0], basestring):
			raise qshot.ArgumentError('id or code, projectname')
		return _api.find_one(cls.entity_type, *args)

##	def play(self):
##		import qshot.programs.rv.rv as qrv
##		rv = qrv.play_entity(self)
##		rv.play()


if __name__=='__main__':
	version = VersionEntity.find(39384)
	version.path()


class VersionList(EntityList):
	entity_type = 'Version'
	# __entity_class__ = VersionEntity

	def __init__(self, *args, **kwargs):
		EntityList.__init__(self, *args, **kwargs)

##	def _add_some_shit_and_make_nice(self):
##		super(VersionList, self)._add_some_shit_and_make_nice()
##		import qshot.entities.version.model as vmodel
##		for v in self._raw:
##			# temp
##			v['PATH'] = vmodel.pathXX(v)


	def _fetch(self, link_type, return_class,
	           relation_column='', connection=None):
		if self.data == []:
			return []
		relation_column = relation_column or link_type.lower()+'_id' # shot_id

		this_side_versions = dict((x[relation_column],x) for x in self._raw)
		ids = map(str, [x[relation_column] for x in self._raw if x[relation_column]])

		connection = connection or _db.ConnectionWrapper()
		statement = 'SELECT * FROM %s WHERE id IN (%s)'\
		    % (link_type, ','.join(map(str,ids)))

		other_side = connection.execute(statement, entity_type=link_type)
		entitylist = return_class()._inject_data(other_side)
		return entitylist

	def fetch_shots(self, connection=None):
		other_side = self._fetch('Shot', ShotList)

		orphans = [x for x in self._raw if not x['shot_id']]
		if orphans:
			print 'WARNING: Orphan Version:', [x['id'] for x in orphans]

		# Merge versions and shot, so that each version has a shot entry.
		# DO NOT do the same on the shot side, since we can't be certain that we
		# have all versions
		_base.merge_parents_children(other_side, None,
		                                 self, 'shot', 'shot_id')
		return other_side

	def fetch_movies(self, connection=None):
		ids = [x['id'] for x in self._raw]
		if not ids: # BUG f387: Match against empty list
			return MovieList(empty=True)
		movies = _api.find('Movie', version_id=ids).execute()
		_base.merge_parents_children(self._raw, 'movie',
		                                 movies._raw, 'version', 'version_id')
		for x in self._raw:
			if x['movie']:
				x['movie'] = x['movie'][0]
		return movies

##		link_type = 'Shot'
##		relation_column = link_type.lower()+'_id' # shot_id
##
##		this_side_versions = dict((x[relation_column],x) for x in self._raw)
##		ids = map(str, [x[relation_column] for x in self._raw if x[relation_column]])
##
##		orphans = [x for x in self._raw if not x[relation_column]]
##		if orphans:
##			print 'WARNING: Orphan Version:', [x['id'] for x in orphans]
##
##		connection = connection or _db.ConnectionWrapper()
##
##		other_side = connection.execute('SELECT * FROM Shot WHERE id IN (%s)'\
##		                                % ','.join(map(str,ids)),
##		                                entity_type = 'Shot')
##
##		# Merge versions and shot, so that each version has a shot entry.
##		# DO NOT do the same on the shot side, since we can't be certain that we
##		# have all versions
##		_base.merge_parents_children(other_side, None,
##		                        self._raw, 'shot', 'shot_id')
##		#by_code = dict((v['code'],v) for v in self._raw)
##		for v in self._raw:
##			v['shot']['project'] = v['project']
##		shotlist = ShotList()
##		shotlist._raw = other_side
##		return shotlist


class TakeEntity(Entity):
	entity_type = 'Take'

	@property
	def versions(self):
		if not hasattr(self, '_versions'):
			self._fetch_children('Version', use_cache=True)
		return self._versions

	def master_version(self):
		return _api.take.get_master_version(self)
##		master_versions = [x for x in self.versions  if x.master]
##		return api.version.sort_by_step(master_versions)[-1]

class TakeList(EntityList):
	entity_type = 'Take'
	# __entity_class__ = TakeEntity

	def _fetch_one_to_many_2(self, other_type):
		order_by = {'Version': 'newest',
		            'Movie': 'file_date'}
		etyp = self.entity_type.lower()
		pk = etyp+'_id'
		entities = _api.find(other_type,
		                     order_by = order_by[other_type],
		                     query_name = 'q::TakeList._fetch_one_to_many_2',
		                     **{pk: [s['id'] for s in self]})

		entities_by_parent_id = {}
		for x in entities:
			entities_by_parent_id.setdefault(x[pk], [])
			entities_by_parent_id[x[pk]].append(x)
			x.set_relationship_attr(etyp, self._by_id[x[pk]])

		for x in self:
			# only do this if no filters
			otherside_entities = entities_by_parent_id.get(x['id'], [])
			x.set_relationship_attr(other_type.lower()+'s', otherside_entities)

		return entities

	#  2016.06-m2m
	def fetch_shots(self):
		"""SELECT Take.id AS Take_id, Take.created_by_str AS Take_created_by_str, Take.updated_by_str AS Take_updated_by_str, Take.created_at AS Take_created_at, Take.updated_at AS Take_updated_at, Take.retired AS Take_retired, Take.projectname AS Take_projectname, Take.code AS Take_code, Take.name AS Take_name, Take.description AS Take_description, Take.started AS Take_started, Take.finished AS Take_finished, Take.seqname AS Take_seqname, Take.shotname AS Take_shotname, Take.layer AS Take_layer, Take.takenum AS Take_takenum, Take.exposures AS Take_exposures, Take.image_quality AS Take_image_quality, Take.status AS Take_status, Take.length_full AS Take_length_full, Take.length_real AS Take_length_real, Take.length_xsheet AS Take_length_xsheet, Take.head AS Take_head, Take.tail AS Take_tail, Take.cut_in AS Take_cut_in, Take.cut_out AS Take_cut_out, Take.audio AS Take_audio, Take.audio_offset AS Take_audio_offset, Take.animator AS Take_animator, Take.lighting_camera AS Take_lighting_camera, Take.camera_assistant AS Take_camera_assistant, Take.camera AS Take_camera, Take.lens AS Take_lens, Take.iso AS Take_iso, Take.aperture AS Take_aperture, Take.shutter AS Take_shutter, Take.camera_motion AS Take_camera_motion, Take.aspect AS Take_aspect, Take.rotate AS Take_rotate, Take.comment AS Take_comment, Take.path_base AS Take_path_base, Take._thumbnail AS Take__thumbnail, Take.created AS Take_created, Take.local_shoot AS Take_local_shoot, Take.local_purged AS Take_local_purged, Take.moved AS Take_moved, Take.machine AS Take_machine, Take.main AS Take_main, Take._overrides AS Take__overrides, Take.tagstr AS Take_tagstr, Take.cut_in_tc AS Take_cut_in_tc, Take.cut_out_tc AS Take_cut_out_tc, Take.shoot_day AS Take_shoot_day, Take.updated_by_id AS Take_updated_by_id, Take.created_by_id AS Take_created_by_id, Take.project_id AS Take_project_id, Take.sequence_id AS Take_sequence_id, Shot_1.id AS Shot_1_id, Shot_1.code AS Shot_1_code, Shot_1.created_by_str AS Shot_1_created_by_str, Shot_1.updated_by_str AS Shot_1_updated_by_str, Shot_1.created_at AS Shot_1_created_at, Shot_1.updated_at AS Shot_1_updated_at, Shot_1.retired AS Shot_1_retired, Shot_1.projectname AS Shot_1_projectname, Shot_1.seqname AS Shot_1_seqname, Shot_1.scenename AS Shot_1_scenename, Shot_1.shortname AS Shot_1_shortname, Shot_1.title AS Shot_1_title, Shot_1.description AS Shot_1_description, Shot_1.tagstr AS Shot_1_tagstr, Shot_1.status AS Shot_1_status, Shot_1.time_of_day AS Shot_1_time_of_day, Shot_1.location AS Shot_1_location, Shot_1.has_dialogue AS Shot_1_has_dialogue, Shot_1.screenplay AS Shot_1_screenplay, Shot_1.cut_duration AS Shot_1_cut_duration, Shot_1.cut_in AS Shot_1_cut_in, Shot_1.cut_order AS Shot_1_cut_order, Shot_1.cut_out AS Shot_1_cut_out, Shot_1.play_in AS Shot_1_play_in, Shot_1.play_out AS Shot_1_play_out, Shot_1.edit_in AS Shot_1_edit_in, Shot_1.edit_out AS Shot_1_edit_out, Shot_1.fps AS Shot_1_fps, Shot_1.rotate AS Shot_1_rotate, Shot_1.audio AS Shot_1_audio, Shot_1.audio_offset AS Shot_1_audio_offset, Shot_1.path_root AS Shot_1_path_root, Shot_1.sm_passes AS Shot_1_sm_passes, Shot_1.sm_notes AS Shot_1_sm_notes, Shot_1.sm_anim AS Shot_1_sm_anim, Shot_1.sm_set AS Shot_1_sm_set, Shot_1.sm_prop_anim AS Shot_1_sm_prop_anim, Shot_1.sm_prop_special AS Shot_1_sm_prop_special, Shot_1.sm_puppet AS Shot_1_sm_puppet, Shot_1.sm_puppet_count AS Shot_1_sm_puppet_count, Shot_1.sm_rig AS Shot_1_sm_rig, Shot_1.sm_camera AS Shot_1_sm_camera, Shot_1.sm_moco AS Shot_1_sm_moco, Shot_1.sm_vfx AS Shot_1_sm_vfx, Shot_1.sm_mattepaint AS Shot_1_sm_mattepaint, Shot_1.vfx_chromakey AS Shot_1_vfx_chromakey, Shot_1.vfx_mattepainting AS Shot_1_vfx_mattepainting, Shot_1.vfx_backdrop AS Shot_1_vfx_backdrop, Shot_1.vfx_setextension AS Shot_1_vfx_setextension, Shot_1.vfx_rigremoval AS Shot_1_vfx_rigremoval, Shot_1.vfx_cg AS Shot_1_vfx_cg, Shot_1.vfx_tracking AS Shot_1_vfx_tracking, Shot_1.vfx_roto AS Shot_1_vfx_roto, Shot_1.vfx_prep AS Shot_1_vfx_prep, Shot_1.vfx_comp AS Shot_1_vfx_comp, Shot_1.vfx_deflicker AS Shot_1_vfx_deflicker, Shot_1.vfx_5k AS Shot_1_vfx_5k, Shot_1.sched_unit AS Shot_1_sched_unit, Shot_1.sched_date AS Shot_1_sched_date, Shot_1.sched_anim AS Shot_1_sched_anim, Shot_1.sched_dop AS Shot_1_sched_dop, Shot_1.shoot_started AS Shot_1_shoot_started, Shot_1.shoot_finished AS Shot_1_shoot_finished, Shot_1.shoot_week AS Shot_1_shoot_week, Shot_1.comp_week AS Shot_1_comp_week, Shot_1.dialogue AS Shot_1_dialogue, Shot_1.dialogue_english AS Shot_1_dialogue_english, Shot_1.updated_by_id AS Shot_1_updated_by_id, Shot_1.created_by_id AS Shot_1_created_by_id, Shot_1.project_id AS Shot_1_project_id, Shot_1.shotgroup_id AS Shot_1_shotgroup_id, Shot_1.sequence_id AS Shot_1_sequence_id, Shot_1.scene_id AS Shot_1_scene_id
		FROM Take
		LEFT OUTER JOIN (x_Shot_Take AS x_Shot_Take_1
		  INNER JOIN Shot AS Shot_1 ON Shot_1.id = x_Shot_Take_1.Shot_id)
		  ON Take.id = x_Shot_Take_1.Take_id
		WHERE (Take.retired != 1 OR Take.retired IS NULL) AND Take.projectname = h ORDER BY Take.code;
		"""
		ids = [x.id for x in self]
		from qshot.sql.model import Take,Shot
		from qshot.sql.helpers import print_query as pp
		import qshot.sql.model as m

		query = Shot.query(Shot).filter(Shot.takes.any(Take.id.in_(ids)))
		query1 = query.all()

		takes_w_shots = Take.find(Take.id.in_(ids))


		from qshot.api import find
		shots = find('Shot', ['takes','is', [x.id for x in self]])
		file
##		pp(query)
##		pp


	@property
	def versions(self):
		return self._fetch_or_return_fetched('versions')
##		if not hasattr(self, '_versions'):
##			self._versions = self.fetch_versions()
##		return self._versions

	def fetch_versions(self):
		return self._fetch_one_to_many_2('Version')


def __gallery_task_note_tag(): pass


class GalleryEntity(Entity):
	entity_type = qshot.ASSETFILE
class GalleryList(EntityList):
	entity_type = qshot.ASSETFILE


class TaskEntity(Entity):
	entity_type = 'Task'
	_meta = {# fastgrid
	    'custom_columns': ['note_count', 'status_name', 'status_icon',
	                       'weight', 'step_icon']
	}
	def __init__(self, *args, **kwargs):
		super(TaskEntity, self).__init__(*args, **kwargs)
		import qshot.config_tasks
		self.status_name, self.status_icon, self.weight = \
		    qshot.config_tasks.get_status_name_icon_weight(self.status)
		self.step_icon = qshot.config_tasks.get_step_icon(self.step)
		self

	@property
	def asset(self): return self._get_parent('Asset', True, 'Task.asset')
	@property
	def sequence(self): return self._get_parent('Sequence', True, 'Task.sequence')
	@property
	def shot(self): return self._get_parent('Shot', True, 'Task.shot')

##	@property
##	def step_icon(self):
##		import qshot.config_tasks
##		return qshot.config_tasks.get_step_icon(self.step)
##
##	@property
##	def status_icon(self):
##		import qshot.config_tasks as cnf
##		name, icon, weight = cnf.get_status_name_icon_weight(self.status)
##		return icon
##
##	@property
##	def weight(self):
##		import qshot.config_tasks as cnf
##		name, icon, weight = cnf.get_status_name_icon_weight(self.status)
##		return weight

	"""Not sure where thumbnails are decoded - clean up later"""
##	@property
##	def thumbnail(self):
##		if self._thumbnail_ and isinstance('_thumbnail_', dict):
##			self._thumbnail_ = eval(self._thumbnail_)
##		return self._thumbnail_


class TaskList(EntityList):
	entity_type = 'Task'
	_repr_columns = ['id','code','status','link_type','usernames',
	                 'bid_days','remaining','worked']
	# __entity_class__ = TaskEntity

	def __init__(self, *args, **kwargs):
		super(TaskList, self).__init__(*args, **kwargs)

	def get_step(self, step):
		return [x for x in self if x.step==step]

	def fetch_assets(self):
		other_side = self._fetch_many_other_side('Asset', AssetList, 'asset_id')
		_base.merge_parents_children(other_side, 'tasks', self, 'asset', 'asset_id')
		return other_side

	def __sort_by_step(self):
		"""Sorts first by entity (same as AssetList/ShotList default sort)
		then by step weight. This is the default"""
		raise NotImplementedError

	def __sort_by_status(self):
		"""Sorts first by entity (same as AssetList/ShotList default sort)
		then by status weight"""
		raise NotImplementedError

	@property
	def users(self):
		return getattr(self, '_users', self._fetch_many_to_many('User', JUST_REDO_THIS_FUCKING_HACK=True))



class NoteEntity(Entity):
	entity_type = 'Note'

class NoteList(EntityList):
	entity_type = 'Note'
	# __entity_class__ = NoteEntity

	"""Just trying out"""

	def fetch_replies(self, connection=None):
		if not self._raw:
			return self
		notedict = dict((x['id'],x) for x in self._raw)
		connection = connection or _db.ConnectionWrapper()
		replies = connection.execute('SELECT * FROM Reply where note_id IN (%s)'\
		                             % ','.join(map(str,notedict.keys())))
		for rep in replies:
			note = notedict[rep['note_id']]
			rep['note'] = note
			note.setdefault('replies',[])
			note['replies'].append(rep)
		return self

##class ProjectFileEntity(Entity):
##	entity_type = 'ProjectFile'
##
##class ProjectFileList(EntityList):
##	entity_type = 'ProjectFile'
##
##	def find_by_parent(self, parent_entity, **kwargs):
##		self


def __ENTITY_TYPES(): pass

ENTITY_TYPES = {
	'Project':  [ProjectList,  ProjectEntity],
	'User':     [UserList,     UserEntity],
	'Config':   [ConfigList,     ConfigEntity],
    'Asset':    [AssetList,    AssetEntity],
    'Sequence': [SequenceList, SequenceEntity],
    'Shot':     [ShotList,     ShotEntity],
    qshot.ASSETFILE:[GalleryList,  GalleryEntity],
    'Version':  [VersionList,  VersionEntity],
    'Note':     [NoteList,     NoteEntity],
    'Movie':    [MovieList,    MovieEntity],
    'Task':     [TaskList,     TaskEntity],
    'Take':     [TakeList,     TakeEntity]
}

def dict_to_entity(entity_type, data):
	if not isinstance(data, dict):
		raise TypeError("Which part of the term 'dict' are you struggling with?")
	klass = ENTITY_TYPES[entity_type][1]
	entity = klass(data)
	return entity


for _x, (_elist, _ent) in ENTITY_TYPES.items():
	_elist.__entity_class__   = _ent
	_ent.__entitylist_class__ = _elist

def _get_class(entity_type, entitylist=True):
	if entity_type in ENTITY_TYPES:
		listclass, entityclass = ENTITY_TYPES[entity_type]
	else:
		listclass, entityclass = EntityList, Entity
	if entitylist:
		return listclass or EntityList
	else:
		return entityclass or Entity

if __name__=='__main__':
	takes = _api.find('Take', projectname='solan2', shotname='q002.0_s006.0')
	take = takes[0]
	versions = take.versions
	assert versions[0].take is take

	version = _api.find_one('Version', id=versions[0].id)
	assert version is not versions[0]
	take2 = version.take
	assert take.id == take2.id
	assert take is not take2

	takes = _api.find('Take', projectname='solan2', shotname='q002.0_s006.0')
	takes.versions


	takes
	# SEQ, Seq>tasks
##	seq = _api.find_one('Sequence', projectname='knutsen', code='q025.0')
##	pth = seq.path
##	tasks =  assets.fetch_tasks()
##	assets[1]
##	for s in assets:
##		print s['code']
##
	# ASSET, Asset>shots
	assets = _api.find('Asset', projectname='knutsen',
	                   type='char')
	tasks =  assets.fetch_tasks()
	assets[1]
	for s in assets:
		print s['code']
	assets

	# SHOT>Shot.tasks
	shots = _api.find_one('Shot', projectname='knutsen',
	                  code='q002.0_s001.0')# fastgrid
	shot_tasks =  shots.fetch_tasks()
	shots[1]
	for s in shots:
		print s['code']
	shots