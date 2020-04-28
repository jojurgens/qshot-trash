import os
USE_QPATH2 = False #'-dev' in __file__.lower()

if USE_QPATH2:
	from qpath2 import Path, PathStr, path2str
else:
	from qpath1 import Path, PathStr, path2str

from qpath1 import FILETYPES_DOCUMENT, FILETYPES_IMAGE, FILETYPES_MOVIE, FILETYPES_3D
from qpath1 import Path as Path1
from qpath2 import Path as Path2