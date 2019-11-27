import os
_BACKSLASH_REFACTOR = os.getenv('BACKSLASH_REFACTOR', False)
#_BACKSLASH_REFACTOR = 'qshot-dev' in __file__

if _BACKSLASH_REFACTOR:
	from qpath_backslash import Path, PathStr, path2str
else:
	from qpath import Path, PathStr, path2str

from qpath import FILETYPES_DOCUMENT, FILETYPES_IMAGE, FILETYPES_MOVIE, FILETYPES_3D
from qpath import Path as Path1
from qpath_backslash import Path as Path2