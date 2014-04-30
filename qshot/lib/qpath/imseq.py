import os, time
import datetime as dt
from UserList import UserList

from qshot.lib.qpath import Path
import qshot.lib.qpath.pathstr as pathstr

import qshot.loggers as loggers
import qshot.lib.helpers as hlp
import qconfig.naming
import qconfig.environment as qenv

#FILETYPES = ('jpg','jpeg','exr','png','tif','tiff','tga','dpx','iff')
MINIMUM_LENGTH = 12


class ImseqPlaceholder(object):
	_placeholder = True
	def __init__(self, files, **kwargs):
		self.__dict__.update(kwargs)
		self.missing = True
		self.path = kwargs['path_template']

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
	def __init__(self, files, start=None, end=None, get_date=False, get_size=False):
		if not files:
			raise ValueError('No files')

		self._cache = {'dates':{}, 'sizes':{}}

		# ``files`` can be list of files, or tuple of file, date, size
		if isinstance(files[0], (list, tuple)):
			self._cache['dates'] = dict((f[0], f[1]) for f in files)
			self._cache['sizes'] = dict((f[0], f[2]) for f in files)
			files = [f[0] for f in files]

		base, num, ext, start, end = '', None, '', None, None
		try:
##			# ``files`` can be list of files, or tuple of file, date, size
##			if isinstance(f, (list, tuple)):
##				base, num, ext = pathstr.splitnum(files[0][0])
##			else:
			base, num, ext = pathstr.splitnum(files[0])
			start = int(num)
		except Exception as err:
			raise err.__class__('Could not extract frame number from first file in list: %s'%unicode(err))

		try:
##			if isinstance(f, (list, tuple)):
##				# ibid
##				end = int(pathstr.splitnum(files[-1])[0][1])
##			else:
			end = int(pathstr.splitnum(files[-1])[1])
		except Exception as err:
			raise err.__class__('Could not extract frame number from last file in list: %s'%unicode(err))

##		if kwargs.get('missing'):
##			start = kwargs['metadata'].get('cut_in',0)
##			end   = kwargs['metadata'].get('cut_out',0)
##		else:
##			try:
##				start, end = int(num), int(pathstr.splitnum(files[-1])[1])
##			except Exception as err:
##				start, end = None, None
##				raise Exception('Extracting frame numbers failed: %s - %s - %s' \
##								% (f, err.__class__.__name__, err))

		filename = os.path.basename(base)
		if filename.endswith('.'):
			filename = filename[:-1]

		#frameranges = extract_frameranges('both', files)

		padding_str = padding(files, '%', errors='warn')
		if padding_str == -1:
			path = 'PADDING ERROR:'+files[0]
		else:
			path = ''.join([base, padding_str, ext])

		self.__dict__.update({
			'files': files,
			#'missing_frames': frameranges[0][1],
			#'framerange':     frameranges[1][1],
			'name':           filename,
			'start':          start,
			'end':            end,
			'length':         end-start+1,
		    'frameranges':    extract_frameranges(files, start, end),
			#'filecount':      len(files),
			#'_modified':      None,
			'filetype':       ext.lower()[1:],
			'path':           path,
			'padding':        padding(files, errors='warn')
##		    yeah, we need missing, BUT WE SHOULDN'T FOR FUCKS SAKE
##			'missing':        kwargs.pop('missing', None)
		})

		# Get file dates and sizes.
		# This is disabled by default, since it requires extra disk access.
		self.size, self.sizes, self.dates = None, None, None
		if get_size:
			sizes = self.get_sizes()
			self.size = sum(sizes)

		if get_date:
			self.dates = self.get_dates()

		self.__dict__.update(
		    extract_path_root_base(self.files[0]))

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
		if clear_cache:
			self._cache['dates'] = {}
		if self._cache['dates']:
			return get_dates(epochs=self._cache['dates'].values())
		return get_dates(self.files)


	def get_sizes(self, clear_cache=False):
		if clear_cache:
			self._cache['sizes'] = {}

		if not self._cache['sizes']:
			for f in self.files:
				self._cache['sizes'][f] = os.path.getsize(f)

		return [self._cache['sizes'][k] \
	            for k in sorted(self._cache['sizes'].keys())]


	def length_files(self):
		# TODO: comfusing: imseq.length is length from start to end, not len(imq.files)
		# perhaps use another name
		# we have this functiomn here to remind us through auto complete. Deal with later
		return len(self.files)

##	def seconds(self, fps=24):
##		if (self.start is None or self.end is None):
##			raise ValueError('Missing start and/or end frame number')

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


def epoch_to_datetime(epoch):
	"""::
	>>> epoch = 1366972117.4811699
	>>> struct = time.localtime(epoch)
	>>> struct
	time.struct_time(tm_year=2013, tm_mon=4, tm_mday=26, tm_hour=12, tm_min=28, tm_sec=37, tm_wday=4, tm_yday=116, tm_isdst=1)
	...
	>>> dt.datetime.combine(dt.datetime(*struct[0:3]), dt.time(*struct[3:7]))
	datetime.datetime(2013, 4, 26, 12, 28, 37, 4)
	...
	>>> dt.datetime.fromtimestamp(time.mktime(struct)) # throws away microseconds
	datetime.datetime(2013, 4, 26, 12, 28, 37)
	...
	>>> epoch_to_datetime(epoch)
	datetime.datetime(2013, 4, 26, 12, 28, 37, 4)
	"""
	struct = time.localtime(epoch)
	return dt.datetime.combine(dt.datetime(*struct[0:3]), dt.time(*struct[3:7]))


def get_dates(files=None, epochs=None):
	# epochs = list of file's epochs, as returned by os.path.getmtime
	if not files and not epochs:
		raise ValueError('Neither files or epochs specified')
	elif files and epochs:
		raise ValueError("Canot pass both 'files' and 'epochs' arguments")

	datetimes = []
	epochs = epochs or []

	#f, d, t = None, None, None
	if files:
		for f in files:
			epochs.append(os.path.getmtime(f))
			#datetimes.append(dt.datetime.combine(dt.datetime(*tm[0:3]),
			#	                             dt.time(*tm[3:7])))
##	else:
##		epochs =
##		for d in dates:
##			localtimes.append(time.localtime(d))
##	#else:
##	#	raise ValueError('files and dates not spei')
	for t in epochs:
		datetimes.append(epoch_to_datetime(t))
	#del(f, d, t)

	datetimes_sorted = sorted(datetimes)
	dict_by_day = {}
	# number of frames rendered per day
	for d in datetimes:
		date = str(d).split(' ')[0]
		dict_by_day.setdefault(date, 0)
		dict_by_day[date] += 1

	yeah = {
        'oldest': datetimes_sorted[0],
        'newest': datetimes_sorted[-1],
        'first':  datetimes[0],
        'last':   datetimes[-1],
        'days':   dict_by_day,
	    #'checked':dt.datetime.now(),
        'age_difference': datetimes_sorted[-1]-datetimes_sorted[0],
	    'datetimes':  datetimes
    }
	return yeah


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

	files = map(pathstr.splitnum, files)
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
		# [u'N:/pelle2/footage/q078.3/shots/q078.3_s066.0/output_render/mudparticles_v001/q078.3_s066.0_mudparticles_v001_Z Depth', u'16101', u'.exr']

		return None
	lenght = list(lengths)[0]
	if format=='#':
		return '#' * lenght
	elif format=='%':
		return '%0'+str(lenght)+'d'

	return lenght



def group_ranges(numbers):
	'''Groups a series of numbers into ranges.::

	  >>> group_ranges([1,2,3,6,7,8,11])
	  [[1, 2, 3], [6, 7, 8], [11]]
	'''
	def _group(numbers):
		from itertools import groupby, count
		def as_range(iterable): # not sure how to do this part elegantly
			l = list(iterable)
			return l
		ranges = groupby(numbers,
			             key=lambda n, c=count(): n-next(c))
		return as_range, ranges

	as_range, ranges = _group(numbers)
	return [as_range(g) for _,g in ranges]


def range_str(ranges):
	'''Given a list containing lists of numbers, returns a formatted string.::

	  >>> range_str([(1,2,3,4), 9, (20,25)])
	  '1-4, 9, 20-25'
	'''
	range_strs = []
	for r in ranges:
		if isinstance(r, (int,long,float)):
			r = [r]
		if len(r)==1:
			range_strs.append(str(r[0]))
		else:
			range_strs.append('{0}-{1}'.format(r[0], r[-1]))
	return ', '.join(range_strs)


def extract_frameranges(files, start=None, end=None):
	''' Given a list of numbered files, or numbers, returns list of missing amd
	existing frames - as list of numbers, list of ranges, and nicely formatted
	strings. If `` start`` and/or ``end`` is given, also returns existing frames
	*outside* the start/end boundaries. *and* range strings. ::

	  extract_frameranges((3,4,5,6,7,11,12), start=5, end=15)

	  # result:
	  {'existing_frameranges': [[5, 6, 7], [11, 12]],
	  'existing_frameranges_str': '5-7, 11-12',
	  'existing_frames': [5, 6, 7, 11, 12],
	  'missing_frameranges': [[8, 9, 10], [13, 14, 15]],
	  'missing_frameranges_str': '8-10, 13-15',
	  'missing_frames': [8, 9, 10, 13, 14, 15],
	  'overshoot_frameranges': [[3, 4]],
	  'overshoot_frameranges_str': '3-4',
	  'overshoot_frames': [3, 4]}

	'''
	# prinxt '\n'.join(['%s %s' % (f.splitnum()[1], f) for f in self.files])
	# framenums = map(int, [f, f.splitnum()[1] for f in self.files])
	#files = files[:]
	framenums = []
	missing_frames = []
	missing_frameranges = ''
	existing_frames = []
	existing_frameranges = ''

##	for i, f in enumerate(files):
##		if not isinstance(f, basestring):
##			files[i] = unicode(f)

	for f in files:
		if isinstance(f, (int, long)):
			framenums.append(f)
		else:
			splat = pathstr.splitnum(f)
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
	    'missing_frames': missing_frames,
	    'missing_frameranges': missing_frameranges,
	    'missing_frameranges_str': range_str(missing_frameranges),
	    'existing_frames': existing_frames,
	    'existing_frameranges': existing_frameranges,
	    'existing_frameranges_str': range_str(existing_frameranges),
	    'overshoot_frames': overshoot_frames,
	    'overshoot_frameranges': overshoot_frameranges,
	    'overshoot_frameranges_str': range_str(overshoot_frameranges),
	}
	return result


def extract_sequences(files, minimum_length=MINIMUM_LENGTH, return_split=False,
                      get_size=False, get_date=False,
                      class_=Imseq):
	'''Finds image sequences in a list of files.

	Returns a :class:`qshot.lib.qpath.imseq.Imseq` object unless a different
	class is passed through ``class_``. Returns a dict if ``class_`` is None.
	'''
	assert isinstance(files, (list, tuple))
	# def quniqueify_them_fuckers
	if isinstance(files[0], (list,tuple)):
		# test this!
		files = sorted(files, key=lambda f: f[0])
		files_no_dupes = []
		for f in files:
			if f not in files_no_dupes:
				files_no_dupes.append(f)
	else:
		files = sorted(set(files), key=lambda f: f) # get rid of duplicates

##	# ``files`` can be list of files or tuple of file, date, size
##	filelist, datelist, sizelist = None,None,None
##	if all([isinstance(f, (list,tuple)) for f in files]):
##	       filelist = files
##	       datelist = [f[1] for f in filelist]
##	       sizelist = [f[2] for f in filelist]
##	       files    = [f[2] for f in filelist]
	seqs = {}
	for f in files:
		# BANNED SUCKERS
		if f.lower().endswith('thumbs.db') or f.lower().endswith('.rv') or f.lower().endswith('.nk'):
			continue
		# extract frame number
		# ``files`` can be list of files, or tuple of file, date, size
		if isinstance(f, (list, tuple)):
			base, num, ext = pathstr.splitnum(f[0])
		else:
			base, num, ext = pathstr.splitnum(f)
		if not base:
			continue
		# name is file path with # as placeholder for frame number
		name = '%s#%s' % (base, ext)
		seqs.setdefault(name, [])
		if return_split:
			seqs[name].append(f)
		seqs[name].append(f)

	imseqs = []
	for seq in seqs.values():
		if len(seq) >= minimum_length:
			imseq = Imseq(seq, get_size=get_size, get_date=get_date)
			imseqs.append(imseq)

	return sorted(imseqs, key=lambda x: x.path)

def extract_path_root_base(filepath):
	# todo: site specific
	# get_project_roots() - all possible roots (backup drives etc)
	# QVISTEN HACK
	PROJECT_ROOTS = [qenv.getenv('FEATURE'),
                     qenv.getenv('COMMERCIAL'),
	                 'S:/pipeline/qshot_test_projects',
	                 'R']

	# qfile01 hack. merge this with project_template


##		# Oh fuck me, how ugly. Gotta do the server hing here as well
##		# base path is folder path starting at project level
##		# for example x:/commercials/myProject/... > myProject/...

	base, num, ext = pathstr.splitnum(filepath, '%')
	path_full = ''.join([base, num, ext])

	if path_full.startswith('D:/feature'):
		path_full = path_full.replace('D:/feature','N:')

	path_root, path_base = '',''#Path(path_full).splitroot()
	for r in PROJECT_ROOTS:
		if path_full.startswith(r+'/'):
			path_base = path_full.replace(r+'/','').replace(r+'\\','')
			path_root = r

	# QVISTEN HACK
	path_root = path_root.replace('D:/feature','N:').replace('C:/qvisten/N','N:')
	path_full = path_full.replace('D:/feature','N:').replace('C:/qvisten/N','N:')

	return {
	    'path_root': path_root,
	    'path_base': path_base,
	    'path_full': path_full
	}

def get_code_from_filepath(projectname, step, shotname, filepath, **kwargs):
	filepath = Path(filepath)
	code = filepath.splitnum()[0].stem

	# arnold render
	# todfo: only beauty ha png, right? so make sure we're always using that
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

##prinxt get_code_from_filepath('pelle2', 'render', 'q002.0_s004.0',
##                             'N:/render/2012-05-14/q002.0_s004.0-beauty.1707.png')
##prinxt get_code_from_filepath('', '', '',
##            'N:/solan/dailies/2013-02-12/fx/snow_turbulence_v004_dof-beauty.0692.png')
##prinxt get_code_from_filepath('', '', '',
##            'J:/N/ftp/solan/dailies/2013-02-22/preview/slede_snow_comptest_v1.0043.png')
##get_code_from_filepath



#pelle2 code hack
# code = metadata['shotname'] + '_render-' + Path(imseqs[0].files[0]).parent.name


##class Walk(UserList):
##
##	def __init__(self, folders, imseq_class=Imseq, filetypes=FILETYPES):
##		self.filetypes = filetypes
##		if isinstance(folders, basestring):
##			folders = [folders]
##		elif isinstance(folders, tuple):
##			folders = list(folders,)
##		folders = map(Path, folders)
##
##		self.folders = folders
##		self.imseq_class = imseq_class
##		if 'solan' in folders[0]:
##			self.minimum_size = 1
##		else:
##			self.minimum_size = 5
##
##		self.imseqs = []
##		self.all_files = []
##
##
##	def all(self):
##		[q for q in self]
##		return self.imseqs
##
##
##	def __iter__(self):
##		image_sequences = []
##		for rootfolder in self.folders:
##			files = rootfolder.files()
##			for seq in extract_sequences(files):
##				imseq = self.imseq_class(seq)
##				self.imseqs.append(imseq)
##				yield imseq
##
##			rootfolder = rootfolder,
##
##			for parentdir, files in self.walkdirs(rootfolder):
##				for seq in find_sequences(files):
##					imseq = self.imseq_class(seq)
##					self.imseqs.append(imseq)
##					yield imseq
##
##
##	def __deepcopy__(self, memo):
##		from copy import deepcopy
##		return self.__class__(deepcopy(self.__dict__))
##
##
##	def walkdirs(self, folders):
##		for folder in folders:
##			files = None
##			current_dir = folder
##			for subfolder in folder.walk(guess=True, fast=True, files=False):
##				files = Path(subfolder).files()
##				self.all_files.extend(files)
##				imagefiles = [f for f in files if f.split('.')[-1] in self.filetypes]
##				if len(imagefiles)>=self.minimum_size:
##					yield subfolder, imagefiles
"""

...
"""


if __name__=='__main__':
##	import doctest
##	try:
##		doctest.testmod(verbose=False, raise_on_error=True)
##		prinxt 'doctests passed'
##	except:
##		prinxt 'doctests failed'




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