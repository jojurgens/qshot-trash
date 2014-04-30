import time
import UserList
import os

class FileList(UserList.UserList):

	def __init__(self, *args):
		self.data = []
		if args is not None:
			# XXX should this accept an arbitrary sequence?
			if len(args)==1:
				if isinstance(args[0], list) or isinstance(args[0], tuple):
					self.data[:] = args[0]
				elif isinstance(args[0], UserList.UserList):
					self.data[:] = args[0].data[:]
				else:
					self.data = [args[0]]
			else:
				self.data = list(args)

		from qrender._dependencies.qpath import Path # av
		for i, d in enumerate(self.data):
			if not isinstance(d, Path):
				if d is None:
					self.data[i] = None
				else:
					self.data[i] = Path(d)

	def createDirs(self):
		'''Create all folders in list if they don't exist.

		This assumes that any entry that ends with an extension is a file, and so
		will not create it. For example... ::

		   C:/banana          # will be created
		   C:/banana/foo      # will be created
		   C:/banana/foo.bar  # ignored
		   C:/banana/.foobar  # will be created

		Returns tuple of folders that were created, folders that already existed and
		items that were ignored.
		'''
		created, exist, ignored = FileList(), FileList(), FileList()
		for p in self.data:
			name = p.name # WHY NONE?
			if name and '.' in name and not name.startswith('.'):
				ignored.append(p)
			elif p.exists():
				exist.append(p)
			else:
				created.append(p.mkdir())
		return created, exist, ignored
	mkdirs = createDirs


	def sorted(self,
			   newest=True, oldest=False, created=False, modified=True,
			   largest=False, smallest=False):
		'''
		Returns given list of files sorted by given key.

		When sorting by date, pass ``created`` or ``modified`` (default) to decide
		which date to sort by.

		Returns :class:`~qbrain.files.fileList.FileList`
		'''
		ff = self.data
		if oldest + largest + smallest > 0:
			newest = False # magic
		if oldest + largest + smallest > 1:
			raise KeyError, 'Only one argument can be True'

		ff = filter(lambda f: os.path.exists(f), ff)

		if newest or oldest:
			if created:
				ff = sorted(ff, key=lambda f: os.path.getctime(f))
			else:
				ff = sorted(ff, key=lambda f: os.path.getmtime(f))

			if newest:
				ff = ff[::-1]
		elif largest or smallest:
			ff = sorted(ff, key=lambda f: os.path.getsize(f))
			if largest:
				ff = ff[::-1]

		return self.__class__(ff)


	def newest(self):
		return self.sorted(newest=True)[0]
	def oldest(self):
		return self.sorted(oldest=True)[0]
	def smallest(self):
		return self.sorted(smallest=True)[0]
	def largest(self):
		return self.sorted(largest=True)[0]


def test_sorted():
	from qrender._dependencies.qpath import Path
	files = Path(r'C:\Python25\Lib\site-packages').files()
	first = files[0]
	files.append(r'C:\Python25\Lib\site-packages\fluffybunny.pl')
	del(files[0])

	sort_newest = files.sorted(newest=1)
	sort_oldest = files.sorted(largest=1)
	sort_smallest = files.sorted(smallest=1)
	sort_largest = files.sorted(largest=1)
	pass
try:
	# circlejerk (core.element)
	from qrender._dependencies.qpath import Path
except:
	pass


def moveRange(targetFolderName, start, end, files, returnRemaining=True):
	'''Moves a range of numbered files.

	Typical use of this would be to sort a rendered sequence into separate shot folders.

	You can pass start as None to save some typing; it will simply start at
	the first frame in source folder.

	Returns tuple of list of new paths for files that were moved, and list
	of files that remain in source folder. ::

	  files = Path(...).files('*.png')
	  moved, files = moveRange('s001', 0, 281, files)
	  moved, files = moveRange('s002', None, 371, files)
	  moved, files = moveRange('s003', None, 428, files)
	'''
	target = Path(root, targetFolderName).mkdir()
	start = start and start or int(files[0].splitnum()[1])
	byNum = {}
	for f in files:
		num = int(f.splitnum()[1])
		byNum[num] = f

	moved = []
	for i in range(start, end+1):
		if i in byNum:
			moved.append(byNum[i].move(target)) # todo? move: source file>dest folder
			del(byNum[i])

	return moved, byNum.values()
'''
y = 4; i = 0
fof = fem/str(y)
fof.mkdir()
for p in files:
	if i==2000:
		y += 1
		fof = fem/str(y)
	p.move(fof)
	print i, fof
	i += 1
'''

#root = r'I:\_ANIMATION\QuickTime h264\Quicktime h264 - Donald Duck\new folder'
#files = Path(root).files('*.png')
#moved, files = moveRange('s019', None, 2953, files)

if __name__=='__main__':

	ff = FileList(
		Path().temp,
		'c:/banana/monkey',
		'c:/banana/foo.bar',
		'c:/banana/.foobar'
		).createDirs()




	test_sorted()

	import time
	tm = time.time()
	for i in range(0,10000):
		FileList(range(0,10000))
	print 'class', round(time.time()-tm, 5), 'seconds'
	tm = time.time()
	for i in range(0,10000):
		list(range(0,10000))
	print 'function', round(time.time()-tm, 5), 'seconds'
	for i in range(0,10000):
		range(0,10000)
	print 'nothing', round(time.time()-tm, 5), 'seconds'


	a = FileList([1,2,3,4])
	b = FileList(1,2,3,4)
	c = FileList(1)
	d = FileList()

	assert FileList([1,2,3,4]) == [1, 2, 3, 4]
	assert FileList(1,2,3,4) == [1, 2, 3, 4]
	assert FileList(1) == [1]
	assert FileList() == []

	for f in a:
		print f
	pass