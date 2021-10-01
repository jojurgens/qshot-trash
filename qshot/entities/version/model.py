# -*- coding: utf-8-*-

import os

try:
	import sqlalchemy
except ImportError:
	# Fuck this, just hard code it
	sys.path.append(r'C:\qvisten_pipeline\qshot_testing\qshot_3_0_pyside2\external\sqlalchemy')
	import sqlalchemy

from sqlalchemy import not_ as _not, or_ as _or, and_ as _and
from sqlalchemy.orm import deferred as _DEFERRED
import qshot
import qshot.config as CONFIG
from qshot.sql import capitalize as cap
import qshot.sql._sqlalchemy_imports as sq
import qshot.lib.qpath as _qpath
import qshot.sql.base as _base
from qshot import loggers


class Version(_base.EntityBase, _base.DeclarativeBase,
              _base.ProjectLink_mixin,
              _base.Thumbnail_mixin):
	__tablename__ = cap('Version')
	_auto_set_code = False
	_force_project = False

	# todo: why isnt't this unicode
	name      = sq.Column(sq.VARCHAR(64))
	shotname  = sq.Column(sq.VARCHAR(64), info={'no_events': True})
	seqname   = sq.Column(sq.VARCHAR(64), info={'no_events': True})
	step      = sq.Column(sq.String(16), default='')
	version_number =sq.Column(sq.Integer, default=0)
	master    = sq.Column(sq.Boolean, default=False, info={'no_events': True})
	layer     = sq.Column(sq.String(64), default='')
	status    = sq.Column(sq.String(16), default='')
	current   = _DEFERRED(sq.Column(sq.Boolean))
	source_in = sq.Column(sq.Integer)
	source_out= sq.Column(sq.Integer)
	head      = sq.Column(sq.Integer)
	tail      = sq.Column(sq.Integer)
	length    = sq.Column(sq.Integer)
	rotate    = sq.Column(sq.Integer)
	# movie     = sq.Column(sq.Boolean, default=False) no dont, thats a link to movie table

	#has_proxy   = sq.Column(sq.Boolean, default=False)
	#has_fullres = sq.Column(sq.Boolean, default=False)
	#has_dnxhd   = sq.Column(sq.Boolean, default=False)
	#has_fullres = sq.Column(sq.Boolean, default=False)

	path_root = sq.Column(sq.VARCHAR(256))
	path_base = sq.Column(sq.VARCHAR(256))
	path_movie = sq.Column(sq.VARCHAR(256))
	#movie_path = sq.Column(sq.VARCHAR(320), info={'no_events': True}, default='')

	audio        = sq.Column(sq.String(128))
	audio_offset = sq.Column(sq.Integer, nullable=True)

	oldest    = sq.Column(sq.DateTime)
	newest    = sq.Column(sq.DateTime)
	date_proxy   = sq.Column(sq.DateTime)
	date_fullres = sq.Column(sq.DateTime)
	#date_dnxhd   = sq.Column(sq.DateTime)
	#date_h264    = sq.Column(sq.DateTime)
	movie_date   = sq.Column(sq.DateTime)
	movie_outdated = sq.Column(sq.Boolean)
	#days      = sq.Column(sq.Integer)
	#age_difference= sq.Column(sq.Integer) # defer
	size      = sq.Column(sq.Integer)# defer

	#equal_length = _DEFERRED(sq.Column(sq.Boolean))
	#overshoot    = _DEFERRED(sq.Column(sq.Boolean))

	comment    = sq.Column(sq.VARCHAR(2048))
	tagstr     = sq.Column(sq.Unicode(512), default=u'')
	_filetypes      = sq.Column(sq.String(32),  info={'join':   ','})
	#_id_passes      = sq.Column(sq.VARCHAR(512), info={'join':  ',', 'no_events': True})
	_render_passes  = sq.Column(sq.VARCHAR(512), info={'join':  ',', 'no_events': True})
	_errors         = sq.Column(sq.VARCHAR(512), info={'join': ';;', 'no_events': True})
	_metadata       = sq.Column(sq.VARCHAR(6666), info={'no_events': True, 'eval': 'dict'})
	missing_frameranges = sq.Column(sq.String(1000))
	blast_version   = sq.Column(sq.Integer, default=0)

	_duplicate = {
	    'exclude': ['id','created_at','created_by_id','created_by_str',
	                'updated_at','updated_by_id','updated_by_str',],
	    'merge': [],
	    'anytrue': []}

	_log = loggers.getLogger('qshot.entities.version.model.Version')

	def __init__(self, code='', path_root='', path_base='', **kwargs):
		loc = locals().copy();del(loc['self'],loc['kwargs']);loc.update(kwargs)
##		try:
##			self._log.debug(unicode(loc)) # unicode!
##		except:
##			self._log.debug('%s.__init__(?)' % self.__class__.__name__)
		if path_root and not isinstance(path_root, basestring):
			raise TypeError('path_root (second argument)')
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

##		kwargs['modified'] = kwargs.get('modified_datetime')
##		super(Version, self).__init__(_dont_set_code=True, **kwargs)


	def get(self, key, default=qshot._NO_VALUE):
		if key=='missing':
			# temp hack for backwards compatibility
			return self._missing_frames in (None, '')
		if default==qshot._NO_VALUE:
			return self.__dict__[key]
		return self.__dict__.get(key, default)


	@classmethod
	def get_name_from_path(cls, path=None):
		'''Default when setting name is to use the main path of the filename,
		followed by the parent folder. This way, ``/shot1/render/v001/shot1.#.exr``
		becomes ``shot1-v001``.
		''' # todo: is this used?
		import qshot.config.naming as qname
		return qname.get_versionname_from_path(path)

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
		self._log.debug("Version._set_duration(%s, %s) >  %s" % (source_in, source_out, self.length))

	if 1:
		def pathXX(self, fullres=False, splitroot=False):
			# todo: misc overriding project root location though env vars
			if not self.project:
				return ''
			project_root = self.project.path_root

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
			if qshot.DEBUGMODE:
				import qshot.projectpaths.version_path as version_path
				result2 = version_path.get_path(self, fullres=fullres,
												splitroot=splitroot,
												take_proxy=None)
				if splitroot:
					assert result2 == project_root, result
				else:
					assert result2 == result

			if splitroot:
				return project_root, result
			else:
				return result

	@property
	def errors(self):
		return _extract_error_list(self)

	@property
	def filetypes(self):
		return self._filetypes and self._filetypes.split(',') or []

	@filetypes.setter
	def filetypes(self, value):
		if not value:
			self._filetypes = ''
		else:
			filetypes = self._filetypes.split(',')
			# order iletypes in a standardized way
			types = ['mov'] if 'mov' in filetypes else []
			if 'exr' in filetypes:
				types.append('exr')
			for ft in value:
				if ft not in types:
					types.append(ft)
		filetypestring =  ','.join(types)
		if filetypestring != self._filetypes:
			self._filetypes = filetypestring

	@property
	def passes(self): #  todo: call it passes or render_passes or renderpasses
		return self._render_passes and self._render_passes.split(',') or []

	@property
	def parent(self):
		path = self.pathXX()
		if path:
			return _qpath.Path(path).parent or ''

	def extract(self, extract_thumbnails=True):
		import qshot.projectpaths.version_path as vpath
		data = super(Version, self).extract(extract_thumbnails)
		data.update({
			'path_fullres': vpath.get_path(self, fullres=True), # deprecate pathXX()
			'path_proxy':   vpath.get_path(self, fullres=False), # deprecate pathXX()
			'filetypes':    self._filetypes and self._filetypes.split(',') or [],
			'errors':       self.errors,
			'__i3oi230j':   '2jseikwj',
			'render_passes':self._render_passes and self._render_passes.split(',') or []})
		return data


def _extract_error_list(version):
	if not version['_errors']:
		return []
	err = sorted(version['_errors'].split(';;'))
	for i, e in enumerate(err):
		if e.startswith(qshot.constants.TAG_SEPARATOR):
			err[i] = e[3:]
	return err

def pathXX_deprecated(version, fullres=False):
	if not version['project']:
		qshot.RAISE_HELL('Version.project')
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
