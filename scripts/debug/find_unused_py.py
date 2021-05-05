"""
Seardy for Python files where no corresponding pyc file exists - indicating
that perhaps it's no longer in use
"""
from __future__ import print_function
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
	files = Path(qshot.ROOT).walk(pattern=['*.py'], dirs=False)
	for f in files:
		tokens = f.splitall()
		if any([x in tokens for x in ('splashscreens','work','trash', '_deprecated',
		                              'trash','docs','external','ui','nuke','qube',
		                              'spiceworks','projects','simpleGrid','demos',
		                              'docs_api','tank','sm','style', 'ms_project_sync',
		                              '_maintenance', 'maya', 'dragon', '_fake_pymel') ]):
			continue
		if any([f.endswith(x) for x in ('_deprecated.py','_trash.py', '_ui.py')]):
			continue
		if not (f+'c').exists():
			print(f)
if __name__ == '__main__':
	main()

