import os, sys
import unittest
from unittest.mock import patch
import unittest

from qshot.qsix import map2, range2

os.environ['QSHOT_SQLITE'] = 'True'
os.environ['RUNNING_UNITTEST'] = 'True'

_PY3 = sys.version_info.major==3
if _PY3:
	def map2(typ, values):
		return list(map2(typ, values))


from qshot.lib.qpath.file_sequence import *
import qshot.lib.qpath.file_sequence as imq
from qshot.lib.qpath._scandir.scandir import GenericDirEntry

class FakeFastWalkHack(object):
	def __init__(self, path):
		self.path = path

class Test_Functions(unittest.TestCase):
	def test_padding(self):
		entr = scandir_dir_entries
		assert imq.padding(entr('a01','a02','a03'))       == 2
		assert imq.padding(entr('a001','a002','a003'))    == 3
		assert imq.padding(entr('a1','a10','a100'), errors='ignore')  == -1
		try:
			imq.padding(entr('a1','a10','a100'), errors='strict')
			raise Exception('ShouldaRaised')
		except ValueError:
			padding
		assert imq.padding(entr('a0001','a0010','a0100')) == 4

		assert imq.padding(entr('a01','a02','a03'),       '#')       == '##'
		assert imq.padding(entr('a001','a002','a003'),    '#')    == '###'
		#asert imq.padding(entr('a1','a10','a100'),       '#')       == -1
		assert imq.padding(entr('a0001','a0010','a0100'), '#') == '####'

		assert imq.padding(entr('a01','a02','a03'),    '%')       == '%02d'
		assert imq.padding(entr('a001','a002','a003'), '%')    == '%03d'
		#assertimq.padding(entr('a1','a10','a100'),    '%')       is -1
		assert imq.padding(entr('a0001','a0010','a0100'), '%') == '%04d'

	def test_extract_frameranges(self):
		##frames = map2(FakeFastWalkHack,
		##             ['/movie/frame.%04d.exr'%i for i in (1,2,3,6,7,10,11,12)])
		frames = ['/movie/frame.%04d.exr'%i for i in (1,2,3,6,7,10,11,12)]
		frameranges = imq.extract_frameranges(frames)
		for what, expect in {'existing': [1, 2, 3, 6, 7, 10, 11, 12],
		                     'existing_ranges': [[1, 2, 3], [6, 7], [10, 11, 12]],
		                     'existing_ranges_str': '1-3, 6-7, 10-12',
		                     'missing': [4, 5, 8, 9],
		                     'missing_ranges': [[4, 5], [8, 9]],
		                     'missing_ranges_str': '4-5, 8-9',
		                     'overshoot': [],
		                     'overshoot_ranges': [],
		                     'overshoot_ranges_str': ''}.items():
			assert frameranges[what] == expect, (what, expect, frameranges[what])

		#frames = ['/movie/frame.%04d.exr'%i for i in (3,4,5,6,7)]
		frameranges = imq.extract_frameranges((3,4,5,6,7))
		for what, expect in {'existing': [3, 4, 5, 6, 7],
		                     'existing_ranges': [[3, 4, 5, 6, 7]],
		                     'existing_ranges_str': '3-7',
		                     'missing': [],
		                     'missing_ranges': [],
		                     'missing_ranges_str': '',
		                     'overshoot': [],
		                     'overshoot_ranges': [],
		                     'overshoot_ranges_str': ''}.items():
			assert frameranges[what] == expect, (what, expect, frameranges[what])

		frameranges = imq.extract_frameranges((3,4,5,6,7,11,12), start=5, end=15)
		for what, expect in {'existing': [5, 6, 7, 11, 12],
		                     'existing_ranges': [[5, 6, 7], [11, 12]],
		                     'existing_ranges_str': '5-7, 11-12',
		                     'missing': [8, 9, 10, 13, 14, 15],
		                     'missing_ranges': [[8, 9, 10], [13, 14, 15]],
		                     'missing_ranges_str': '8-10, 13-15',
		                     'overshoot': [3, 4],
		                     'overshoot_ranges': [[3, 4]],
		                     'overshoot_ranges_str': '3-4'}.items():
			assert frameranges[what] == expect, (what, expect, frameranges[what])

	@patch('qshot.lib.qpath.file_sequence.qtp.resolve.split_projectdir', return_value=('foo', 'bar'))
	def test_extract_sequence(self, mock_split_projectdir):
		files = ['c/x.%02d.exr'%i for i in range2(100)]
		files.extend(['b/y.%02d.png'%i for i in range2(100)])
		files.extend(['a/foo.%02d.exr'%i for i in range2(100)])
		files.extend(['a/bar.%02d.png'%i for i in range2(100)])

		tempdir, files = tempfiles(files)
		files = map2(Path, files)

		# Fails because splitty thing requires project!
		imseqs = imq.extract_sequences(files)
		tempdir.rmtree()

		assert len(imseqs)==4
		assert [im.name for im in imseqs] == ['bar', 'foo', 'y', 'x']
		assert all([len(im.files)==100 for im in imseqs])
		assert (imseqs[0].start, imseqs[0].end) == (0, 99)
		from fnmatch import fnmatch
		for expect in ["<FileSequence *a/bar.%02d.png 0-99>",
					   "<FileSequence *a/foo.%02d.exr 0-99>",
					   "<FileSequence *b/y.%02d.png 0-99>",
					   "<FileSequence *c/x.%02d.exr 0-99*"]:
			assert any([fnmatch(repr(x), expect) for x in imseqs])


##	def test_extract_sequence__duplicate_entries(self):
##		files = ['a/x.%02d.exr'%i for i in range(100)]
##		files += files
##		files = map2(Path, files)
##		x = assert_raises(RuntimeError, imq.extract_sequences, files,
##		                  error_message="Duplicate entries in 'files'",
##						  _remove_imagemagick_trash_hack=False)

def tempfiles(files):
	# FixMe: FileSequence can't work with abstract files, as it does stats() on each file
	tempdir = Path().tempdir()
	for i, f in enumerate(files):
		files[i] = Path(tempdir, f).write('')
	return tempdir, files


class Test_FileSequence(unittest.TestCase):
	def test_none_frames_in_filelist(self):
		files = ['a/x.%02d.exr'%i for i in range2(100)]
		files.append('Thumbs.db')
		files.append('DS.store')
		try:
			FileSequence(files)
			raise Exception('This shoulda raised something')
		except ValueError:
			pass

	@patch('qshot.lib.qpath.file_sequence.qtp.resolve.split_projectdir', return_value=('foo', 'bar'))
	def test_missing_frames(self, mock_split_projectdir):
		files = ['a/x.%02d.exr'%i for i in range2(100)]
		del(files[10:15], files[17])
		tempdir, files = tempfiles(files)

		imseq = FileSequence(files)
		tempdir.rmtree()

		assert len(imseq.files) == 94
		for what, expect in {
			'existing_ranges': [list(range2(0,10)), list(range2(15,22)), list(range2(23,100))],
			'existing_ranges_str': '0-9, 15-21, 23-99',
			'existing': list(range2(0,10)) + list(range2(15,22)) + list(range2(23,100)),
			'missing_ranges': [[10, 11, 12, 13, 14], [22]],
			'missing_ranges_str': '10-14, 22',
			'missing': [10, 11, 12, 13, 14, 22],
			'overshoot_ranges': [],
			'overshoot_ranges_str': '',
			'overshoot': []}.items():
			assert imseq.frameranges[what] == expect, (what, expect, frameranges[what])


class Test_Docs(unittest.TestCase):

	def test_doctests(self):
		import doctest
		doctest.testmod(imq, raise_on_error=False)


def scandir_dir_entries(*files):
	if len(files)==1 and isinstance(files[0], (list, tuple)):
		files = files[0]
	entries = []
	for f in files:
		entries.append(GenericDirEntry(f, os.path.basename(f)))
	return entries

def run():
	def _run_test(cls):
		suite = unittest.TestLoader().loadTestsFromTestCase(cls)
		unittest.TextTestRunner(verbosity=3).run(suite)
	_run_test(Test_Functions)
	_run_test(Test_FileSequence)
	_run_test(Test_Docs)



if __name__=='__main__':
	unittest.main()