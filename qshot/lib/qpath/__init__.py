from __future__ import absolute_import
if 'dev' in __file__.lower():
	from .qpath2 import Qpath as Path, PathStr2 as PathStr, path2str
else:
	from .qpath import Path, PathStr, path2str
from .qpath2 import Qpath, PathStr2
from .qpath import FILETYPES_DOCUMENT, FILETYPES_IMAGE, FILETYPES_MOVIE, FILETYPES_3D
from ._scandir.scandir import scandir, walk as scandir_walk