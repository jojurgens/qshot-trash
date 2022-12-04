from __future__ import absolute_import
if 'dev' in __file__:
    from .qpath2 import Path, PathStr, path2str
    from .qpath2 import FILETYPES_DOCUMENT, FILETYPES_IMAGE, FILETYPES_MOVIE, FILETYPES_3D
else:
    from .qpath import Path, PathStr, path2str
    from .qpath import FILETYPES_DOCUMENT, FILETYPES_IMAGE, FILETYPES_MOVIE, FILETYPES_3D

from ._scandir.scandir import scandir, walk as scandir_walk