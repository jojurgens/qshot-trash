import qshot

if qshot.TYPE_CHECKING:
	from typing import Optional as op
	import datetime
	from qshot.api import ProjectEntity


class AssetPathData:
	def __init__(self, **kwargs):
		self.entity = kwargs['entity'] # type: dict
		self.step = kwargs['step'] # type: str
		self.tpl_args = kwargs['tpl_args'] # type: dict
		self.rootdir = kwargs['rootdir'] # type: Qpath
		self.usdfile = kwargs['usdfile'] # type: Qpath
		#self.stepdir = kwargs['stepdir'] # type: Qpath
		self.variant_names = kwargs['variant_names'] # type: list[str]

	def __repr__(self):
		return '<AssetPathData {entity[code]}, {step}, {rootdir}, variants: {variant_names}'.format(**self.__dict__)


class AssetVariant(qshot.sdict):
	""" *cgpt*
	`AssetVariant` represents a variant of an asset file, holding attributes for:

	- **File Paths & States:** `code`, `name`, `rootdir`, `full_path`, `dev`, `pub`.
	- **Entity Info:** `entity`, `entity_type`, `context_data`.
	- **Flags & Types:** `file_loaded_state`, `is_public`, `is_master`, `placeholder`.
	- **Utility Data:** `asset_type`, `assetname`, sizes, ages for dev and pub states.

	It encapsulates all details needed to manage, load, and display an asset
	variant in a pipeline.

	`AssetVariant` is designed to be flexible and hold all necessary data about an asset file variant to support operations like filtering, path generation, loading, and rendering in a project pipeline.


	`AssetVariant` is a data structure representing a variant of an asset
	file. It contains attributes describing both development (`dev`) and
	published (`pub`) states of the asset, file paths, entity metadata, and
	context data for use in a project pipeline. This class encapsulates
	detailed information about each asset file variant, such as:

	- **Attributes for File Management:**
	  - `code`, `name`, `id`: Identifiers for the asset variant.
	  - `rootdir`, `usdfile`, `full_path`: Various paths related to the asset.
	  - `dev`, `pub`: Dictionaries containing details of development and published versions of the file, such as paths, existence status, creation and modification times.
	  - `thumbnail`: A path or identifier for the file’s thumbnail.

	- **Entity and Context Data:**
	  - `entity`, `entity_type`: Describe the entity this variant is associated with, such as an asset or project file.
	  - `context_data`: Metadata and context information for rendering or using the asset variant in its respective environment.

	- **State Flags:**
	  - `file_loaded_state`: Tracks whether the asset is loaded, referenced, or unloaded in the host application.
	  - `is_public`, `is_master`, `is_file`, `is_dir`: Various booleans indicating the state and type of the asset variant.
	  - `placeholder`: A flag to indicate if the variant is a placeholder (i.e., not a registered project file).

	- **Utility Attributes:**
	  - `asset_type`, `assetname`: General information about the asset type and name.
	  - `dev_age`, `dev_size_bytes`, `dev_size_mb`: Development-related attributes such as file size and age.
	  - `pub_age`, `pub_size_bytes`, `pub_size_mb`: Similar attributes for the published version.

	"""
	def __init__(
		    self,
		    thumbnail,  # type: str
		    entity_type,  # type: str
		    code,  # type: str
		    name,  # type: str
		    id,  # type: int
		    rootdir,  # type: str
		    usdfile,  # type: str
		    hello,  # type: str
		    step,  # type: str
		    dev,  # type: dict
		    pub,  # type: dict
		    entity  # type: dict
		):
		self.thumbnail = thumbnail
		self.entity_type = entity_type
		self.code = code
		self.name = name
		self.id = id
		self.rootdir = rootdir
		self.usdfile = usdfile
		self.hello = hello
		self.step = step
		self.dev = dev
		self.pub = pub
		self.entity = entity


		self.asset_type = ''
		self.assetname = ''
		self.context_data = {}
		self.dev_age = ''
		self.dev_created = None  # type: op[datetime.datetime]
		self.dev_created_str = ''
		self.dev_created_str_short = ''
		self.dev_exists = False
		self.dev_ext = ''
		self.dev_last_seen = None  # type: op[datetime.datetime]
		self.dev_modified = None  # type: op[datetime.datetime]
		self.dev_modified_str = ''
		self.dev_modified_str_short = ''
		self.dev_path = None # type: op[Qpath]
		self.dev_size_bytes = None # type: op[int]
		self.dev_size_mb  = None # type: op[int]
		self.exists = False
		self.file_loaded_state = ''
		self.full_path = ''
		self.link_code = ''
		self.link_type = ''
		self.placeholder = False
		self.project = None  # type: ProjectEntity
		self.pub_age = ''
		self.pub_created = None  # type: op[datetime.datetime]
		self.pub_created_str = ''
		self.pub_created_str_short = ''
		self.pub_exists = False
		self.pub_ext = ''
		self.pub_last_seen = None  # type: op[datetime.datetime]
		self.pub_modified = None  # type: op[datetime.datetime]
		self.pub_modified_str = ''
		self.pub_modified_str_short = ''
		self.pub_path = None # type: op[Qpath]
		self.pub_size_bytes = None # type: op[int]
		self.pub_size_mb = None # type: op[int]
		self.is_public = False
		self.is_master = False
		self.is_file = False
		self.is_dir = False

	def __repr__(self):
		return '<%s %s exists: %s>' % (self.__class__.__name__, self.name, self.exists)

	def copy(self):
		instance = self.__class__('', '', '', '', 0, '', '', '', '', {}, {}, {})
		instance.__dict__ = self.__dict__.copy()
		return instance


class ProjectData(qshot.sdict):
	"""Minimal representation of a project entity, with only the data that QLoad can't live without"""
	def __init__(self, project):
		self.entity_type = project
		self.id = project['id']
		self.code = project['code']
		self.path_root = project['path_root']
		self.path_template = project['path_template']

	def __repr__(self):
		return '<ProjectData %s/%s (%s)' % (self.code, self.id)


class AssetData(qshot.sdict):
	"""Minimal representation of an asset entity, with only the data that QLoad can't live without"""
	def __init__(self, asset):
		self.code = asset['code']
		self.entity_type = 'Asset'
		self.id = asset['id']
		self.type = asset['type']
		self.project = ProjectData(asset['project'])

	def __repr__(self):
		return '<AssetData %s/%s/%i>' % (self.project.code, self.code, self.id)