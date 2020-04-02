import os
if 'qshot-dev' in __file__:
	_BACKSLASH_REFACTOR = os.getenv('BACKSLASH_REFACTOR', False)
	_BACKSLASH_REFACTOR = 'qshot-dev' in __file__ # ok

	if _BACKSLASH_REFACTOR:
		from qpath2 import Path, PathStr, path2str
	else:
		from qpath1 import Path, PathStr, path2str

	from qpath1 import FILETYPES_DOCUMENT, FILETYPES_IMAGE, FILETYPES_MOVIE, FILETYPES_3D
	from qpath1 import Path as Path1
	from qpath2 import Path as Path2