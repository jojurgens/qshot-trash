# @sx
import os
import sqlalchemy
from sqlalchemy import not_, or_, and_
import qshot.sql._sqlalchemy_imports as sq
import qshot.lib.qpath as _qpath
import qshot.sql.base as _base
import qshot.loggers

import qconfig.environment.environment as qenv
_ROOT_FEATURE = '%s/' % qenv.getenv('FEATURE', True).replace('\\','/')


"""
/*
TRUNCATE TABLE `qshot3`.`x_version_media`;
TRUNCATE TABLE `qshot3`.`x_shot_version`;
TRUNCATE TABLE `qshot3`.`version`;
TRUNCATE TABLE `qshot3`.`media`;
*/
"""

class Version(_base.EntityBase, _base.DeclarativeBase, _base.ProjectLink_mixin):
	__tablename__ = 'Version'
	_auto_set_code = False
	_force_project = False

	_ROOT_FEATURE = _ROOT_FEATURE

	# todo: why isnt't this unicode
	name      = sq.Column(sq.VARCHAR(64))
	step      = sq.Column(sq.String(8))
	status    = sq.Column(sq.String(16))
	current   = sq.Column(sq.Boolean)
	source_in = sq.Column(sq.Integer)
	source_out= sq.Column(sq.Integer)
	length    = sq.Column(sq.Integer)

	path_root = sq.Column(sq.VARCHAR(256))
	path_base = sq.Column(sq.VARCHAR(256))

	oldest    = sq.Column(sq.DateTime)
	newest    = sq.Column(sq.DateTime)
	days      = sq.Column(sq.Integer)
	age_difference= sq.Column(sq.Integer)
	size      = sq.Column(sq.Integer)

	equal_length = sq.Column(sq.Boolean)
	overshoot    = sq.Column(sq.Boolean)

	MOVIE = sq.Column(sq.VARCHAR(320))
	MOVIE_DATE = sq.Column(sq.DateTime)

	__debug = qshot.loggers.register_logger('qshot.entities.version.model.Version').debug


	#_path           = sq.Column(sq.VARCHAR(256))
	_filetypes      = sq.Column(sq.String(32),  info={'join': ','})
	_id_passes      = sq.Column(sq.VARCHAR(512), info={'join': ','})
	_render_passes  = sq.Column(sq.VARCHAR(512), info={'join': ','})
	_errors         = sq.Column(sq.VARCHAR(2048), info={'join': ';;'})

	#_missing_frames = sq.Column(sq.String(2048), info={'join': ','})
	missing_frameranges = sq.Column(sq.String(2048))


	def __init__(self, code='', path_root='', path_base='', **kwargs):
		loc = locals().copy();del(loc['self'],loc['kwargs']);loc.update(kwargs)
		self.__debug(str(loc))
		super(Version, self).__init__(**loc)

		column_names = self.columns().keys()
		self.code, self.path_root, self.path_base = code, path_root, path_base

		if not code:
			try:
				self.code = self.get_name_from_path(path_base)
			except:
				# failed to extract code. Don't do anything about that now,
				# as user may still set the code manually. We'll raise when
				# committing if code is still missing
				pass

		for k in [c for c in column_names if c.startswith('_')]:
			pretty_name = k[1:]
			if k in kwargs and pretty_name in kwargs:
				raise ValueError("cannot pass both '%s' and '%s'")
			elif pretty_name in kwargs:
				kwargs[k] = kwargs[pretty_name]

		kwargs['modified'] = kwargs.get('modified_datetime')

		super(Version, self).__init__(_dont_set_code=True, **kwargs)


	def get(self, key, default=-666666666):
		if key=='missing':
			# temp hack for backwards compatibility
			return self._missing_frames in (None, '')
		if default==-666666666:
			return self.__dict__[key]
		return self.__dict__.get(key, default)


	@classmethod
	def get_name_from_path(cls, path=None):
		'''Default when setting name is to use the main path of the filename,
		followed by the parent folder. This way, ``/shot1/render/v001/shot1.#.exr``
		becomes ``shot1-v001``.
		'''
		import qconfig.naming
		return qconfig.naming.get_versionname_from_path(path)

	@classmethod
	def get_main_path(cls, path=None):
		'''Default when setting name is to use the main path of the filename,
		followed by the parent folder. This way, ``/shot1/render/v001/shot1.#.exr``
		becomes ``shot1-v001``.
		'''
		#return qconfig.naming.get_version code_from_path(path)
		_qpath.Path(path).parent.str.split(':/')[-1]


##	@sq.orm.validates('_path')
##	def _validate_path(self, key, value):
##		self.main_path = self.get_main_path(value)
##		if not self.code:
##			self.code = self.get_name_from_path(value)
##		return value


	@sq.orm.validates('shots')
	def _validate_shots(self, key, value):
		if not self.project and value:
			if isinstance(value, Shot):
				self.project = value.project
			else:
				self.project = value[0].project
		return value

	@classmethod
	def find(cls, *filters):
		import sqlalchemy.sql.expression
		if not all([isinstance(f, sqlalchemy.sql.expression._BinaryExpression) for f in filters]):
			raise TypeError('expected sqlalchemy sql expression')
		return super(Version, cls).find(*filters)


	@classmethod
	def fancy_find(cls, shots=None, step='', status='', return_query=False, key=''):
		import qshot.sql.find as find
		return find.find_versions(shots=shots, step=step, status=status,
		                          return_query=return_query, key=key)


	#@property
	def pathXX(self, fullres=False):
		_ROOT_FEATURE = self._ROOT_FEATURE
		import os # wtf. i did, i did
		if self.path_base:
			path = os.path.normpath(os.path.join(_ROOT_FEATURE, self.path_base))
			if fullres:
				path = path[:-2]+'dpx' # solan confom hack
			else:
				path = path[:-2]+'jpeg' # solan confom hack
			return path

		return ''

	# NEED SETTERS!
##	@property
##	def missing_frames(self):
##		return self._missing_frames and map(int, self._mi.split(',')) or []

	@property
	def errors(self):
		if not self._errors:
			return []
		err = sorted(self._errors.split(';;'))
		for i, e in enumerate(err):
			if e.startswith('#'):
				err[i] = e[3:]
		return err

	@property
	def filetypes(self):
		return self._filetypes and self._filetypes.split(',') or []
	@property
	def id_passes(self):
		return self._id_passes and self._id_passes.split(',') or []
	@property
	def passes(self):
		return self._render_passes and self._render_passes.split(',') or []
##	@property
##	def versions(self):
##		return self._versions and self._versions.split(',') or []

	@property
	def parent(self):
		path = self.pathXX()
		if path:
			return _qpath.Path(path).parent or ''