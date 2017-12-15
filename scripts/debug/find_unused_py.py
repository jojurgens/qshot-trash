"""
Seardy for Python files where no corresponding pyc file exists - indicating
that perhaps it's no longer in use
"""
import time
tm = time.time()
if __name__=='__main__':
	from  init import add_to_syspath
	add_to_syspath()

import qshot
from qshot import Path
# for f in *.png; do mogrify $f; done
def main():
	tm = time.time()
	files = Path(qshot.ROOT_PACKAGE).walk(pattern=['*.png'], dirs=False)
	for f in files:
		tokens = f.splitall()
		if any([x in tokens for x in ('splashscreens',
		                              'trash','docs','external',
		                              'docs_api','tank') ]):
			continue
		print f
		#if any([f.endswith(x) for x in ('_deprecated.py','_trash.py')]):
		#	continue
		#if not (f+'c').exists():
		#	print f
if __name__ == '__main__':
	main()

