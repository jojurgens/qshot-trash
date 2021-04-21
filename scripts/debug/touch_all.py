from __future__ import print_function
import os,sys,time
sys.path.insert(0, os.path.dirname(__file__))
tm = time.time()

import init
init.add_to_syspath()

import qshot
from qshot import Path

def main():
	EXTS = {}
	tm = time.time()
	files = Path(qshot.PACKAGE_ROOT).walk(dirs=False)
	count = 0
	errors = 0
	for f in files:
		if f.ext in ('.pyc','.pyd') or '.git' in f:
			continue
		count += 1
		EXTS.setdefault(f.ext, 0)
		EXTS[f.ext] += 1
		try:
			f.touch()
		except Exception as err:
			print('ERROR: %s - %s' % (f, repr(err)))
			pass
	print('Touched', count, 'in', round(time.time()-tm, 5), 'seconds')

if __name__ == '__main__':
	main()
	raw_input('')

