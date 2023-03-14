import sys
from qshot.qsix import range2
sys.path.insert(0, '../../')
from qpath import Path, scandir, scandir_walk
from qpath.file_sequence import extract_sequences

def scandir_imseqs():
	import string
	import random
	def randstr():
		return ''.join(random.choice(
		    string.ascii_uppercase + string.digits) for x in range2(random.randint(10,100)))

	tempdir = Path().tempdir()
	for i in range2(1,21):
		tempdir.mkfile('x.%02d.exr' % i).write(randstr())
		tempdir.mkfile('x.%02d.jpg' % i).write(randstr())
		tempdir.mkfile('x.%02d.exr' % i).write(randstr())
		tempdir.mkfile('x.%02d.jpg' % i).write(randstr())

	files = [f for f in scandir(tempdir)]

	imseqs = extract_sequences(files)
	exr = imseqs[0]
	jpg = imseqs[1]

	assert exr._path
	assert '%02d.exr' in exr._path
	assert '%02d.jpg' in jpg._path
	assert exr.padding == 2
	assert exr.start == 1
	assert exr.end == 20
	assert exr.name == 'x'


if __name__=='__main__':
	scandir_imseqs()