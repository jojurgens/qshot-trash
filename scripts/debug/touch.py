from __future__ import print_function
import time
from qshot.qsix import raw_input
tm = time.time()

import init
init.add_to_syspath()

import qshot
from qshot import Path

def main():
	tm = time.time()
	files = Path(qshot.PACKAGE_ROOT).walk(pattern=['*.py','*.pyw','*.txt', '*.png', '*.jpg', '*.jpeg'], dirs=False)
	count = 0
	errors = 0
	for f in files:
		count += 1
		try:
			f.touch()
			print(f)
		except Exception as err:
			print('ERROR: %s - %s' % (f, repr(err)))
			pass
	print('Touched', count, 'in', round(time.time()-tm, 5), 'seconds')

if __name__ == '__main__':
	main()
	raw_input('')

