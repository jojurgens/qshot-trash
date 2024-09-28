from __future__ import absolute_import as _absolute_import
"""Most of the fetch methods are deprecated and will be removed soon"""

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
import qshot.filesys.version_path as version_path
from . import find as _find
from . import _base
from . import db as _db
from ._entities import entities as _entities
from ._entities.entities import *
from .cache import ProjectCache
RELX = qshot.RELX # backwards compatibility stupidity


class ProjectEntity(_entities.ProjectEntity):
	def __init__(self, data):
		super(ProjectEntity, self).__init__(data)
		from .project import ProjectProperties
		self.project_properties = ProjectProperties(data['properties'])

	def get_steps(self, entity_type, playable_only=False):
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
		if playable_only and entity_type == 'Asset':
			raise qshot.exc.ArgumentError('Asset steps have no playable setting')
		return config_tasks.STEPS3.get(entity_type, self.code, playable_only)


class AssetEntity(_entities.AssetEntity):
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


class AssetList(_entities.AssetList):
	def _get_shotinfo(self, inject=True):
		# Not totally sure about including this, so it's private
		from qshot.gui.readers import summaries
		shotinfo = summaries.assets_shots([ass.id for ass in self])
		result = {}
		if inject:
			for ass in self:
				result[ass.id] = ass._get_shotinfo(inject=True, data=shotinfo)
		return shotinfo


class SequenceEntity(_entities.SequenceEntity):
	@property
	def note_count(self):
		return eval(self.DATA['_note_count']) if self.DATA['_note_count'] else {}

	@property
	def path(self):
		qshot.RAISE_HELL('no, not this one')
		return self._seqpaths()

	def paths(self):
		qshot.RAISE_HELL('please go away')
		return self._seqpaths()

	def _seqpaths(self):
		if not getattr(self, '_paths', None):
			import qshot.filesys.projectpaths.shotpath as shotpath
			project = self.DATA['project']
			self._paths = shotpath.SeqPath(projectname = project['code'],
			                               code = self.DATA['code'])
		return self._paths

'''
class ShotEntity(_entities.ShotEntity):

	def __init__(self, data):
		super(ShotEntity, self).__init__(data)

	def _get_task_by(self, step, status):
		"""Get *single* task of given step."""
		qshot.RAISE_HELL('deprecated _get_task_by')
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
		return self._get_task_by(step, None)

	def get_task_by_status(self, status):
		return self._get_task_by(None, status)

'''
class ShotList(_entities.ShotList):

	@property
	def frames(self):
		dur = 0
		for x in self:
			if not x.cut_duration:
				raise ValueError('cut_duration not set on all shots')
			dur += x.cut_duration
		return int(dur)

	def fetch_master_versions(self, step='date',
	                          columns = None,
	                          inject = True,
	                          inject_thumbnail = False,
	                          caller = ''):
		caller += 'ShotList.fetch_master_versions > '
		args = locals().copy(); args.pop('self')
		import qshot.gui.readers as rd
		return rd.add_latest_version_to_shots(shots=self, **args)


class MovieEntity(_entities.MovieEntity):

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


class MovieList(_entities.MovieList):
	def set_movie_info(self):
		"""Uses MediaInfo to store various information about the movies in list.
		Same as ``api.movie.set_movie_info``."""
		import movie
		movie.set_movie_info(self)

# VERSION ENITY
"""


		# type: (None) -> list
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
"""

class PlayItemList(_entities.PlayItemList):
	@property
	def linked_shots(self):
		# type: () -> ShotList
		"""
		PlayList items are usually only linked to versions, but we may want to get hol
		of the shots as well.
		"""
		if hasattr(self, '_linked_shots'):
			return self._linked_shots

		version_shot_ids = {v.id: v.shot_id for v in self.versions}
		self._linked_shots = _find.find(
			'Shot', 
			id = list(version_shot_ids.values()), # oh my god i hate python 3's stupid dict view crap
			map_entity = True
		).execute()
		shots_by_id = {s.id: s for s in self._linked_shots}
		for x in self:
			x.linked_shot = shots_by_id[x.version.shot_id]
		return self._linked_shots

##class PlayItemEntity(_entities.PlayItemEntity):
##	def fetch_shots(self):
##		self


class RenderjobEntity(_entities.RenderjobEntity):
	def __repr__(self):
		text = ('<RenderjobEntity %i/%s at %s>'
                % (self.DATA['id'], self.DATA['name'],
		           str(hex(id(self)).upper().replace('X', 'x'))[0:-1]))
		return text

	if qshot.config.debug2.RENDERJOB_PRIORITY:
		@property
		def priority(self): # METHOD
			return self.DATA['priority']

		@priority.setter
		def priority(self, value):
			self.setattr('priority', value)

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
				import qshot.lib.qtemplates as qtp
				row['path_movie_resolved'] = qtp.join_rootdir(
					row['project']['path_root'], row['path_base']
				)
				if '%s' in row['path_movie_resolved']:
					row['path_movie_resolved'] = row['path_movie_resolved'] % 'mov'
		return data


class VersionEntity(_entities.VersionEntity):

	def __init__(self, *args, **kwargs):
		super(VersionEntity, self).__init__(*args, **kwargs)
		try:
			# Oh man, the n+1 to end all n+1s.
			# Setting the paths on Version initialization would bang
			# the database twice per version in order to fetch the project!
			# Before, init 2146 versions: 50 seconds
			# After: 0.7 sec
			path_data = {
				'_filetypes': self.DATA['_filetypes'],
				'path_base': self.DATA['path_base'],
				'path_movie': self.DATA['path_movie'],
				'path_root': self.DATA['path_root'],
				'step': self.DATA['step'],
				'project': {
					'path_root': ProjectCache.get(self.DATA['project_id']).path_root
				}
			}
			self.path_proxy = version_path.get_path(path_data, fullres=False)
			self.path_fullres = version_path.get_path(path_data, fullres=True)
		except Exception as err:
			print(repr(err))

	def path(self, fullres=False, splitroot=False, insert_framenumber=False):
		return version_path.get_path(
			self, fullres=fullres, splitroot=splitroot, insert_framenumber=insert_framenumber
		)
	_path2022 = path


	def edit_info(self, separator=''):
		import version
		return version.extract_edit_info(self)

##	def play(self):
##		import qshot.programs.rv.rv as qrv
##		rv = qrv.play_entity(self)
##		rv.play()


class TakeEntity(_entities.TakeEntity):
	def master_version(self):
		import take
		return take.get_master_version(self)


class TaskEntity(_entities.TaskEntity):
	@property
	def note_count(self):
		return eval(self.DATA['_note_count']) if self.DATA['_note_count'] else {}

	def __repr__(self):
		text = u'<TaskEntity {projectname}/{code}/{id}>'.format(**self.__dict__)
		if sys.version_info.major==2:
			return text.encode(errors='replace')
		else:
			return text


	@property
	def entity(self):
		link_type = self.DATA['link_type']
		if link_type== 'stupid_tasknote_hack':
			return None
		if link_type:
			return self.DATA[link_type.lower()]


##	def __init__(self, *args, **kwargs):
##		super(TaskEntity, self).__init__(*args, **kwargs)
##		self.status_name, self.status_icon, self.weight = \
##		    config_tasks.get_status_name_icon_weight(self.status)
##		self.step_icon = config_tasks.get_step_icon(self.step)
##
##	@property
##	def entity(self):
##		if self.link_type=='stupid_tasknote_hack':
##			return None
##		if self.link_type=='Asset':
##			return self.asset
##		elif self.link_type=='Sequence':
##			return self.sequence
##		elif self.link_type=='Shot':
##			return self.shot
##		else:
##			raise NotImplementedError(self.link_type)
##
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
##
##	"""Not sure where thumbnails are decoded - clean up later"""
##	@property
##	def thumbnail(self):
##		if self._thumbnail_ and isinstance('_thumbnail_', dict):
##			self._thumbnail_ = eva l(self._ thumbnail_)
##		return self._thumbnail_

"""
TASK ENTIYY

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
"""
class TaskList(_entities.TaskList):
	##_repr_columns = ['id','code','status','link_type','usernames', 'bid_days']

	def _get_work(self, inject=True):
		# Not totally sure about including this, so it's private
		from qshot.gui.readers.taskwork import inject_taskwork_data
		work = inject_taskwork_data(self[0].link_type, self, inject=inject)
		return work

	def get_step(self, step):
		return [x for x in self if x.step==step]

	def __sort_by_step(self):
		"""Sorts first by entity (same as AssetList/ShotList default sort)
		then by step weight. This is the default"""
		raise NotImplementedError

	def __sort_by_status(self):
		"""Sorts first by entity (same as AssetList/ShotList default sort)
		then by status weight"""
		raise NotImplementedError


"""
note entity

	def set_attachment(self, data):
		self._setattr('attachment', data) # version._metadata
	_set_attachment = set_attachment

	def get_attachment(self):
		if self.attachment: # version._metadata
			data = json_decode(self._metadata, force_json=False)
			return data or []
		return []
	_get_attachment = get_attachment
"""
class NoteList(_entities.NoteList):
	"""Just trying out"""

	def fetch_replies(self, connection=None):
		if not self._raw:
			return self
		notedict = dict((x['id'],x) for x in self._raw)
		connection = connection or _db.ConnectionWrapper()

		note_dict_keys = list(notedict.keys())
		replies = connection._execute_query(
			'SELECT * FROM Reply where note_id IN (%s)'\
			% ','.join(map(str, note_dict_keys))
		)

		for rep in replies:
			note = notedict[rep['note_id']]
			rep['note'] = note
			note.setdefault('replies',[])
			note['replies'].append(rep)
		return self


def dict_to_entity(entity_type, data):
	## only used by api.task - refactor you, you...
	if not isinstance(data, dict):
		raise TypeError("Which part of the term 'dict' are you struggling with?")
	klass = ENTITY_CLASSES[entity_type][1]
	entity = klass(data)
	return entity

def _get_class(entity_type, entitylist=True):
	if entity_type in ENTITY_CLASSES:
		listclass, entityclass = ENTITY_CLASSES[entity_type]
	else:
		listclass, entityclass = EntityList, Entity
	if entitylist:
		return listclass or EntityList
	else:
		return entityclass or Entity




ENTITY_CLASSES = {}
__all__ = ['ENTITY_CLASSES']

for k, v in globals().copy().items():
	if hasattr(v, '_entity_type_'):
		ENTITY_CLASSES.setdefault(v._entity_type_, [None, None])
		__all__.append(v.__name__)
		if k.endswith('List'):
			ENTITY_CLASSES[v._entity_type_][0] = v
		else:
			ENTITY_CLASSES[v._entity_type_][1] = v

# Tell each EntityList subclass which Entity subclass to use, and vice versa
for _x, (_elist, _ent) in ENTITY_CLASSES.items():
	_elist.__entity_class__   = _ent
	_ent.__entitylist_class__ = _elist

__all__ = sorted(__all__)