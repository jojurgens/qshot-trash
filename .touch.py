import time
tm = time.time()
from qpath import Path

def main():
	tm = time.time()
	files = Path(Path(__file__).parent).walk(pattern=['*.py','*.txt','*.png', '*.jpg', '*.jpeg'], dirs=False)
	count = 0
	errors = 0
	for f in files:
		count += 1
		try:
			f.touch()
		except Exception as err:
			print 'ERROR: %s - %s' % (f, repr(err))
			pass
	print 'Touched', count, 'in', round(time.time()-tm, 5), 'seconds'

if __name__ == '__main__':
	main()
	raw_input('')

