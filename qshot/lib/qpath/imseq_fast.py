import os, time
import datetime as dt
from UserList import UserList

from qshot.lib.qpath import Path
import qshot.lib.qpath.pathstr as pathstr
from qshot.lib.qpath import FILETYPES_IMAGE

import qshot.loggers as loggers
import qshot.lib.helpers as h
from qshot.lib.helpers import group_ranges, range_str
import qshot.lib.timedate as timedate
import qconfig.naming
import qconfig.environment as qenv

#FILETYPES = ('jpg','jpeg','exr','png','tif','tiff','tga','dpx','iff')
MINIMUM_LENGTH = 12

class Imseq(object):
	'''::

	  >>> files = ['a/x.%02d.exr'%i for i in range(100)]
	  >>> imseq = Imseq(files)
	  >>> {'name': imseq.name, 'start': imseq.start, 'end': imseq.end, 'length': imseq.length}
	  {'start': 0, 'length': 100, 'end': 99, 'name': 'x'}
	  >>> imseq.files[0]
	  'a/x.00.exr'
	  >>> imseq.frameranges['existing_frameranges_str']
	  '0-99'

	  # expand a path template to ImSeq object -- NOT IMPLEMENTED, but close
	  imseq1 = Imseq('/server/shot1.%02d.exr', 1, 100)
	'''
	_placeholder = False
	def __init__(self, files, start=None, end=None):
		if not files:
			raise ValueError('No files')

		ffiles = files[:]

		base, num, ext, start, end = '', None, '', None, None
		try:
			base, num, ext = pathstr.splitnum(files[0].path)
			start = int(num)
		except Exception as err:
			raise err.__class__('Could not extract frame number from first file in list: %s' % unicode(err))

		try:
			end = int(pathstr.splitnum(files[-1].path)[1])
		except Exception as err:
			raise err.__class__('Could not extract frame number from last file in list: %s'%unicode(err))

		filename = os.path.basename(base)
		if filename.endswith('.'):
			filename = filename[:-1]

		padding_str = padding(files, '%', errors='warn')
		if padding_str == -1:
			path = 'PADDING ERROR:' + files[0].path # breakpoint
		else:
			path = ''.join([base, padding_str, ext])

		self.__dict__.update({
			'files':          files,
			'name':           filename,
			'start':          start,
			'end':            end,
			'length':         end-start+1,
		    'frameranges':    extract_frameranges(files, start, end),
			'filetype':       ext.lower()[1:],
			'path':           path,
			'padding':        padding(files, errors='warn')
		})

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
		self.stats = {'filename': filename,
		              'ext': ext,
		              'stats': []}
		for f in files:
			filestats = f.stat()
			#self.stats[f.path] = {'filename': f.name,
			#                      'created_datetime': dt.datetime.fromtimestamp(filestats.st_mtime),
			#                      'modified_datetime': dt.datetime.fromtimestamp(filestats.st_mtime),
			#                      'modified': filestats.st_mtime,
			#                      'size': filestats.st_size}
			name = f.name.replace(filename, '%s').replace(ext, '%s')
			self.stats['stats'].append([name, filestats.st_mtime, filestats.st_size])

		self.size = sum([x[2] for x in self.stats['stats']])
		self.dates = self.get_dates()

		# this is just shot - should pass projecct root and such
		# wait til after hakke
		self.__dict__.update(
		    extract_path_root_base(self.files[0].path))

	def __repr__(self):
		try:
			return "ImSeq('{path}', {start}, {end})".format(**self.__dict__)
		except UnicodeEncodeError:
			print 'ImSeq.__repr__ UnicodeEncodeError'

	def __getitem__(self, key):
		if isinstance(key, int):
			return self.files[i]
		raise AttributeError("AttributeError: '%s' object has no attribute '%s'"\
		                     % (self.__class__.__name__, key))


	def get_dates(self, clear_cache=False):
		epochs = [x[1] for x in self.stats['stats']]
		return timedate.get_dates(epochs=epochs)

	def length_files(self):
		# TODO: confusing: imseq.length is length from start to end, not len(imq.files)
		# perhaps use another name - filecount?
		# we have this functiomn here to remind us through auto complete. Deal with later
		return len(self.files)

	def __deepcopy__(self, memo):
		from copy import deepcopy
		dupe = self.__class__(None)
		dupe.__dict__ = deepcopy(self.__dict__)
		return this

	def copy(self):
		cop = self.__class__(None)
		cop.__dict__.update(self.__dict__.copy())
		return cop

##	# basic list functionality
##
##
##	def __repr__(self): return repr(self.files)
##	def __lt__(self, other): return self.files <  self.__cast(other)
##	def __le__(self, other): return self.files <= self.__cast(other)
##	def __eq__(self, other): return self.files == self.__cast(other)
##	def __ne__(self, other): return self.files != self.__cast(other)
##	def __gt__(self, other): return self.files >  self.__cast(other)
##	def __ge__(self, other): return self.files >= self.__cast(other)
##	def __cast(self, other):
##		if isinstance(other, Imseq): return other.files
##		else: return other
##	def __cmp__(self, other):
##		return cmp(self.files, self.__cast(other))
##	__hash__ = None # Mutable sequence, so not hashable
##	def __contains__(self, item): return item in self.files
	#def __len__(self): return len(self.files)
	def __getitem__(self, i):
		if isinstance(i, int):
			return self.files[i]
		else:
			return self.__dict__[i]
##	def __setitem__(self, i, item): self.files[i] = item
##	def __delitem__(self, i): del self.files[i]
##	def __getslice__(self, i, j):
##		i = max(i, 0); j = max(j, 0)
##		return self.__class__(self.files[i:j])
##	def append(self, item): self.files.append(item)
##	def insert(self, i, item): self.files.insert(i, item)
##	def pop(self, i=-1): return self.files.pop(i)
##	def remove(self, item): self.files.remove(item)
##	def count(self, item): return self.files.count(item)
##	def index(self, item, *args): return self.files.index(item, *args)
##	def reverse(self): self.files.reverse()
##	def sort(self, *args, **kwds): self.files.sort(*args, **kwds)
##	def extend(self, other):
##		if isinstance(other, UserList):
##			self.files.extend(other.data)
##		else:
##			self.files.extend(other)





def padding(files, format=None, errors='strict'):
	'''::
	  >>> padding(['a001','a010','a100'])
	  3
	  >>> padding(['file001.jpg','file002.jpg','file003.jpg'])
	  3
	  >>> padding(['001','002.','file003.jpg'])
	  3
	  >>> padding(['1','002','00003'], errors='ignore')
	  -1
	  >>> padding(['001','002','003'], '#')
	  '###'
	  >>> padding(['001','002','003'], '%')
	  '%03d'
	'''

	files = map(pathstr.splitnum, [f.path for f in files])
	lengths = [len(f[1]) for f in files]
	lengths = set(lengths)
	if len(lengths)>1:
		if errors=='warn':
			print 'More than one padding'#: %'+files[0]
		if errors=='strict':
			raise ValueError('shitalooba')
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
	Given a list of numbered files, or numbers, returns list of missing and
	existing frames - as list of numbers, list of ranges, and nicely formatted
	strings. If `` start`` and/or ``end`` is given, also returns existing frames
	*outside* the start/end boundaries. *and* range strings. ::

	  extract_frameranges((3,4,5,6,7,11,12), start=5, end=15)

	  # result:
	  {'existing_ranges':       [[5, 6, 7], [11, 12]],
	   'existing_ranges_str':   '5-7, 11-12',
	   'existing':              [5, 6, 7, 11, 12],
	   'missing_ranges':        [[8, 9, 10], [13, 14, 15]],
	   'missing_ranges_str':    '8-10, 13-15',
	   'missing':               [8, 9, 10, 13, 14, 15],
	   'overshoot_ranges':      [[3, 4]],
	   'overshoot_ranges_str':  '3-4',
	   'overshoot':             [3, 4]}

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
			splat = pathstr.splitnum(f.path)
			#if not splat[1]:
			#	splat = f.splitnum()
			#else:
			framenums.append(int(splat[1]))

	framenums = sorted(set(framenums))

	if start is None:
		start = framenums[0]
	if end is None:
		end = framenums[-1]

	for i in range(start, end+1):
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
	return result



def extract_sequences(files,
                      minimum_length = MINIMUM_LENGTH,
                      return_split = False,
                      get_size = False,
                      get_date = False,
                      class_ = Imseq,
                      exclude_filetypes = None):
	'''Finds image sequences in a list of files.

	Returns a :class:`qshot.lib.qpath.imseq.Imseq` object unless a different
	class is passed through ``class_``. Returns a dict if ``class_`` is None.

	``files`` argument can be a list of files, or the output from ``scandir.walk``
	'''
	# 3.0
	"""
	# Check for duplicate entries. This makes no sense on Windows, but is
	# possible on Linux if files have same name but different case
	_strip_dupes = set([f.lower() for f in files])
	if len(_strip_dupes) != len(files):
		raise RuntimeError("Duplicate entries in 'files'") # len(_strip_dupes), len(files)

	if exclude_filetypes and not isinstance(exclude_filetypes, (list, tuple, set)):
		raise TypeError('exclude_filetypes must be list')
	if not isinstance(files,  (list, tuple, set)):
		raise TypeError('files must be list')

	# modify `files` if it's from scandir.walk()
	if len(files)==3 and isinstance(files[0], basestring) \
	   and isinstance(files[1], list) and isinstance(files[2], list):
		f, ff = None, []
		for f in files[2]:
			ff.append('%s/%s' % (files[0], f))
		files = ff
		del(f, ff)

	if not files:
		return []
	"""
	# remove '+4+300' files created by ImageMagick
	_remove_imagemagick_trash(files)

	if exclude_filetypes and not isinstance(exclude_filetypes, (list, tuple)):
		raise TypeError('exclude_filetypes must be list')

##	image_filetypes = qpaexclude_filetypes or []
##	# todo: maybe better to include image file types here
##	exclude_filetypes.extend(['.db', '.rv', '.nk', '.tmp', '+4+300'])

	assert isinstance(files, (list, tuple))

	# Only include files that are of type defined in FILETYPES_IMAGE
	# These are defined in qpath and are currently:
	# jpg jpeg png psd gif tif tiff tga dpx exr iff bmp dib cr2 nef dng jp2 jpx
	#
	# Could it be useful to only exclude filetypes, so that we don't miss out on
	# file types we haven't thought of? And what about cache files?
	# Exclude files would need to include...
	# db rv nk; mov mp4 avi etc; .tmp and sooooo on
	image_files = []
	for f in files:
		if any([f.name.lower().endswith(x.lower()) for x in FILETYPES_IMAGE]):
			image_files.append(f)

	# Split all filepaths at framenumber, then organise them in a dict keyed by
	# the path without frame number. For example:
	# {'/movie/shot/frame.#.exr': [...],
	#  '/movie/shot/frame.#.jpg': [...]}
	seqs = {}
	for f in image_files: #split path by base, framenumber and extension
		base, num, ext = pathstr.splitnum(f.path)
		if not base:
			continue

		# dict key is file path with # as placeholder for frame number
		key = '%s#%s' % (base, ext)
		seqs.setdefault(key, [])
		if return_split:
			seqs[key].append(f)
		seqs[key].append(f)

	# Check length of each sequence of files and return those that meet the
	# minimum_length requirement
	imseqs = []
	for seq in seqs.values():
		if len(seq) >= minimum_length:
			imseq = Imseq(seq)
			imseqs.append(imseq)

	return sorted(imseqs, key=lambda x: x.path.lower())


def extract_path_root_base(filepath):
	base, num, ext = pathstr.splitnum(filepath, '%')
	path_full = ''.join([base, num, ext])

	import qshot.projectpaths.resolve_path as resolve
	path_root, path_base = resolve.split_project(path_full)
	return {
	    'path_root': path_root,
	    'path_base': path_base,
	    'path_full': resolve._normpath(path_full)
	}
##	# todo: site specific
##	# get_project_roots() - all possible roots (backup drives etc)
##	# QVISTEN HACK
##	# oh Christ, you amateur. Dont change this all of a sudden - (G:/)
##	PROJECT_ROOTS = [qenv.getenv('FEATURE'),
##                     qenv.getenv('COMMERCIAL'),
##	                 'S:/pipeline/qshot_test_projects',
##	                 'R']
##
##	# QVISTEN HACKERY...
##	# qfile01 hack. merge this with project_template
##
##	# Not sure what the following is for - probably a hack to let us scan files directly on  the server. Which is a waste of time because Python runs too slowly on it in any case - I think.
##	##	Oh, how ugly. Gotta do the server thing here as well
##	##	base path is folder path starting at project level
##	##	for example x:/commercials/myProject/... > myProject/...
##
##	base, num, ext = pathstr.splitnum(filepath, '%')
##	path_full = ''.join([base, num, ext])
##
####	if path_full.startswith('D:/feature'):
####		path_full = path_full.replace('D:/feature','N:')
##
##	path_root, path_base = '',''#Path(path_full).splitroot()
##	for r in PROJECT_ROOTS:
##		if path_full.startswith(r+'/'):
##			path_base = path_full.replace(r+'/','').replace(r+'\\','')
##			path_root = r
##
##	# QVISTEN HACK
##	# you idiot, this won't work with the stop motion drive (G)
####	path_root = path_root.replace('D:/feature','N:').replace('C:/qvisten/N','N:')
####	path_full = path_full.replace('D:/feature','N:').replace('C:/qvisten/N','N:')
##
##	return {
##	    'path_root': path_root,
##	    'path_base': path_base,
##	    'path_full': path_full
##	}

def get_code_from_filepath(projectname, step, shotname, filepath, **kwargs):
	filepath = Path(filepath)
	code = filepath.splitnum()[0].stem

	# arnold render
	# todo: only beauty ha png, right? so make sure we're always using that
	code = code.replace('-beauty','')

	version_name = filepath.parent.stem
	if shotname not in code:
		code = shotname+'_'+code
	if shotname in version_name:
		version_name = version_name.replace(shotname, '')
	if step not in code:
		code += '_'+step
	if step+'_' in version_name:
		version_name = version_name.replace(step+'_', '')
	if '_'+step in version_name:
		version_name = version_name.replace('_'+step, '')
	if version_name not in code:
		code += '_'+version_name

	code = code.replace('__','_')
	print code, filepath

	return code


def _remove_imagemagick_trash(files):
	for f in files:
		if f.name.endswith('+4+300'):
			try:
				Path(f.path).remove()
			except Exception as err:
				# Rollbar warn
				print 'Failed to remove '+f

def __remove_duplicates(files):
	# Check for duplicate entries. This is not needed on Windows, but is
	# possible on Linux if files have same name but different case
	if os.name=='posix':
		if isinstance(files[0], (list,tuple)):
			# test this!
			files = sorted(files, key=lambda f: f[0])
			files_no_dupes = {}
			for f in files:
				if f.path not in files_no_dupes:
					files_no_dupes.append(f)
	else:
		files = sorted(set(files), key=lambda f: f) # get rid of duplicates

if __name__=='__main__':
	import doctest
	try:
		doctest.testmod(verbose=False, raise_on_error=True)
		print 'doctests passed'
	except:
		print 'doctests failed'


	import string
	import random
	def randstr():
		return ''.join(random.choice(
		    string.ascii_uppercase + string.digits) for x in range(random.randint(10,100)))

	#with Path().tempdir() as tempdir:
	#for i in range(1,):
	tempdir = Path().tempdir()
	for i in range(1,21):
		tempdir.mkfile('a/x.%02d.exr'%i).write(randstr())
		tempdir.mkfile('a/x.%02d.jpg'%i).write(randstr())
		tempdir.mkfile('b/x.%02d.exr'%i).write(randstr())
		tempdir.mkfile('b/x.%02d.jpg'%i).write(randstr())

	files = [f for f in tempdir.walk()]
	#tempdir.mkfile('b/y.%02d.exr').write(randstr())
	#tempdir.mkfile('b/y.%02d.jpg').write(randstr())

	#files = Walk(tempdir).all()
	imseqs = extract_sequences(files)
	tempdir.rmtree()

	walker = Walk(tempdir)
	seqs = walker.all()
	versions = find_versions(seqs)
##
####
####import time
####from qpath import Path
####tm = time.time()
####for i in range(100000):
####	Path('dkkd/kddk')
####prinxt round(time.time()-tm, 3)
####
####
######	with Path().tempdir() as tempdir:
######		for i in range(1,11):
######			tempdir.mkfile('x%02d.exr'%i)
######			tempdir.mkfile('x%02d.jpg'%i)
######		tempdir.startfile()
######
######		imseq = Imseq(tempdir)
######		123
####	345

#FILES = [