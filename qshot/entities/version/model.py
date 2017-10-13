# -*- coding: utf-8-*-

import os
import sqlalchemy
from sqlalchemy import not_ as _not, or_ as _or, and_ as _and
import qshot
import qshot.config as CONFIG
from qshot.sql import whore
import qshot.sql._sqlalchemy_imports as sq
import qshot.lib.qpath as _qpath
import qshot.sql.base as _base
import qshot.loggers

##import qconfig as qenv
##_ROOT_FEATURE = '%s/' % qenv.getenv('FEATURE', True).replace('\\','/')


class Version(_base.EntityBase, _base.DeclarativeBase,
              _base.ProjectLink_mixin,
              _base.Thumbnail_mixin):
	__tablename__ = whore('Version')
	_auto_set_code = False
	_force_project = False

##	_ROOT_FEATURE = _ROOT_FEATURE

	# todo: why isnt't this unicode
	name      = sq.Column(sq.VARCHAR(64))
	shotname  = sq.Column(sq.VARCHAR(64), info={'no_events': True})
	seqname   = sq.Column(sq.VARCHAR(64), info={'no_events': True})
	step      = sq.Column(sq.String(16), default='')
	master    = sq.Column(sq.Boolean, default=False, info={'no_events': True})
	layer     = sq.Column(sq.String(64), default='')
	status    = sq.Column(sq.String(16), default='')
	current   = sq.Column(sq.Boolean)
	source_in = sq.Column(sq.Integer)
	source_out= sq.Column(sq.Integer)
	length    = sq.Column(sq.Integer)
	rotate    = sq.Column(sq.Integer)

	path_root = sq.Column(sq.VARCHAR(256))
	path_base = sq.Column(sq.VARCHAR(256))
	#_thumbnail = sq.Column(sq.VARCHAR(1000), info={'no_events': True})
	movie_path = sq.Column(sq.VARCHAR(320), info={'no_events': True}, default='')

	audio        = sq.Column(sq.String(128))
	audio_offset = sq.Column(sq.Integer, nullable=True)

	oldest    = sq.Column(sq.DateTime)
	newest    = sq.Column(sq.DateTime)
	days      = sq.Column(sq.Integer)
	age_difference= sq.Column(sq.Integer) # defer
	size      = sq.Column(sq.Integer)# defer

	equal_length = sq.deferred(sq.Column(sq.Boolean))
	overshoot    = sq.deferred(sq.Column(sq.Boolean))

	comment    = sq.Column(sq.VARCHAR(2048))
	tagstr     = sq.Column(sq.Unicode(512), default=u'')
	_filetypes      = sq.Column(sq.String(32),  info={'join':   ',', 'no_events': True})
	_id_passes      = sq.Column(sq.VARCHAR(512), info={'join':  ',', 'no_events': True})
	_render_passes  = sq.Column(sq.VARCHAR(512), info={'join':  ',', 'no_events': True})
	_errors         = sq.Column(sq.VARCHAR(512), info={'join': ';;', 'no_events': True})
	_metadata = sq.deferred(sq.Column(sq.VARCHAR(1000),
	                                  info={'no_events': True, 'eval': 'dict'}))
	missing_frameranges = sq.Column(sq.String(1000))


	_duplicate = {
	    'exclude': ['id','created_at','created_by_id','created_by_str',
	                'updated_at','updated_by_id','updated_by_str',],
	    'merge': [],
	    'anytrue': []}

	__debug = qshot.loggers.register_logger('qshot.entities.version.model.Version').debug


	def __init__(self, code='', path_root='', path_base='', **kwargs):
		loc = locals().copy();del(loc['self'],loc['kwargs']);loc.update(kwargs)
##		try:
##			self.__debug(unicode(loc)) # unicode!
##		except:
##			self.__debug('%s.__init__(?)' % self.__class__.__name__)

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


	def get(self, key, default=qshot.NO_VALUE):
		if key=='missing':
			# temp hack for backwards compatibility
			return self._missing_frames in (None, '')
		if default==qshot.NO_VALUE:
			return self.__dict__[key]
		return self.__dict__.get(key, default)


	@classmethod
	def get_name_from_path(cls, path=None):
		'''Default when setting name is to use the main path of the filename,
		followed by the parent folder. This way, ``/shot1/render/v001/shot1.#.exr``
		becomes ``shot1-v001``.
		''' # todo: is this used?
		import qconfig.naming as qname
		return qname.get_versionname_from_path(path)

##	@classmethod
##	def get_main_path(cls, path=None):
##		'''Default when setting name is to use the main path of the filename,
##		followed by the parent folder. This way, ``/shot1/render/v001/shot1.#.exr``
##		becomes ``shot1-v001``.
##		''' # todo: is this used?
##		#return qconfig.naming.get_version code_from_path(path)
##		_qpath.Path(path).parent.str.split(':/')[-1]


	@sq.orm.validates('shots') # huh?
	def _validate_shots(self, key, value):
		if not self.project and value:
			if isinstance(value, Shot):
				self.project = value.project
			else:
				self.project = value[0].project
		return value

	@sq.orm.validates('shot')
	def _validate_shot(self, key, value):
		if value:
			self.shotname = value.code
		else:
			self.shotname = ''
		return value

	@sq.orm.validates('sequence')
	def _validate_sequence(self, key, value):
		if value:
			self.seqname = value.code
		else:
			self.seqname = ''
		return value

	@sq.orm.validates('source_in')
	def _validate_source_in(self, key, value):
		self._set_duration(source_in=value)
		return value

	@sq.orm.validates('source_out')
	def _validate_source_out(self, key, value):
		self._set_duration(source_out=value)
		return value

	@sq.orm.validates('step')
	def _validate_source_out(self, key, value):
		"""
		Some versions are assigned 'STEP' as step value, when Qshot cant
		figure out what step to use. Auto rename the Version.code value as well
		when setting the correct step"""
		if value!='STEP' and self.step=='STEP' and 'STEP' in self.code:
			self.code = self.code.replace('STEP', value)
		return value

	def _set_duration(self, source_in=None, source_out=None):
		source_in  = source_in  or self.source_in
		source_out = source_out or self.source_out

		if source_in is not None and source_out is not None:
			if (source_in, source_out) == (0,0):
				duration = 0
			else:
				duration = source_out - source_in + 1
			if self.length != duration:
				self.length = duration
		else:
			self.length = None


	@classmethod
	def find(cls, *filters, **kwargs):
		import sqlalchemy.sql.expression
		if not all([isinstance(f, (sqlalchemy.sql.expression._BinaryExpression,
		                           sqlalchemy.sql.elements.BooleanClauseList)) for f in filters]):
			raise TypeError('Expected sqlalchemy _BinaryExpression or BooleanClauseList')
		return super(Version, cls).find(*filters, **kwargs)


	if CONFIG.VERSION_PATHXX_SPLIT_ROOT:
		def pathXX(self, fullres=False, splitroot=False):
			# todo: misc overriding project root location though env vars
			if not self.project:
				return ''
			project_root = self.project.path_root
			if self.path_root and self.projectname=='solan2' \
			   and 'animatic' in self.path_root:
				#2014-08-20 solan hack
				project_root = self.path_root

			if self.path_root and self.projectname=='solan2' \
			   and self.path_base and (self.path_base.startswith('//')
				                       or self.path_base.startswith('\\\\')):
				# local_shooting HACK - oh man, how ugly
				project_root = ''

			if not self.path_base:
				return ''

			if ':' in self.path_base:
				path = self.path_base
			else:
				if splitroot:
					path = self.path_base
				else:
					path = os.path.normpath(os.path.join(project_root, self.path_base))

			# 2016-02-18 - this needs fixing other places too im sure
			# If fullres is True but now exr/dpx exists, OBVIOUSLY we will return the lowres
			BOING = 0
			if fullres:
				if 'dpx' in self._filetypes:
					result = path[:-2]+'dpx'; BOING=1
				elif 'exr' in self._filetypes:
					result = path[:-2]+'exr'; BOING=2
				elif 'tif' in self._filetypes:
					result = path[:-2]+'tif'; BOING=3
				else:
					result = path # error!
			elif 'jpg' in self._filetypes:
				result = path[:-2]+'jpg'; BOING=4
			elif 'jpeg' in self._filetypes:
				result = path[:-2]+'jpeg'; BOING=5
			elif 'png' in self._filetypes:
				result = path[:-2]+'png'; BOING=6
			elif self._filetypes:
				# couldnt find any proxy image format; just use whatever is there
				# todo: what if there are several fullres formats - exr AND dpx
				result = path[:-2] + self.filetypes[0]; BOING=7
			else:
				result = ''; BOING=8

			if not result.startswith('\\'):
				result = result.replace('\\','/')

			if splitroot:
				return project_root, result
			else:
				return result
	else:
		def pathXX(self, fullres=False):
			# todo: misc overriding project root location though env vars
			if not self.project:
				return ''
			project_root = self.project.path_root
			if self.path_root and self.projectname=='solan2' \
			   and 'animatic' in self.path_root:
				#2014-08-20 solan hack
				project_root = self.path_root

			if self.path_root and self.projectname=='solan2' \
			   and self.path_base and (self.path_base.startswith('//')
				                       or self.path_base.startswith('\\\\')):
				# local_shooting HACK - oh man, how ugly
				project_root = ''

			if not self.path_base:
				return ''

			if ':' in self.path_base:
				path = self.path_base
			else:
				path = os.path.normpath(os.path.join(project_root, self.path_base))

			if fullres:
				if 'dpx' in self._filetypes:
					return path[:-2]+'dpx'
				elif 'exr' in self._filetypes:
					return path[:-2]+'exr'

			# 2016-02-18 - this needs fixing other places too im sure
			# If fullres is True but now exr/dpx exists, OBVIOUSLY we will return the lowres
			if 'jpg' in self._filetypes:
				return path[:-2]+'jpg'
			elif 'jpeg' in self._filetypes:
				return path[:-2]+'jpeg'
			elif 'png' in self._filetypes:
				return path[:-2]+'png'
			elif self._filetypes:
				# couldnt find any proxy image format; just use whatever is there
				# todo: what if there are several fullres formats - exr AND dpx
				return path[:-2]+self.filetypes[0]

			return ''

	@property
	def errors(self):
		return _extract_error_list(self)

	@property
	def filetypes(self):
		return self._filetypes and self._filetypes.split(',') or []
	@property
	def id_passes(self):
		return self._id_passes and self._id_passes.split(',') or []
	@property
	def passes(self): #  todo: call it passes or render_passes or renderpasses
		return self._render_passes and self._render_passes.split(',') or []

	@property
	def parent(self):
		path = self.pathXX()
		if path:
			return _qpath.Path(path).parent or ''

	def extract(self, extract_thumbnails=True):
		data = super(Version, self).extract(extract_thumbnails)
		data.update({
			'path_fullres': self.pathXX(True), # hmm
			'path_proxy':   self.pathXX(False),
			#'parent':       self.parent,
			'filetypes':    self._filetypes and self._filetypes.split(',') or [],
			'errors':       self.errors,
			'id_passes':    self._id_passes and self._id_passes.split(',') or [],
			'__i3oi230j':   '2jseikwj',
			'render_passes':self._render_passes and self._render_passes.split(',') or []})
		return data


def _extract_error_list(version):
	if not version['_errors']:
		return []
	err = sorted(version['_errors'].split(';;'))
	for i, e in enumerate(err):
		if e.startswith('#'):
			err[i] = e[3:]
	return err

"""
def pathXX(self, fullres=False):
    # todo: misc overriding project root location though env vars
    if not self.project:
        return ''
    project_root = self.project.path_root
    if self.path_root and self.projectname=='solan2' \
       and 'animatic' in self.path_root:
        #2014-08-20 solan hack
        project_root = self.path_root

    if self.path_root and self.projectname=='solan2' \
       and self.path_base and (self.path_base.startswith('//')
                               or self.path_base.startswith('\\\\')):
        # local_shooting HACK - oh man, how ugly
        project_root = ''

    if not self.path_base:
        return ''

    if ':' in self.path_base:
        path = self.path_base
    else:
        path = os.path.normpath(os.path.join(project_root, self.path_base))

    splitext = os.path.splitext(path)[0] + '.'
    if fullres:
        if 'dpx' in self._filetypes:
            return splitext+'dpx'
        if 'exr' in self._filetypes:
            return splitext+'exr'

    elif 'jpg' in self._filetypes:
        return splitext + 'jpg'
    elif 'jpeg' in self._filetypes:
        return splitext + 'jpeg'
    elif 'png' in self._filetypes:
        return splitext + 'png'
    elif self._filetypes:
        # couldnt find any proxy image format; just use whatever is there
        # todo: what if there are several fullres formats - exr AND dpx
        return splitext + self.filetypes[0]

    return ''
"""


def pathXX(version, fullres=False):
	if not version['project']:
		raise KeyError('Version.project')
	project_root = version['project']['path_root']
	if not version['path_base']:
		return ''

	if ':' in version['path_base']:
		path = version['path_base']
	else:
		path = os.path.normpath(os.path.join(project_root, version['path_base']))

	if fullres:
		if 'dpx' in version['_filetypes']:
			return path[:-2]+'dpx'
		if 'exr' in version['_filetypes']:
			return path[:-2]+'exr'
	elif 'jpg' in version['_filetypes']:
		return path[:-2]+'jpg'
	elif 'jpeg' in version['_filetypes']:
		return path[:-2]+'jpeg'
	elif 'png' in version['_filetypes']:
		return path[:-2]+'png'
	elif version['_filetypes']:
		version['_filetypes'].split(',')[0]
		# couldnt find any proxy image format; just use whatever is there
		# todo: what if there are several fullres formats - exr AND dpx
		return path[:-2]+version['_filetypes'].split(',')[0]

	return ''
