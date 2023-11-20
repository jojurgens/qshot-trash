from __future__ import absolute_import
from .qpath import Path, PathStr, path2str
from .qpath import FILETYPES_DOCUMENT, FILETYPES_IMAGE, FILETYPES_MOVIE, FILETYPES_3D
from ._scandir.scandir import scandir, walk as scandir_walk

"""
We need to rename Path to something else, to avoid confusing it with pathlib.Path
QPath
Qpath
qpath

`QPath` is inconsistent with standard Python naming

`Qpath` looks typographically ugly

`qpath` is inconsistent as well, though there are SOME lowercase classes in Python's standard library:

* collections.defaultdict
* collections.deque
* functools.partial
"""
from .qpath import Path as Qpath
from .qpath import Path as qpath