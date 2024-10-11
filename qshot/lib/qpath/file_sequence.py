from __future__ import absolute_import
from qshot.qsix import unicode, long, map2, range2
import sys

if __name__=='__main__':
	import qshot.lib.qpath.file_sequence as this
	files = [
		'N:/lystiggjok/seq1.0001.jpg', 'N:/lystiggjok/seq1.0002.jpg', 'N:/lystiggjok/seq1.0003.jpg',
		'N:/lystiggjok/seq1.0001.exr', 'N:/lystiggjok/seq1.0002.exr', 'N:/lystiggjok/seq1.0003.exr',
		'N:/lystiggjok/seq2.0001.exr', 'N:/lystiggjok/seq2.0002.exr', 'N:/lystiggjok/seq2.0003.exr',
	]
	imseqs = this.extract_sequences(files, minimum_length=3, get_stats=False)


	files = ['/mahMoovi/output/render/x.%02d.exr'%i for i in range(100)]
	imseq = this.FileSequence(files, get_stats=False)
	imseq
	{'name': imseq.name, 'start': imseq.start, 'end': imseq.end, 'length': imseq.length}
	imseq.files[0]
	imseq.frameranges['existing_frameranges_str']
	imseq.frameranges['existing_ranges_str']


	sys.exit(0)
import os

import qshot
from qshot.lib.helpers import group_ranges, range_str
import qshot.lib.timedate as timedate
import qshot.lib.qtemplates as qtp
from qshot import loggers
from . import Path
from . import pathstr
from . import FILETYPES_IMAGE


MINIMUM_LENGTH = 12
LOG = loggers.getLogger(__name__)

class FileSequence(object):
	'''
    FileSequence class represents a sequence of image files and provides utility methods to
    extract information such as frame ranges, padding, and file properties.
    ::

        >>> files = ['N:/sabeltann2/feature/output/render/x.%02d.exr'%i for i in range(100)]
        >>> imseq = FileSequence(files, get_stats=False)
        >>> imseq
        <FileSequence N:/sabeltann2/feature/output/render/x.%02d.exr 0-99>
	  >>> {'name': imseq.name, 'start': imseq.start, 'end': imseq.end, 'length': imseq.length}
        {'end': 99, 'length': 100, 'name': 'x', 'start': 0}
	  >>> imseq.files[0]
        'N:/sabeltann2/feature/output/render/x.00.exr'
	  >>> imseq.frameranges['existing_frameranges_str']
        Traceback (most recent call last):
          Debug Console, prompt 27, line 1
        builtins.KeyError: 'existing_frameranges_str'
        >>> imseq.frameranges['existing_ranges_str']
	  '0-99'

    FixMe: Currently relies on the database to resolve project dir. That's lame

	'''
	def __init__(self,
				 files, # type: list[str | Path ]
				 start = None,  # type: int | None
				 end = None,   # type: int | None
				 get_stats = True
				 ):
		from . import pathstr
		if not files:
			raise ValueError('No files')

		# FixMe: Better way of dealing with scandir DirEntry instances vs str and qpath
		first_file = files[0].path if hasattr(files[0], 'path') else files[0]
		last_file = files[-1].path if hasattr(files[-1], 'path') else files[-1]

		# Extract frame numbers from the first and last file
		base, num, ext, start, end = '', None, '', None, None
		try:
			pathstr.splitnum(first_file)
			base, num, ext = pathstr.splitnum(first_file)
			start = int(num)
		except Exception as err:
			raise err.__class__('Could not extract frame number from first file in list: %s' % unicode(err))

		try:
			end = int(pathstr.splitnum(last_file)[1])
		except Exception as err:
			raise err.__class__('Could not extract frame number from last file in list: %s'%unicode(err))

		filename = os.path.basename(base)
		if filename.endswith('.'):
			filename = filename[:-1]

		# Extract the padding for frame numbers
		padding_str = padding(files, '%', errors='warn')
		if padding_str == -1:
			path = 'PADDING ERROR:' + first_file # breakpoint
		else:
			path = ''.join([base, padding_str, ext])

		self.files      = files
		self.name       = filename
		self.filetype   = ext.lower()[1:]
		self.path       = Path(path)
		self.parentdir  = self.path.parent
		self.start      = start
		self.end        = end
		self.length     = end-start+1
		self.frameranges= extract_frameranges(files, start, end)
		self.padding    = padding(files, errors='warn')

		"""
		st_mode - protection bits,
		st_ino - inode number,
		st_dev - device,
		st_nlink - number of hard links,
		st_uid - user id of owner,
		st_gid - group id of owner,
		st_size - size of file, in bytes,
		st_atime - time of most recent access,
		st_mtime - time of most recent content modification,
		st_ctime - platform dependent; time of most recent metadata change on Unix, or the time of creation on Windows)
		"""
		self.stats = {
			'filename': filename,
			'ext': ext,
			'stats': []
		}
		if get_stats:
			for f in files:
				# fixme: This is jsut soooo redundant when using scandir
				f = Path(f)
				filestats = f.stat()
				#self.stats[f.path] = {'filename': f.name,
				#                      'created_datetime': dt.datetime.fromtimestamp(filestats.st_mtime),
				#                      'modified_datetime': dt.datetime.fromtimestamp(filestats.st_mtime),
				#                      'modified': filestats.st_mtime, 'size': filestats.st_size}
				name = f.name.replace(filename, '%s').replace(ext, '%s')
				self.stats['stats'].append([name, filestats.st_mtime, filestats.st_size])

			self.size = sum([x[2] for x in self.stats['stats']])
			self.dates = self.get_dates()
		else:
			self.size = None
			self.dates = None

		# this is just shot - should pass project root and such
		# wait til after hakke
		# 2023: Funny, Hakkebakke is very much done, and this remains unchanged 7 years later
		base, num, ext = pathstr.splitnum(first_file, '%')
		path_full = ''.join([base, num, ext])

		# now let's try with the funky new path resolver and actually make it work!
		self.path_root, self.path_base = qtp.resolve.split_projectdir(path_full)
		self.path_full = qtp._normpath(path_full)
		_test_path_full = qtp._normpath('%s/%s' % (self.path_root, self.path_base))
		if self.path_full != _test_path_full and not os.getenv('RUNNING_UNITTEST'):
			payload_data = {
				'path_full_1': path_full,
				'path_full_2': _test_path_full,
				'path_root': self.path_root,
				'path_base': self.path_base,
				}
			qshot.report_message(
				'Path resolve mismatch', 'error', payload_data=payload_data
			)
			qshot.RAISE_HELL('Path resolve mismatch')

	def __repr__(self):
		try:
			return "<FileSequence {path} {start}-{end}>".format(**self.__dict__)
		except UnicodeEncodeError:
			print('FileSequence.__repr__ UnicodeEncodeError')

	def __getitem__(self, key):
		# Allows list-style indexing
		if isinstance(key, int):
			return self.files[key]
		raise AttributeError("AttributeError: '%s' object has no attribute '%s'" % (self.__class__.__name__, key))

	def get_dates(self, clear_cache=False):
		'''Returns the modification dates of the files in the sequence.'''
		epochs = [x[1] for x in self.stats['stats']]
		return timedate.get_dates(epochs=epochs)

	def length_files(self):
		'''Returns the number of files in the sequence.'''
		# TODO: confusing: imseq.length is length from start to end, not len(imq.files)
		# perhaps use another name - filecount?
		# we have this functiomn here to remind us through auto complete. Deal with later
		return len(self.files)

	def __deepcopy__(self, memo):
		# Performs a deep copy of the FileSequence instance
		from copy import deepcopy
		dupe = self.__class__(None)
		dupe.__dict__ = deepcopy(self.__dict__)
		return dupe

	def copy(self):
		'''Returns a shallow copy of the FileSequence instance.'''
		cop = self.__class__(None)
		cop.__dict__.update(self.__dict__.copy())
		return cop

	def __getitem__(self, i):
		# Supports dictionary-style access
		if isinstance(i, int):
			return self.files[i]
		else:
			return self.__dict__[i]


def padding(files, format=None, errors='strict'):
	'''
	Determines the padding (frame number length) in a sequence of files.

	Examples: ::

	   >>> padding(['a001','a010','a100'])
	   3
	   >>> padding(['file001.jpg','file002.jpg','file003.jpg'])
	   3
	'''
	if hasattr(files[0], 'path'):
		files = map2(pathstr.splitnum, [f.path for f in files])
	else:
		files = map2(pathstr.splitnum, files)
	lengths = [len(f[1]) for f in files]
	lengths = set(lengths)
	if len(lengths)>1:
		if errors=='warn':
			print('More than one padding')#: %'+files[0]
		if errors=='strict':
			raise ValueError('More than one padding')
		#if format:
		return -1
		# ERRORS APPEND: VARIABLE PADDING LENGTH
		# TODO: separate imseqs per padding?
		return None

	lenght = list(lengths)[0]
	if format=='#':
		return '#' * lenght
	elif format=='%':
		return '%0'+str(lenght)+'d'

	return lenght

def extract_frameranges(files, start=None, end=None):
	'''
    Extracts existing and missing frame ranges from a list of files.

    Args:
        files (list): List of frame file names or numbers.
        start (int): Optional starting frame.
        end (int): Optional ending frame.

    Returns:
        dict: A dict containing existing, missing, and overshoot frame ranges.
    ::

        >>> extract_frameranges((3,4,5,6,7,11,12), start=5, end=15)
        {'existing': [5, 6, 7, 11, 12],
         'existing_ranges': [[5, 6, 7], [11, 12]],
	   'existing_ranges_str':   '5-7, 11-12',
         'missing': [8, 9, 10, 13, 14, 15],
	   'missing_ranges':        [[8, 9, 10], [13, 14, 15]],
	   'missing_ranges_str':    '8-10, 13-15',
         'overshoot': [3, 4],
	   'overshoot_ranges':      [[3, 4]],
         'overshoot_ranges_str': '3-4'}
	'''
	framenums = []
	missing_frames = []
	missing_frameranges = ''
	existing_frames = []
	existing_frameranges = ''

	for f in files:
		if isinstance(f, (int, long)):
			framenums.append(f)
		else:
			if hasattr(f, 'path'):
				# Probably result from scandir
				f = f.path
			splat = pathstr.splitnum(f)
			framenums.append(int(splat[1]))

	framenums = sorted(set(framenums))

	if start is None:
		start = framenums[0]
	if end is None:
		end = framenums[-1]

	for i in range2(start, end+1):
		if i in framenums:
			existing_frames.append(i)
		else:
			missing_frames.append(i)

	missing_frameranges = group_ranges(missing_frames)
	existing_frameranges = group_ranges(existing_frames)

	overshoot_frames = [i for i in framenums if i<start or i >end]
	overshoot_frameranges = group_ranges(overshoot_frames)

	result = {
	    'missing':              missing_frames,
	    'missing_ranges':       missing_frameranges,
	    'missing_ranges_str':   range_str(missing_frameranges),
	    'existing':             existing_frames,
	    'existing_ranges':      existing_frameranges,
	    'existing_ranges_str':  range_str(existing_frameranges),
	    'overshoot':            overshoot_frames,
	    'overshoot_ranges':     overshoot_frameranges,
	    'overshoot_ranges_str': range_str(overshoot_frameranges),
	}
	#LOG.debug('Extracted frame ranges')
	return result

def extract_sequences(
	    files, # type: list[Path | DirEntry | str]
	    minimum_length = MINIMUM_LENGTH, # type: int
                      return_split = False,
                      get_stats = True,
                      class_ = FileSequence,
                      exclude_filetypes = None, # type: list[str] | None
                      ):
	# type: (...) ->  list[FileSequence]
	"""
	Given a list of files, extracts image sequences from it. ::

       >>> import qshot.lib.qpath.file_sequence as fs
       >>> files = [
       ...     'N:/lystiggjok/seq1.0001.jpg',
       ...     'N:/lystiggjok/seq1.0002.jpg',
       ...     'N:/lystiggjok/seq1.0003.jpg',
       ...     'N:/lystiggjok/seq2.0001.exr',
       ...     'N:/lystiggjok/seq2.0002.exr',
       ...     'N:/lystiggjok/seq2.0003.exr',
       ...     'N:/lystiggjok/seq2.0004.exr'
       ... ]
       ...
       >>> imseqs = fs.extract_sequences(files, minimum_length=3, get_stats=False)
       >>> imseqs
       [<FileSequence N:/lystiggjok/seq1.%04d.jpg 1-3>,
        <FileSequence N:/lystiggjok/seq2.%04d.exr 1-4>]

       Returns a :class:`FileSequence`  instance unless a different
       class is passed through `class_`. Returns a dict if `class_` is None.

	``files`` argument can be a list of files, or the output from ``scandir.walk``
    """
	LOG.nag('Extracting file sequences from list of %i files' % len(files))

	# Hack: Remove '+4+300' files created by ImageMagick
	if get_stats:
		_remove_imagemagick_trash(files)

	if exclude_filetypes and not isinstance(exclude_filetypes, (list, tuple)):
		raise TypeError('exclude_filetypes must be list')

	if not isinstance(files,  (list, tuple, set)):
		raise TypeError('files must be list')

	# Only include files that are of type defined in FILETYPES_IMAGE
	# These are defined in qpath and are currently # bmp, cr2, dib, dng, dpx, exr, gif,
	# iff, jp2, jpeg, jpg, jpx, nef, png, psd, tga, tif, tiff, tx
	#
	# FixMe: Would it be useful to only exclude filetypes, so that we don't miss out on
	# file types we haven't thought of? And what about cache files?
	# Exclude files would need to include...
	# db rv nk; mov mp4 avi etc; .tmp and sooooo on
	image_files = []
	excluded = []
	for f in files:
		f = f.path if hasattr(f, 'path') else f
		if any([f.lower().endswith(x.lower()) for x in FILETYPES_IMAGE]):
			image_files.append(f)
		else:
			excluded.append(f)
	if excluded:
		excluded_types = ', '.join(sorted(set([os.path.splitext(f)[-1] for f in excluded])))
		LOG.debug('Excluded %i files (%s)' % (len(excluded), excluded_types))

	# Split all filepaths at framenumber, then organise them in a dict keyed by
	# the path without frame number. For example:
	# {'/movie/shot/frame.#.exr': [...],
	#  '/movie/shot/frame.#.jpg': [...]}
	seqs = {}
	for f in image_files: #split path by base, framenumber and extension
		base, num, ext = pathstr.splitnum(f)
		if not base:
			continue

		key = '%s#%s' % (base, ext)
		seqs.setdefault(key, [])
		if return_split:
			seqs[key].append(f)
		seqs[key].append(f)

	# Check length of each sequence of files and return FileSequence
	# instances for those that meet the minimum_length requirement
	imseqs = []
	for seq in seqs.values():
		if len(seq) >= minimum_length:
			imseq = FileSequence(seq, get_stats=get_stats)
			imseqs.append(imseq)

	imseqs = sorted(imseqs, key=lambda x: x.path.lower())

	LOG.debug(
		'Extracted %i file sequences from list of %i files in %s'
		% (len(imseqs), len(files), ', '.join(set([imq.parentdir for imq in imseqs])))
	)
	for imq in imseqs:
		LOG.debug(
			"        {imq[name]} ({imq.start}-{imq.end}, {count} {imq.filetype}s)"
			.format(imq=imq, count=len(imq.files))
		)
	return imseqs

@qshot.catch_errors
def _remove_imagemagick_trash(files):
	for f in files:
		if not isinstance(f, Path):
			f = Path(f)
		if f.name.endswith('+4+300'):
			try:
				Path(f.path).remove()
			except Exception as err:
				print('Failed to remove %s - %s' % (f, repr(f)))
