import time
tm = time.time()
from qpath import Path
print 'import path in', round(time.time()-tm, 5), 'seconds'

def main():
	tm = time.time()
	pycs = Path(Path(__file__).parent).walk(pattern='*.pyc', dirs=False)
	#print '\r'.join(pycs.files)
	files = []

	for f in pycs:
		if f.endswith('_google.pyc'):
			continue
		print f
		files.append(f)
		f.remove()
	print 'Deleted', len(files), 'in', round(time.time()-tm, 5), 'seconds'

if __name__ == '__main__':
	main()
	raw_input('')

