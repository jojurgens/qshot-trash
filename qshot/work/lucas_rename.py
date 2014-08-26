import time
from qshot import Path



if __name__=='__main__':
	filelist = Path(__file__).parent.files('*.png')

	files = {}
	for f in filelist:
		stem = f.stem
		x = int(stem[8:10])
		y = int(stem[12:15])
		if x>9 or y>9:
			continue
		files.setdefault(x, [])
		files[x].append(f)

	rename = []
	x = 1001
	numbers = []
	for i, xchunck in enumerate(sorted(files.keys())):
		yfiles = sorted(files[xchunck])
		y = 0
		for f in yfiles:
			#print x+y, f.stem
			rename.append([f, (x+y)])
			print f.stem, i, x, y, (x+y), (x+y) in numbers
			numbers.append(x+y)
			y += 10
		x += 1


	satan = []
	for r in sorted(rename):
		print '%s - %s' % (r[0].stem,r[1])
		satan.append((r[1],r[0]))
	satan.sort()
	#assert len(set(satan)) = len(rename)

	#raw_input('Happy, bitch? Press Enter to rename files')
	parentdir = rename[0][0].parent
	targetdir = parentdir / 'rename'
	if targetdir.exists():
		targetdir = parentdir / 'rename2'
		if targetdir.exists():
			targetdir = parentdir / 'rename3'
			if targetdir.exists():
				targetdir = parentdir / 'rename4'

	targetdir.mkdir()

	for r in sorted(rename):
		f, num = r
		target = targetdir/'displacement.%04d.png' % num
		f.copy(target)

	print 'Done'
	targetdir.startfile()
	time.sleep(1)

