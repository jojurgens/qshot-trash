from __future__ import division
from qshot.qsix import range2, basestring

import os
import datetime as dt
import qshot
import qshot.lib.helpers as h
from qshot.lib.qpath import Path
from qshot.entities.version.version_helpers import extract_version_number
from qshot.lib.qdebug import typecheck_many
from qshot import loggers
LOG = loggers.getLogger(__name__)

if qshot.TYPE_CHECKING:
	from qshot._typing import FileSequence

JPG_ALWAYS_PROXY = True

class FileSystemVersion(object):
	"""Represents a version on disk.

    The class' structure is similar to the SqlAlcchemy
    ``qshot.sql.model.Version`` class, but this only works with existing files and is completely
    independent of the database.

    Usually, we will find a collection of image sequences, sort them into versions,
    then save that to the database. From that point on, we should generally use
    the SqlAlcchemy class; not this one.

    FixMe: This overlaps with qpath.ImSeq

    When inited with ::

        FileSystemVersion(**{
          'code': 'code-notset',
         'imseqs': [<FileSequence .../char-v001/q027.0_s001.0-char-v001.%05d.exr 1001-1157>,
                    <FileSequence .../char-v001/q027.0_s001.0-char-v001.%05d.jpg 1001-1157>],
         'metadata': {'project': {'code': 'kardemommeby', 'entity_type': 'Project', 'id': 1008, 'name': 'Kardemommeby'},
                      'sequence': {'code': 'q027.0', 'entity_type': 'Sequence', 'id': 3645},
                      'shot': {'code': 'q027.0_s001.0', 'cut_in': 1001, 'cut_out': 1157, 'entity_type': 'Shot', 'id': 45182},
                      'step': 'render'},
         'name': 'name-notset',
         'placeholder': False,
         'render_passes': {},
         'requires_fullres': True,
         'requires_one_imseq_per_type': True,
         'requires_proxy': True
        })

    The resulting object will hold this data (abbreviated): ::

        {'_fullres': [<FileSequence N:/kardemommeby/feature/output/render/q027.0/shots/q027.0_s001.0/char-v001/q027.0_s001.0-char-v001.%05d.exr 1001-1157>],
        '_proxy': [<FileSequence N:/kardemommeby/feature/output/render/q027.0/shots/q027.0_s001.0/char-v001/q027.0_s001.0-char-v001.%05d.jpg 1001-1157>],
        'code': 'code-notset',
        'dates': {'age_difference': datetime.timedelta(seconds=21179),
                  'datetimes': [datetime.datetime(2022, 3, 28, 15, 3, 54),  ...], # dat eof each file
                  'newest': datetime.datetime(2022, 3, 28, 20, 34, 1),
                  'oldest': datetime.datetime(2022, 3, 28, 14, 41, 2)},
        'start': 1001, 'end': 1157,
        'errors': [],
        'filetypes': ['exr', 'jpg'],
        'imseqs': [<FileSequence N:/kardemommeby/feature/output/render/q027.0/shots/q027.0_s001.0/char-v001/q027.0_s001.0-char-v001.%05d.exr 1001-1157>,
                   <FileSequence N:/kardemommeby/feature/output/render/q027.0/shots/q027.0_s001.0/char-v001/q027.0_s001.0-char-v001.%05d.jpg 1001-1157>],
        'length': 157,
        'metadata': <same as above>, 'missing_frameranges': '', 'missing_frames': [], 'overshoot': None,
        'path_base': 'output/render/q027.0/shots/q027.0_s001.0/char-v001/q027.0_s001.0-char-v001.%05d.%s',
        'path_full': 'N:/kardemommeby/feature/output/render/q027.0/shots/q027.0_s001.0/char-v001/q027.0_s001.0-char-v001.%05d.exr',
        'path_root': Qpath('N:/kardemommeby/feature'),
        'render_passes': {},
        'size': 3304395742,
    }
	"""

	_defaults = {
	    '_fullres': [],
	    '_proxy': [],
	    'errors': [],
	    'dates': {},
	    'equal_length': None,
	    'filetypes': [],
	    'imseqs': [],
	    'missing_frameranges': '',
	    'missing_frames': [],
	    'overshoot': None,
	    'path_root': '',
	    'path_base': '',
	    'path_full': '',
	    'size': 0
	}

	def __init__(self,
	             code, # type: str
	             name = '',
	             imseqs = None, # type: list[FileSequence]
	             render_passes = None, # type: dict[str, list[FileSequence]] | None
	             placeholder = False,
	             metadata = None, # type: dict | None
	             requires_fullres = True,
	             requires_proxy = True,
	             requires_one_imseq_per_type = True):
		'''
		Initializes the FileSystemVersion instance with metadata, file sequences,
		and related properties like fullres/proxy images, etc.
		'''
		# Ensure valid FileSequence instances
		assert all(['FileSequence' in str(imq) for imq in imseqs])
		typecheck_many([
			(code, basestring), (name, basestring), (imseqs, list),
			(render_passes, dict), (placeholder, bool), (metadata, dict),
			(requires_fullres, bool), (requires_proxy, bool),
			(requires_one_imseq_per_type, bool)
		])
		if render_passes:
			for name, rpasses in render_passes.items():
				assert all(['FileSequence' in str(imq) for imq in rpasses])

		for (key, default) in self._defaults.items():
			if isinstance(default, list):
				default = []
			if isinstance(default, dict):
				default = {}
			self.__dict__[key] = default

		self.code         = code or imseqs[0].name
		self.name         = name or self.code
		self.metadata     = metadata or {}
		self.render_passes = render_passes or {}
		self.args = {
		    'requires_fullres': requires_fullres,
		    'requires_proxy': requires_proxy,
		    'requires_one_imseq_per_type': requires_one_imseq_per_type
		}

		if placeholder:
			return

		# ----------------------------------------------------------------------
		# Set beauty - fullres/proxy, date/size, framerange, etc
		self.filetypes = sorted(set([imq.filetype for imq in imseqs])) # type: list[str]
		self._set_imseq_properties(imseqs, render_passes)
		self._set_date_size_properties()
		self._set_framerange_properties()
		# TODO: self._assert_equal_length
		# TODO: self.framerange_overshoot

		if self._fullres:
			imq = self._fullres[0]
		else:
			imq = self._proxy[0]

		self.path_root = imq.path_root
		self.path_base = os.path.splitext(imq.path_base)[0] + '.%s'
		self.path_full = imq.path_full

		main_imseq = self.imseq()
		self.start = main_imseq.start
		self.end   = main_imseq.end
		self.length= main_imseq.length # hmmm, maybe get from both?

		self._detect_errors()

	def __getitem__(self, key):
		# Dict-like access to class attributes
		return self.__dict__[key]

	def __setitem__(self, key, value):
		self.__dict__[key] = value

	def __repr__(self):
		try:
			if self.path_base not in (None, '', '.%s'):
				return '<FileSystemVersion "%s" at %s>' % (self.path_base, hex(id(self)))
			else:
				path_hack = self.path_full.split('/footage/')[-1]
				return '<FileSystemVersion "%s" at %s>' % (path_hack, hex(id(self)))
		except:
			return super(FileSystemVersion, self).__repr__()

	def _detect_errors(self):
		'''
		Detects various errors related to the fullres, proxy, or version number,
		and appends them to the errors list.
		'''
		step = self.metadata.get('step')
		if self.missing_frames and step not in ('cleanup','denoise'):
			# todo: missing frames in proxy/fullres
			miss = len(self.missing_frames)
			self.errors.append('#0:Missing %i frame%s'\
			                   % (miss, ('','s')[miss>1]))
			del(miss)

		if step=='shoot':
			version_numbers = extract_version_number(self.path_full, False)
			if not isinstance(version_numbers, int):
				if not version_numbers:
					self.errors.append('#3:Missing version number')
				elif len(version_numbers) > 1:
					self.errors.append('#1:Version number mismatch')

		if self.args['requires_fullres'] and not self._fullres\
		   and step not in ('layout','block','anim','cache_anim','vfx'):
			self.errors.append('#2:Missing fullres')

		if self.args['requires_proxy'] and not self._proxy:
			self.errors.append('#2:Missing proxy')

		if self.args['requires_one_imseq_per_type']:
			# hack - dont do this with stop motion, because of X1 X2 X3 takes
			if 1:#not HAKKEBAKKE and not SOLAN3:
				if len(self._fullres)>1:
					self.errors.append('#1:More than one fullres image sequence')
				if len(self._proxy)>1:
					self.errors.append('#1:More than one proxy image sequence')

		# Compare length only checks first - should check all
		# But if multiple imseqs, comparing lengths just gets hard
		if 1:
			if len(self._fullres)==1 and len(self._proxy)==1:
				len_fullres, len_proxy = len(self._fullres[0].files), len(self._proxy[0].files)
				if len_fullres != len_proxy:
					self.errors.append('#1:Fullres/proxy different lengths (%i/%i)'\
						               % (len_fullres, len_proxy))

		# don't repeat same error
		self.errors = sorted(set(self.errors))

	def _set_date_size_properties(self):
		'''
		Sets the date and size properties for the fullres or proxy image sequences.
		'''
		# todo: Should date just be beauty? Yeah, I think so
		# well - need project specific get_beauty_pass() method then
		if self._fullres:
			self.dates = self._fullres[0].dates
		elif self._proxy:
			self.dates = self._proxy[0].dates
		else:
			self.dates = dict((k,v) for k in ('oldest','newest','first','last',
		                                      'days','timerange'))

		if all([imq.size is not None for imq in self.imseqs]):
			self.size = sum([imq.size for imq in self.imseqs])
		else:
			self.size = None

	def _is_proxy(self, filetype):  # type: (str) -> bool
		'''
		Determines if a given filetype is considered a proxy.
		'''
		if JPG_ALWAYS_PROXY and filetype in ('jpg', 'jpeg'):
			return True
		if filetype in ('jpg', 'jpeg', 'png')\
	       and ('exr' in self.filetypes or 'dpx' in self.filetypes):
			return True
		return False

	def _set_imseq_properties(self, imseqs, render_passes):
		'''
		Sets the properties of the image sequences and classifies them as fullres or proxy.
		'''
		imseqs = imseqs or []
		render_passes = render_passes or {} # too project specific
		for imq in imseqs:
			if self._is_proxy(imq.filetype):
				self._proxy.append(imq)
				imq.type = 'proxy'
			else:
				self._fullres.append(imq)
				imq.type = 'fullres'

		# set passes
		for passes in render_passes.values():
			for p in passes:
				p.type = 'render_pass'
				p.code = '%s-%s' % (p.name, Path(p.files[0]).parent.name) # breakpoint 2015-05-23

		# all imseqs
		self.imseqs = imseqs
		for passes in self.render_passes.values():
			imseqs.extend(passes)
		return imq

	def _set_framerange_properties(self):
		'''
		Sets the frame range and detects any missing frames.
		'''
		missing_ranges = []
		self.missing_frames = []
		for imq in self.imseqs:
			if imq.frameranges['missing_ranges']:
				missing_ranges.extend(imq.frameranges['missing_ranges'])

		missing_ranges2 = []
		for r in missing_ranges:
			if r not in missing_ranges2:
				missing_ranges2.append(r)
				self.missing_frames.extend(r)

		missing_ranges2 = sorted(missing_ranges2)
		self.missing_frames = sorted(set(self.missing_frames))
		self.missing_frameranges = h.range_str(sorted(missing_ranges2))

		# todo: only assert equal length on beauty/proxy?
		length = self.imseqs[0].length
		self.overshoot = None
		# test this!
		shot_start = self.metadata.get('cut_in')
		shot_end = self.metadata.get('cut_out')
		if shot_start is not None and shot_end is not None:
			if any([(imq.start < shot_start or imq.end > shot_end)\
			                      for imq in self.imseqs]):
				imq # breakpoint
			self.overshoot = any([(imq.start < shot_start or imq.end > shot_end)\
			                      for imq in self.imseqs])

	def exists(self):
		'''Assert that the *first* file exists'''
		if not self.files:
			return False
		return os.path.exists(self.files[0])

	def files2(self):#, prefer_proxy=True):
		'''Returns the proxy or fullres files.'''
		# todo: bounce or copy down to FileSequence
		files = None
		if self._proxy:# and prefer_proxy:
			#if not isinstance(self._proxy[0].files[0], Path):
			#	self._proxy[0].files = map(Path, self._proxy[0].files)
			return self._proxy[0].files
		elif self._fullres:
			#if not isinstance(self._fullres[0].files[0], Path):
			#	self._fullres[0].files = map(Path, self._fullres[0].files)
			return self._fullres[0].files
		return []

	@property
	def files(self):
		'''Returns the image sequence files.'''
		return self.files2()

	def imseq(self, prefer='fullres'):
		'''Returns the preferred image sequence (fullres or proxy).'''
		# is this used?
		if prefer == 'fullres' and self._fullres:
			return self._fullres[0]
		elif self._proxy:
			return self._proxy[0]

		last_file = self.files2()[0]
		self.date_lastfile = Path(last_file).modified().datetime

		age = hlp.time_pretty(dt.datetime.now() - self.date_lastfile,
				              False, h=False, m=False, s=False)
		self.age = age

	@property
	def parent(self):
		'''Returns the parent directory of the files.'''
		return Path(self.files[0]).parent


if __name__=='__main__':
	Path.path = Path.str
	files = [Path('a/x.%02d.exr' % i).write('') for i in range2(20)]
	from qshot.lib.qpath.file_sequence import extract_sequences
	imseqs = extract_sequences(files)
	v = FileSystemVersion(None, None, imseqs)

	assert len(v._fullres[0].files) == 20
	assert len(v._proxy) == 0
	assert len(v.imseqs) == 1
	assert v.files == v._fullres[0].files
	assert v.parent == 'a'

	assert (v.code, v.name) == ('x','x')
	assert (v.start, v.end, v.length) == (0,19,20)
	assert v.filetypes == ['exr']
	assert v.metadata == {}
	assert v.missing_frameranges == ''
	assert v.missing_frames == []
	assert v.overshoot is None
