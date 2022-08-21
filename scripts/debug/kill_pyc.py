from __future__ import print_function
import time
from qshot.qsix import raw_input
tm = time.time()

import init
init.add_to_syspath()

import _qshot_bootstrap
_qshot_bootstrap._NO_GUI_PY3_HACK = True
import qshot
from qshot import Path

def main():
	tm = time.time()
	pycs = Path(qshot.PACKAGE_ROOT).walk(pattern='*.pyc', dirs=False)
	files = []

	for f in pycs:
		files.append(f.fslash.str)
		f.remove()
	import pprint
	text = pprint.pformat(files)
	print(text.replace('/', '\\').replace(" u'", " r'").replace(".pyc", ".py"))

if __name__ == '__main__':
	main()
	raw_input('')

