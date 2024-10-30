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

try:
	ResolvableEntity   = Union[Base, EntityBase, Entity, sdict, dict, int]
	ResolvableProject  = Union[Project, ProjectEntity, sdict, dict, int, str]
	REsolvableUser     = Union[User, UserEntity, sdict, dict, int, str]
	ResolvableAsset    = Union[Asset, AssetEntity, Asset, sdict, dict, int]
	ResolvableUser     = REsolvableUser # oops, typo above
	ResolvableSequence = Union[Sequence, SequenceEntity, sdict, dict, int]
	ResolvableShot     = Union[Shot, ShotEntity, sdict, dict, int]
	ResolvableVersion  = Union[Version, VersionEntity, sdict, dict, int]
	ResolvableTask     = Union[Task, TaskEntity , sdict, dict, int]
	ResolvableTaskGroup= Union[TaskGroup, Entity , sdict, dict, int]
	EntityObject = Union[Base, EntityBase, Entity, sdict, dict] # NOT int!
	ProjectObject = Union[Project, ProjectEntity, sdict, dict] # NOT int!
	AssetObject    = Union[Asset, AssetEntity, Asset, sdict, dict] # NOT int!
	SequenceObject = Union[Sequence, SequenceEntity, sdict, dict] # NOT int!
	ShotObject     = Union[Shot, ShotEntity, sdict, dict] # NOT int!
except:
	# Somehow this fails with Py2 in Nuke 12...
	ResolvableEntity=ResolvableProject=REsolvableUser=ResolvableAsset = list
	ResolvableUser=ResolvableSequence=ResolvableVersion=ResolvableTask=ResolvableTaskGroup = list
	EntityObject=ProjectObject=AssetObject=SequenceObject=ShotObject = list

# All data types in Sql columns that we may use in filters:
try:
	filterable_type = Union[str, int, float, bool, dt.datetime]
except:
	# Avoid problems in Nuke 12...
	filterable_type = [str, int, float, bool, dt.datetime]

try:
	table_types = Union[TABLE_LIST]
except:
	try:
		table_types = Union[
			Activity, Asset, Assetfile, Audiofile, Candidate, Client, ColumnSchema, Computer,
			Config, CustomColumn, CutItem, Cutlist, Department, GitLog, Movie, Note,
			PlayItem, Playlist, Position, Project, ProjectCost, ProjectFile, ProjectService,
			PublishEvent, Renderjob, Reply, Retired, Role, Scene, SchemaColumnDefault, Sequence,
			Service, Shot, Shotgroup, Skattefunn, Slate, SmLightSetup, Software, SoftwareAssignment,
			Stuff, Take, Task, TaskGroup, TaskGroupDefault, TaskWork, TidsBiffen, User,
			UserService, Version
		]
	except:
		# Puke 12 whatev...
		table_types = list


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
