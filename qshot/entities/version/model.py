# -*- coding: utf-8-*-
import os

import sqlalchemy

from sqlalchemy import not_ as _not, or_ as _or, and_ as _and
from sqlalchemy.orm import deferred as _DEFERRED
import qshot
from qshot import Path
import qshot.config as CONFIG
from qshot.sql.helpers import _capitalize as cap
import qshot.sql._sqlalchemy_imports as sq
import qshot.sql.helpers as sqh
import qshot.sql.base as _base
from qshot import loggers
from qshot.qsix import basestring

from qshot.sql import database
_dbconf = database.DatabaseConfig()
if not _dbconf._inited:
	_dbconf._init_database()

if qshot.TYPE_CHECKING:
	from sqlalchemy.orm.attributes import InstrumentedAttribute
	from datetime import datetime

_no_events = {'info': {'no_events': True}}
_with_events = {}
class Version(_base.EntityBase, _base.DeclarativeBase,
              _base.ProjectLink_mixin,
              _base.Thumbnail_mixin):
	__tablename__ = cap('Version')
	_auto_set_code = False
	_force_project = False

	name            = sq.Column(sq.VARCHAR(64), **_with_events)            # type: str      | InstrumentedAttribute
	shotname        = sq.Column(sq.VARCHAR(64), **_no_events)              # type: str      | InstrumentedAttribute
	seqname         = sq.Column(sq.VARCHAR(64), **_no_events)              # type: str      | InstrumentedAttribute
	step            = sq.Column(sq.String(16), default='', **_no_events)   # type: str      | InstrumentedAttribute
	version_number  = sq.Column(sq.Integer, default=0, **_no_events)       # type: int      | InstrumentedAttribute
	master          = sq.Column(sq.Boolean, default=False, **_no_events)   # type: bool     | InstrumentedAttribute
	layer           = sq.Column(sq.String(64), default='', **_no_events)   # type: str      | InstrumentedAttribute
	status          = sq.Column(sq.String(16), default='', **_with_events) # type: str      | InstrumentedAttribute
	current         = _DEFERRED(sq.Column(sq.Boolean), **_with_events)     # type: bool     | InstrumentedAttribute
	source_in       = sq.Column(sq.Integer, **_no_events)                  # type: int      | InstrumentedAttribute
	source_out      = sq.Column(sq.Integer, **_no_events)                  # type: int      | InstrumentedAttribute
	head            = sq.Column(sq.Integer, **_no_events)                  # type: int      | InstrumentedAttribute
	tail            = sq.Column(sq.Integer, **_no_events)                  # type: int      | InstrumentedAttribute
	length          = sq.Column(sq.Integer, **_no_events)                  # type: int      | InstrumentedAttribute
	rotate          = sq.Column(sq.Integer, **_no_events)                  # type: int      | InstrumentedAttribute
	width           = sq.Column(sq.Integer, default=0, **_no_events)       # type: int      | InstrumentedAttribute
	height          = sq.Column(sq.Integer, default=0, **_no_events)       # type: int      | InstrumentedAttribute
	deep            = sq.Column(sq.Boolean, default=False, **_no_events)   # type: bool     | InstrumentedAttribute

	path_root       = sq.Column(sq.VARCHAR(256), **_with_events)           # type: str      | InstrumentedAttribute
	path_base       = sq.Column(sq.VARCHAR(256), **_with_events)           # type: str      | InstrumentedAttribute
	path_movie      = sq.Column(sq.VARCHAR(256), **_no_events)             # type: str      | InstrumentedAttribute
	audio           = sq.Column(sq.String(128), **_no_events)              # type: str      | InstrumentedAttribute
	audio_offset    = sq.Column(sq.Integer, **_no_events)                  # type: int      | InstrumentedAttribute

	oldest          = sq.Column(sq.DateTime, **_no_events)                 # type: datetime | InstrumentedAttribute
	newest          = sq.Column(sq.DateTime, **_no_events)                 # type: datetime | InstrumentedAttribute
	size            = sq.Column(sq.Integer, **_no_events)                  # type: int      | InstrumentedAttribute

	# Tooo much of a good thing:
	date_proxy      = sq.Column(sq.DateTime, **_no_events)                 # type: datetime | InstrumentedAttribute
	date_fullres    = sq.Column(sq.DateTime, **_no_events)                 # type: datetime | InstrumentedAttribute
	date_dnxhd      = sq.Column(sq.DateTime, **_no_events)                 # type: datetime | InstrumentedAttribute
	date_h264       = sq.Column(sq.DateTime, **_no_events)                 # type: datetime | InstrumentedAttribute
	movie_date      = sq.Column(sq.DateTime, **_no_events)                 # type: datetime | InstrumentedAttribute
	has_proxy       = sq.Column(sq.Boolean, **_no_events)                  # type: bool     | InstrumentedAttribute
	has_fullres     = sq.Column(sq.Boolean, **_no_events)                  # type: bool     | InstrumentedAttribute
	has_dnxhd       = sq.Column(sq.Boolean, **_no_events)                  # type: bool     | InstrumentedAttribute
	has_h264        = sq.Column(sq.Boolean, **_no_events)                  # type: bool     | InstrumentedAttribute
	blast_version   = sq.Column(sq.Integer, **_no_events)                  # type: int      | InstrumentedAttribute
	movie_outdated  = sq.Column(sq.Boolean, **_no_events)                  # type: bool     | InstrumentedAttribute

	comment         = sq.Column(sq.VARCHAR(2048), **_with_events)          # type: str      | InstrumentedAttribute
	tagstr          = sq.Column(sq.Unicode(512),
	                            default=u'', **_with_events)               # type: str      | InstrumentedAttribute
	_filetypes      = sq.Column(sq.String(32),
								info={'join': ',', 'no_events': True})     # type: str      | InstrumentedAttribute
	_render_passes  = sq.Column(sq.VARCHAR(1000),
	                            info={'join': ',', 'no_events': True})     # type: str      | InstrumentedAttribute
	_errors         = sq.Column(sq.VARCHAR(512),
	                            info={'join': ';;', 'no_events': True})    # type: str      | InstrumentedAttribute
	_metadata       = sq.Column(sq.VARCHAR(6666), **_no_events)            # type: str      | InstrumentedAttribute
	missing_frameranges = sq.Column(sq.String(1000), **_no_events)         # type: str      | InstrumentedAttribute
	blast_version   = sq.Column(sq.Integer, default=0, **_no_events)       # type: int      | InstrumentedAttribute
	_duplicate = {
	    'exclude': ['id','created_at','created_by_id','created_by_str',
	                'updated_at','updated_by_id','updated_by_str',],
	    'merge': [],
	    'anytrue': []}

	_log = loggers.getLogger('qshot.entities.version.model.Version')

	def __init__(self, code='', path_root='', path_base='', **kwargs):
		loc = locals().copy()
		[loc.pop(k, '') for k in ('self', 'kwargs', '__class__')]
		loc.update(kwargs)
##		try:
##			self._log.debug(unicode(loc)) # unicode!
##		except:
##			self._log.debug('%s.__init__(?)' % self.__class__.__name__)
		if path_root and not isinstance(path_root, basestring):
			raise TypeError('path_root (second argument)')
		super(Version, self).__init__(**loc)

		column_names = list(self.columns().keys())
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
		'''
		path = Path(path)
		version_name = path.parent.name
		if '#' in path:
			imseq_name = path.name.str.split('.#')[0].split('#')[0]
		elif '%' in path:
			imseq_name = path.name.str.split('.%')[0].split('%')[0]
		else:
			imseq_name = path.name.splitnum()[0][:-1]

		if '_'+version_name in imseq_name:
			imseq_name = imseq_name.replace('_'+version_name,'')
		if '-'+version_name in imseq_name:
			imseq_name = imseq_name.replace('-'+version_name,'')


		return '%s-%s' % (imseq_name, version_name)

	@sq.orm.validates('_metadata') # version._metadata
	def _validate_metadata(self, key, value):
		text = sqh.json_encode(value)
		return text

	def set_metadata(self, data):
		self._metadata = data # version._metadata
	_version_set_metadata = set_metadata

	def get_metadata(self):
		if self._metadata: # version._metadata
			data = sqh.json_decode(self._metadata) # version._metadata
			if data=={'JSON': True}:
				return {}
			return data
		return {}
	_version_get_metadata = get_metadata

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

	def path(self, fullres=False, splitroot=False, insert_framenumber=False):
		import qshot.filesys.version_path as version_path
		return version_path.get_path(self, fullres=fullres, splitroot=splitroot,
									 insert_framenumber=insert_framenumber)
	_path2022 = path

	def pathXX(self, *x, **xx):
		qshot.RAISE_HELL('Very deprecated')
		qshot.report_message("Someone is calling ugly old Version.pathXX() on %s" % qshot._entity_hash(self))
		return self.path(*x, **xx)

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
		filetypestring =  ','.join([t.strip() for t in types if t.strip()])
		if filetypestring != self._filetypes:
			self._filetypes = filetypestring

	@property
	def passes(self):
		#  todo: name this `passes` or `render_passes` or `renderpasses`
		# Tried deprecating this, but qnuke/qread needs it!
		return self._render_passes and self._render_passes.split(',') or []

	@property
	def parent(self):
		# Probably deprecated, but not taking any chanses with qnuke/qread
		path = self.path()
		if path:
			return Path(path).parent or ''

	def extract(self, extract_thumbnails=True):
		import qshot.filesys.version_path as vpath
		data = super(Version, self).extract(extract_thumbnails)
		data.update({
			'path_fullres': vpath.get_path(self, fullres=True),
			'path_proxy':   vpath.get_path(self, fullres=False),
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
