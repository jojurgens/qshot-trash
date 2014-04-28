import time

import qpath
from qshot.lib.qpath import Path
import qshot.lib.helpers as h

# Needed by FileList, ImSeq; not by Path:
import qlib.dicts as dct


if __name__=='__main__':
	h = Path(h.__file__.replace('.pyc', '.py'))
	dct = Path(dct.__file__.replace('.pyc', '.py'))
	pth_lib = Path(qpath.__file__).parent / '_dependencies'

	file_pairs = ([h, (pth_lib/'helpers.py')],
	              [dct, (pth_lib/'dict.py')])

	for source, target in file_pairs:
		print 'Copy %s\n to  %s\n' % (source, target)
		source.copy(target, overwrite=True)