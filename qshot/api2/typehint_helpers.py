try:
	from typing import Union
except:
	Union = list # py27

import datetime as dt
from qshot import sdict
from qshot.sql.model import *
from qshot.sql.model_task import *
from qshot.entities.version.model import Version
from qshot.sql.base import Base, EntityBase
from .entitylist import *
from .entitylist_base import EntityList, Entity

ResolvableEntity   = Union[Base, EntityBase, Entity, sdict, dict, int]
ResolvableAsset    = Union[Asset, AssetEntity, Asset, sdict, dict, int]
ResolvableProject  = Union[Project, ProjectEntity, sdict, dict, int, str]
REsolvableUser     = Union[User, UserEntity, sdict, dict, int, str]
ResolvableUser     = REsolvableUser # oops, typo above
ResolvableSequence = Union[Sequence, SequenceEntity, sdict, dict, int, str]
ResolvableVersion  = Union[Version, VersionEntity, sdict, dict, int]
ResolvableTask     = Union[Task, TaskEntity , sdict, dict, int]
ResolvableTaskGroup= Union[TaskGroup, Entity , sdict, dict, int]

EntityObject = Union[Base, EntityBase, Entity, sdict, dict] # NOT int!
ProjectObject = Union[Project, ProjectEntity, sdict, dict] # NOT int!

# All data types in Sql columns that we may use in filters:
filterable_type = Union[str, int, float, bool, dt.datetime]

try:
	table_types = Union[TABLE_LIST]
except:
	table_types = Union[
		Activity, Asset, Assetfile, Audiofile, Candidate, Client, ColumnSchema, Computer,
		Config, CustomColumn, CutItem, Cutlist, Department, GitLog, Movie, Note,
		PlayItem, Playlist, Position, Project, ProjectCost, ProjectFile, ProjectService,
		PublishEvent, Renderjob, Reply, Retired, Role, Scene, SchemaColumnDefault, Sequence,
		Service, Shot, Shotgroup, Skattefunn, Slate, SmLightSetup, Software, SoftwareAssignment,
		Stuff, Take, Task, TaskGroup, TaskGroupDefault, TaskWork, TidsBiffen, User,
		UserService, Version
	]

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

	ass = Asset()
