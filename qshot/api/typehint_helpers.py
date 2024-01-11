from typing import Union

from qshot import sdict
from qshot.sql.model import *
from qshot.sql.model_task import *
from qshot.sql.model_asset import *
from qshot.entities.version.model import Version
from qshot.sql.base import Base, EntityBase
from .entitylist import *
from .entitylist_base import EntityList, Entity

ResolvableEntity   = Union[Base, EntityBase, Entity, sdict, dict,  int]
ResolvableAsset    = Union[Asset, AssetEntity, Asset, sdict, dict,  int]
ResolvableProject  = Union[Project, ProjectEntity, sdict, dict,  int, str]
ResolvableSequence = Union[Sequence, SequenceEntity, sdict, dict,  int, str]
ResolvableVersion  = Union[Version, VersionEntity, sdict, dict,  int]

if 0:
	# Some code for testing in IDE
	from .project import create
	create.create_project(
		code = 'skjjs',
		agency='skjjs'
	)

	v = Version(
		code = 'jjs',
	)
	v.code = 233

	ass = Asset2()
