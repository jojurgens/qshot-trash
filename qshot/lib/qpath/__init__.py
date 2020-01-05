import os
import _qshot_bootstrap
_yahyah = False
if _qshot_bootstrap.DEV:
	try:
		from qpath import Path, PathStr
		from qpath import Path as Path1
		from qpath import Path as Path2
		from qpath.qpath import path2str
		from qpath import pathstr
		from qpath.qpath import FILETYPES_DOCUMENT, FILETYPES_IMAGE, FILETYPES_MOVIE, FILETYPES_3D
		_yahyah = True
	except ImportError:
		pass
	
if not _yahyah:
	_BACKSLASH_REFACTOR = os.getenv('BACKSLASH_REFACTOR', False)
	_BACKSLASH_REFACTOR = 'qshot-dev' in __file__

	if _BACKSLASH_REFACTOR:
		from qpath2 import Path, PathStr, path2str
	else:
		from qpath1 import Path, PathStr, path2str

	from qpath1 import FILETYPES_DOCUMENT, FILETYPES_IMAGE, FILETYPES_MOVIE, FILETYPES_3D
	from qpath1 import Path as Path1
	from qpath2 import Path as Path2