from __future__ import absolute_import
from qshot.qsix import basestring 
__all__ = [
	'ENTITY_TYPES', '_get_class',
	'AssetEntity', 'AssetList', 'ConfigEntity', 'ConfigList', 'GalleryEntity',
	'GalleryList', 'MovieEntity', 'MovieList', 'NoteEntity', 'NoteList',
	'ProjectEntity', 'ProjectList', 'SequenceEntity', 'SequenceList', 'ShotEntity',
	'ShotList', 'TakeEntity', 'TakeList', 'TaskEntity', 'TaskList', 'UserEntity',
	'UserList', 'VersionEntity', 'VersionList', 'dict_to_entity'
]

import sys, time

if '-api2' in sys.argv and 'api2' not in __file__:
	from qshot.api import WrongApi
	raise WrongApi('Wrong api')

import qshot
import qshot.thumbnail
import qshot.config.tasks as config_tasks
from .entitylist_base import EntityList, Entity
from qshot.sql.helpers import json_decode
from . import find as _find
from . import _base
from . import db as _db
RELX = qshot.RELX # backwards compatibility stupidity

def __mixins(): # type: ignore
	pass

class _TaskMixin(object):
	"""Inherited by Entity and EntityList classes that need tasks - such as
	ShotList/ShotEntity, AssetList/AssetEntity, etc"""

	_debug_task_property = True

	@property
	def tasks(self): # unittest @iwueiwu
		if isinstance(self, EntityList) and not len(self):
			x = TaskList(empty=True)
			assert len(x) == 0
			return x

		key = RELX+'tasks'
		if not hasattr(self, key):
			setattr(self, key, self.fetch_tasks())
		self._debug_task_property = True # huh? some unittest thing, i think
		return getattr(self, key)

	# unittest 78393
	# todo: handle when empty shotlist, no tasks, etc
	# calls reader.fetch_linked_tasks()
	def fetch_tasks(self, columns='all',
	                step = None,
	                status = None,
	                user = None,
	                print_=False,
	                _inject_debug_data=None,
	                caller=''):
		if isinstance(self, EntityList) and not len(self):
			return TaskList(empty=True)
		# todo, real filters! - maint.task_set_thumbnail_shot() needs better task fetching
		etype = self.entity_type.lower()

		entities = self
		if isinstance(self, Entity):
			entities = [self]
		TM = tm = time.time()

		import qshot.gui.readers as rd
		taskresult = rd.fetch_linked_tasks(
			self.entity_type, entities,
			step = step, status = status,
			user = user,
			columns = columns,
			caller = '_TaskMixin.fetch_tasks'
		)
		if not taskresult or not taskresult['data']:
			# FixMe: Still need to inject
			print('No tasks found, oh noes')
			all_tasks = TaskList()
		else:
			all_tasks = TaskList()._inject_data(taskresult['data'])

		if _inject_debug_data:
			all_tasks._inject_debug_data = _inject_debug_data
			for t in all_tasks:
				t._inject_debug_data = _inject_debug_data
		if print_:
			print('    fetch_tasks A inject: %s sec' % (round(time.time()-tm, 3)))
		tm = time.time()

		# Merge tasks and shots so that tasks have a shot entry.
		# Whatabout shots.tasks - no it DOES NOT get; fetch methods should do that - I think...???!!!x@@x03
		# TODO 2016-06-27: Dont do this if we have any filters, or make it an option
		enttype = self.entity_type.lower()
		if step or status or user:
			print('Warning: Merging incomplete tasklist into %s' % self._repr_object())
		_base.merge_parents_children(parents        = entities,
		                             attr_on_parent = RELX+'tasks',
		                             children       = all_tasks,
		                             attr_on_child  = enttype,
		                             match_on       = enttype+'_id',
		                             list_class     = TaskList) # $list_class
		if print_: print('    fetch_tasks B merge: %s sec' % (round(time.time()-tm, 3)))

		if print_:
			print('    fetch_tasks C cast: %s sec' % round(time.time()-tm, 3))
			print('fetch %i tasks: %s sec total' % (len(all_tasks), round(time.time()-TM, 3)))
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
		key = RELX+'shots'
		if not hasattr(self, key):
			setattr(self, key, self.fetch_shots())
		return getattr(self, key)

	def fetch_shots(self):
		if isinstance(self, EntityList) and not len(self):
			x = ShotList(empty=True)
			assert len(x) == 0
			return x

		# todo: figure out this is o2m or m2m
		if self.entity_type in ('Project','Sequence','Scene','Version'):
			if isinstance(self, EntityList):
				# 2016.06-m2m
				return self._fetch_one_to_many('Shot', set_backref=True)
			else:
				return self._fetch_children('Shot')
		else:
			# TEST THIS
			return self._fetch_many_to_many('Shot')



def __entities(): # type: ignore
	pass

class ProjectEntity(Entity):
	entity_type = 'Project'
	def __init__(self, data):
		super(ProjectEntity, self).__init__(data)
		from .project import ProjectProperties
		self.project_properties = ProjectProperties(data['properties'])


	def get_steps(self, entity_type, playable=False):
		"""
		Returns a list of ``config_tasks.Step`` instances for the
		pipeline steps that are in use for given ``entity_type`` on this project.
		::

		  >>> api.find_one('Project', code='big_buck_bunny').get_steps('Asset')
		  [design, model, uv, shading, texture, rig, facerig, customrig, skin]
		  ...
		  >>> api.find_one('Project', code='big_buck_bunny').get_steps('Shot')
		  [setup, block, anim, light, vfx, comp]
		"""
		if playable and entity_type == 'Asset':
			raise qshot.exc.ArgumentError('Asset steps have no playable setting')
		import qshot.config.tasks as config_tasks
		return config_tasks.STEPS3.get(entity_type, self.code, playable)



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

	def _get_shotinfo(self, inject=True, **kwargs):
		# Not totally sure about including this, so it's private
		from qshot.gui.readers import summaries
		shotinfo = kwargs.get('data') or summaries.assets_shots([self.id])
		if inject:
			self.shotinfo = {}
			for k in shotinfo:
				if self.id in shotinfo[k]:
					self.shotinfo[k] = shotinfo[k][self.id]
		return self.shotinfo

	@property
	def path(self):
		if not self._path:
			from qshot.filesys.paths import path_from_entity
			self._path = path_from_entity(self)
		return self._path


class AssetList(EntityList, _TaskMixin, _ShotParentMixin):
	entity_type = 'Asset'
	_repr_columns = ['id', 'type', 'code', 'status', 'path_root', 'updated_at']

	def _get_shotinfo(self, inject=True):
		# Not totally sure about including this, so it's private
		from qshot.gui.readers import summaries
		shotinfo = summaries.assets_shots([ass.id for ass in self])
		result = {}
		if inject:
			for ass in self:
				result[ass.id] = ass._get_shotinfo(inject=True, data=shotinfo)
		return shotinfo


def __seq_shot_take_version(): pass

class SequenceEntity(Entity, _TaskMixin, _ShotParentMixin):
	entity_type = 'Sequence'

	@property
	def path(self):
		qshot.RAISE_HELL('no, not this one')
		return self._seqpaths()

	def paths(self):
		qshot.RAISE_HELL('please go away')
		return self._seqpaths()

	def _seqpaths(self):
		qshot.RAISE_HELL('seqpath')
		if not getattr(self, '_paths', None):
			import qshot.filesys.projectpaths.shotpath as shotpath
			project = self.project
			self._paths = shotpath.SeqPath(projectname = project['code'],
			                               code = self['code'])
		return self._paths

class SequenceList(EntityList, _TaskMixin, _ShotParentMixin):
	entity_type = 'Sequence'
	# __entity_class__ = SequenceEntity




class ShotEntity(Entity, _TaskMixin):
	entity_type = 'Shot'
	_meta = {
	    'custom_columns': ['audio_offset_frames',
	                       'version_latest',
	                       'seconds']
	}

	def __init__(self, data):
		super(ShotEntity, self).__init__(data)

	def _get_task(self, step, status):
		"""Get *single* task of given step."""
		if step:
			tasks = self.get_tasks_by_step(step)
		else:
			tasks = self.get_tasks_by_status(status)
		if len(tasks)>1:
			raise qshot.exc.FindOneError('Found %i tasks with step %s on %s'\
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
			raise qshot.exc.QueryError('Not implemented: takes is m2m. Feth takes on ShotList')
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
		if isinstance(self, EntityList) and not len(self):
			x = VersionList(empty=True)
			assert len(x) == 0
			return x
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
	                          inject_thumbnail = False,
	                          caller = ''):
		caller += 'ShotList.fetch_master_versions > '
		import qshot.gui.readers as rd
		return rd.add_latest_version_to_shots(self, step, inject,
											  inject_thumbnail=inject_thumbnail,
											  columns=columns, caller=caller)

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
		if self._info: # Movie._info
			return json_decode(self._info, force_json=False) # Movie._info
		return {}

	@property
	def size(self):
		if self.size_bytes:
			from qshot.lib.qpath import pathstr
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
		return self._get_parent('Shot')

	@property
	def take(self):
		return self._get_parent('Take')

	#@qshot.catch_errors
	def path(self, fullres=False, splitroot=False, insert_framenumber=False):
		try:
			from qshot.filesys import version_path
			return version_path.get_path(
				self, fullres=fullres, splitroot=splitroot,
				insert_framenumber=insert_framenumber
			)
		except Exception as err:
			return repr(err)
	_path2022 = path


	def edit_info(self, separator=''):
		import version
		return version.extract_edit_info(self)

	@classmethod
	def find(cls, *args):
		if len(args) not in (1,2):
			raise qshot.exc.ArgumentError('id or code, projectname')
		if len(args) == 1 and isinstance(args[0], basestring):
			raise qshot.exc.ArgumentError('id or code, projectname')
		return _find.find_one(cls.entity_type, *args)

	@property
	def render_passes(self):
		# type: (None) -> list
		return (self._render_passes or '').split(',')

	def set_metadata(self, data):
		self._setattr('_metadata', data) # version._metadata
	_version_set_metadata = set_metadata

	def get_metadata(self):
		# type: (None) -> dict
		data = json_decode(self._metadata) # version._metadata
		#data.pop('JSON', None)
		if data=={'JSON': True}:
			return {}
		return data
	_version_get_metadata = get_metadata

	@property
	def thumbnail(self):
		# type: (None) -> dict
		return qshot.thumbnail.extract_thumbnail(self, sql=True)

	def set_thumbnail(self, data):
		# type: (dict) -> dict
		from qshot.sql.helpers import json_encode
		data = json_encode(data)
		self.setattr('_thumbnail', data)
		return self.thumbnail


##	def play(self):
##		import qshot.programs.rv.rv as qrv
##		rv = qrv.play_entity(self)
##		rv.play()



class VersionList(EntityList):
	entity_type = 'Version'
	# __entity_class__ = VersionEntity

	def __init__(self, *args, **kwargs):
		EntityList.__init__(self, *args, **kwargs)

	def _add_more_data(self, row):
		import qshot.filesys.version_path as _vpath

		data = {
			'entity_type': self.entity_type,
			'hello': 'VersionList._add_more_data',
			#'errors' = _vmodel._extract_error_list(row)
			}

		# Add paths to the version
		if 'path_root' in row: # if not, Qshot is probably doing the initial load of thumbnails only
			if 'path_root' in row and row['path_root']:
				data['path_proxy']   = _vpath.get_path(row, fullres=False)
				data['path_fullres'] = _vpath.get_path(row, fullres=True)
			else:
				data['path_proxy'] = data['path_fullres'] = ''

			if 'path_movie' in row:
				row['path_movie_resolved'] = (_vpath.get_path(row, movie=True)
											  if row['path_movie'] else '')
			else:
				row['path_movie_resolved'] = ''

			if not row['path_movie_resolved'] and row['_filetypes']=='mov':
				# fuuuuuck HES q702.0
				import qshot.lib.qtemplates as qtp
				row['path_movie_resolved'] = qtp.join_rootdir(
					row['project']['path_root'], row['path_base']
				)
				if '%s' in row['path_movie_resolved']:
					row['path_movie_resolved'] = row['path_movie_resolved'] % 'mov'
		return data

	def _fetch(self, link_type, return_class,
	           relation_column='', connection=None,
	           ):
		if self.data == []:
			return []
		relation_column = relation_column or link_type.lower()+'_id' # shot_id

		__this_side_versions = dict((x[relation_column],x) for x in self._raw)
		ids = list(map(
			str, [x[relation_column] for x in self._raw if x[relation_column]]
		))

		connection = connection or _db.ConnectionWrapper()
		statement = 'SELECT * FROM %s WHERE id IN (%s)'\
		    % (link_type, ','.join(map(str, ids)))

		other_side = connection._execute_query(statement, entity_type=link_type)
		entitylist = return_class()._inject_data(other_side)
		return entitylist

	def _fetch2(self, link_type, **kwargs):
		if not isinstance(link_type, basestring):
			raise TypeError('link_type')
		relation_column = kwargs.get('relation_column', link_type.lower()+'_id') # shot_id

		if any ([relation_column not in x for x in self]):
			raise qshot.exc.UserError('Not all versions in list contain %s' % relation_column)

		#this_side_versions = dict((x[relation_column],x) for x in self)
		ids = list(map(
			str, [x[relation_column] for x in self if x[relation_column]]
		))

		filters = kwargs.pop('filters',[])
		filters.append(['id','is',ids])
		other_side = _find.find(link_type, filters, **kwargs)
		return other_side


	def fetch_shots2(self, *args, **kwargs):
		"""

		Refactoring fetch_shots() - this version takes the same arguments as
		api.find() does.

		Fetch the shots that are linked to versions in list. To fetch everything,
		simply use `VersionList.shots` or `VersionEntity.shots` - this method is
		only necessary if filters and columns and shit.
		"""
		other_side = self._fetch2('Shot', *args, **kwargs)
		#if kwargs.get('columns',None):
		#	if '

		orphans = [x for x in self._raw if not x['shot_id']]
		if orphans:
			print('WARNING: Orphan Version:', [x['id'] for x in orphans])

		# Merge versions and shot, so that each version has a shot entry.
		# DO NOT do the same on the shot side, since we can't be certain that we
		# have all versions
		_base.merge_parents_children(other_side, None,
		                             self, 'shot', 'shot_id')
		return other_side



	def fetch_shots(self, connection=None):
		# fetch the shots that are linked to versions in list. To fetch everything,
		# simply use `VersionList.shots` or `VersionEntity.shots` - this method
		# is only necessary if filters and columsn and shit
		other_side = self._fetch('Shot', ShotList)

		orphans = [x for x in self._raw if not x['shot_id']]
		if orphans:
			print('WARNING: Orphan Version:', [x['id'] for x in orphans])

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
		movies = _find.find('Movie', version_id=ids).execute()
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
##		other_side = connection._execute_query('SELECT * FROM Shot WHERE id IN (%s)'\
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




def fetch_linked(entities, *args, **kwargs):
	#if any([not isinstance(x, (EntityList, Entity, dict))
	link_type = entities[0]['entity_type'] # assert all same

	# The relation column is or example Version.shot_id when fetching shots on versions
	relation_column = kwargs.get('relation_column', link_type.lower()+'_id')

	if any([relation_column not in x for x in entities]):
		raise qshot.exc.UserError('Not all entities in list contain %s' % relation_column)

	#this_side_versions = dict((x[relation_column],x) for x in self)
	ids = list(map(
		str, [x[relation_column] for x in entities if x[relation_column]]
	))

	filters = kwargs.pop('filters',[])
	filters.append([relation_column,'is',ids])
	other_side = _find.find(link_type, filters, **kwargs)
	return other_side

'''
def fetch_shots(entities, *args, **kwargs):
	"""

	Refactoring fetch_shots() - this version takes the same arguments as
	api.find() does.

	Fetch the shots that are linked to versions in list. To fetch everything,
	simply use `VersionList.shots` or `VersionEntity.shots` - this method is
	only necessary if filters and columns and shit.
	"""
	qshot.RAISE_HELL('Hey, I thought this want in use')
	link_type = entities[0]['entity_type'].capitalize() # assert all same
	import qshot.sql.model as m
	table = m.TABLES.get('link_type')
	if not table:
		raise Exception('Unknown entity type: %s' % link_type)

	# The relation column is or example Version.shot_id when fetching shots on versions
	relation_column = kwargs.get('relation_column', link_type.lower()+'_id')
	if not hasattr(table, relation_column):
		raise qshot.exc.SchemaError("%s has no column named %s" % (link_type, relation_column))

	other_side = fetch_linked('Shot', *args, **kwargs)
	#if kwargs.get('columns',None):
	#	if '

	orphans = [x for x in self._raw if not x['shot_id']]
	if orphans:
		print('WARNING: Orphan Version:', [x['id'] for x in orphans])

	# Merge versions and shot, so that each version has a shot entry.
	# DO NOT do the same on the shot side, since we can't be certain that we
	# have all versions
	_base.merge_parents_children(other_side, None,
                                 self, 'shot', 'shot_id')
	return other_side
'''

class TakeEntity(Entity):
	entity_type = 'Take'

	@property
	def versions(self):
		if not hasattr(self, '_versions'):
			self._fetch_children('Version', use_cache=True)
		return self._versions

	def master_version(self):
		import take
		return take.get_master_version(self)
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
		entities = _find.find(other_type,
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


	@property
	def versions(self):
		return self._fetch_or_return_fetched('versions')

	def fetch_versions(self):
		return self._fetch_one_to_many_2('Version')


def __gallery_task_note_tag(): # type: ignore
	pass


class GalleryEntity(Entity):
	entity_type = qshot.constants.GALLERY
class GalleryList(EntityList):
	entity_type = qshot.constants.GALLERY


class TaskEntity(Entity):
	entity_type = 'Task'
	_meta = {# fastgrid
	    'custom_columns': ['note_count', 'status_name', 'status_icon',
	                       'weight', 'step_icon']
	}
	def __init__(self, *args, **kwargs):
		super(TaskEntity, self).__init__(*args, **kwargs)
		self.status_name, self.status_icon, self.weight = \
		    config_tasks.get_status_name_icon_weight(self.status)
		self.step_icon = config_tasks.get_step_icon(self.step)

	def __repr__(self):
		text = u'<TaskEntity {projectname}/{code}/{id}>'.format(**self.__dict__)
		if sys.version_info.major==2:
			return text.encode(errors='replace')
		else:
			return text

	@property
	def entity(self):
		if self.link_type=='stupid_tasknote_hack':
			return None
		if self.link_type=='Asset':
			return self.asset
		elif self.link_type=='Sequence':
			return self.sequence
		elif self.link_type=='Shot':
			return self.shot
		else:
			raise NotImplementedError(self.link_type)

	@property
	def asset(self):
		return self._get_parent('Asset', True, 'Task.asset')

	@property
	def sequence(self):
		return self._get_parent('Sequence', True, 'Task.sequence')

	@property
	def shot(self):
		return self._get_parent('Shot', True, 'Task.shot')

	@property
	def users(self):
		return getattr(self, '_users', self._fetch_many_to_many('User'))

	def set_metadata(self, data):
		self._setattr('_metadata', data) # task._metadata
	_task_set_metadata = set_metadata

	def get_metadata(self):
		data = json_decode(self._metadata) # task._metadata
		#data.pop('JSON', None)
		if data=={'JSON': True}:
			return {}
		return data
	_task_get_metadata = get_metadata

##	@property
##	def step_icon(self):
##		import qshot.con fig_tasks
##		return config_tasks.get_step_icon(self.step)
##
##	@property
##	def status_icon(self):
##		import qshot.con fig_tasks as cnf
##		name, icon, weight = cnf.get_status_name_icon_weight(self.status)
##		return icon
##
##	@property
##	def weight(self):
##		import qshot.con fig_tasks as cnf
##		name, icon, weight = cnf.get_status_name_icon_weight(self.status)
##		return weight

	"""Not sure where thumbnails are decoded - clean up later"""
##	@property
##	def thumbnail(self):
##		if self._thumbnail_ and isinstance('_thumbnail_', dict):
##			self._thumbnail_ = eva l(self._ thumbnail_)
##		return self._thumbnail_


class TaskList(EntityList):
	entity_type = 'Task'
	_repr_columns = ['id','code','status','link_type','usernames', 'bid_days']
	#				 qshot.constants.TASK_REMAIN, qshot.constants.TASK_WORKED]
	# __entity_class__ = TaskEntity

	def __init__(self, *args, **kwargs):
		super(TaskList, self).__init__(*args, **kwargs)


	def _get_work(self, inject=True):
		# Not totally sure about including this, so it's private
		from qshot.gui.readers.taskwork import inject_taskwork_data
		work = inject_taskwork_data(self[0].link_type, self, inject=inject)
		return work

	def get_step(self, step):
		return [x for x in self if x.step==step]

##	def _fetch_many_other_side_helper(self, entity_type, connection=None):
##		# def _fetch_many_other_side(self, link_type, return_class,
##		#                            relation_column='', connection=None):
##
##		type_lower = entity_type.lower()
##		other_side = self._fetch_many_other_side(entity_type,
##				                                 return_class = ENTITY_TYPES[entity_type],
##				                                 relation_column = type_lower+'_id',
##		                                         connection = connection)
##		# def merge_parents_children(parents, attr_on_parent, children, attr_on_child, match_on):
##		_base.merge_parents_children(parents = other_side,
##		                             attr_on_parent = self.entity_type + 's',
##		                             children = self,
##		                             attr_on_child = type_lower,
##		                             match_on = type_lower + 's')
##		return other_side

##	def fetch_assets(self):
##		other_side = self._fetch_many_other_side('Asset', AssetList, 'asset_id')
##		_base.merge_parents_children(other_side, 'tasks', self, 'asset', 'asset_id')
##		return other_side

##	def fetch_shots(self):
##		other_side = self._fetch_many_other_side('Shot', ShotList, 'shot_id')
##		_base.merge_parents_children(other_side, 'tasks', self, 'shot', 'shot_id')
##		return other_side


	def __sort_by_step(self):
		"""Sorts first by entity (same as AssetList/ShotList default sort)
		then by step weight. This is the default"""
		raise NotImplementedError

	def __sort_by_status(self):
		"""Sorts first by entity (same as AssetList/ShotList default sort)
		then by status weight"""
		raise NotImplementedError



	def fetch(self, entity_type, relation_column=''):
		if entity_type not in ('Asset','Sequence','Shot'):
			raise NotImplementedError(entity_type)
		etype_lower = entity_type.lower()
		relation_column = relation_column or etype_lower+'_id'
		other_side = self._fetch_many_other_side(link_type = entity_type,
		                                         return_class = ENTITY_TYPES[entity_type],
		                                         relation_column = relation_column)
		_base.merge_parents_children(other_side, 'tasks', self, etype_lower, relation_column)
		return other_side

	@property
	def assets(self): # not implemented: self._assets not set
		return getattr(self, RELX+'assets', self.fetch('Asset'))

	@property
	def sequences(self):
		return getattr(self, RELX+'sequences', self.fetch('Sequence'))

	@property
	def shots(self):
		return getattr(self, RELX+'shots', self, self.fetch('Shot'))

	@property
	def users(self):
		return getattr(self, RELX+'users', self._fetch_many_to_many('User'))



class NoteEntity(Entity):
	entity_type = 'Note'

	def set_attachment(self, data):
		self._setattr('attachment', data) # version._metadata
	_set_attachment = set_attachment

	def get_attachment(self):
		if self.attachment: # version._metadata
			data = json_decode(self._metadata, force_json=False)
			return data or []
		return []
	_get_attachment = get_attachment

class NoteList(EntityList):
	entity_type = 'Note'
	# __entity_class__ = NoteEntity

	"""Just trying out"""

	def fetch_replies(self, connection=None):
		if not self._raw:
			return self
		notedict = dict((x['id'],x) for x in self._raw)
		connection = connection or _db.ConnectionWrapper()

		note_dict_keys = list(notedict.keys())
		replies = connection._execute_query('SELECT * FROM Reply where note_id IN (%s)'\
		                                   % ','.join(map(str, note_dict_keys)))

		for rep in replies:
			note = notedict[rep['note_id']]
			rep['note'] = note
			note.setdefault('replies',[])
			note['replies'].append(rep)
		return self


def __ENTITY_TYPES(): pass

ENTITY_TYPES = {
	'Project':  [ProjectList,  ProjectEntity],
	'User':     [UserList,     UserEntity],
	'Config':   [ConfigList,     ConfigEntity],
    'Asset':    [AssetList,    AssetEntity],
    'Sequence': [SequenceList, SequenceEntity],
    'Shot':     [ShotList,     ShotEntity],
    qshot.constants.GALLERY:[GalleryList,  GalleryEntity],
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
	takes = _find.find('Take', projectname='solan2', shotname='q002.0_s006.0')
	take = takes[0]
	versions = take.versions
	assert versions[0].take is take

	version = _find.find_one('Version', id=versions[0].id)
	assert version is not versions[0]
	take2 = version.take
	assert take.id == take2.id
	assert take is not take2

	takes = _find.find('Take', projectname='solan2', shotname='q002.0_s006.0')
	takes.versions


	takes
	# SEQ, Seq>tasks
##	seq = _find.find_one('Sequence', projectname='knutsen', code='q025.0')
##	pth = seq.path
##	tasks =  assets.fetch_tasks()
##	assets[1]
##	for s in assets:
##		print s['code']
##
	# ASSET, Asset>shots
	assets = _find.find('Asset', projectname='knutsen',
	                   type='char')
	tasks =  assets.fetch_tasks()
	assets[1]
	for s in assets:
		print(s['code'])
	assets

	# SHOT>Shot.tasks
	shots = _find.find_one('Shot', projectname='knutsen',
	                  code='q002.0_s001.0')# fastgrid
	shot_tasks =  shots.fetch_tasks()
	shots[1]
	for s in shots:
		print(s['code'])
	shots