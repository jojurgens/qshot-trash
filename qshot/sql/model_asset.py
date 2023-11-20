if __name__=='__main__':
	import sys
	sys.argv.append('-testdb')


	def foo():
		from qshot.sql.model import Project, Asset2, AssetVariant, ProjectFile, PublishEvent
		prj = Project('MyHappyMovie', path_root='/foo')
		asset = Asset2('ball', project=prj)
		variant = AssetVariant('foo_var', project=prj, asset=asset)
		pf       = ProjectFile('/foo/gagaga\\my_file.xyz', project=prj)
		variant.files = [pf]

		pub      = PublishEvent('pub', project=prj)

		pf.variant

		sys.exit(0)
	foo()

import qshot
from ._sqlalchemy_imports import *
from . import base
from .model_task import _make_column
from . import helpers as sqh

from datetime import datetime

if 0:
	# Need to fake import model here for type hinting to work
	from sqlalchemy.orm.attributes import InstrumentedAttribute
	from .model import Project, ProjectFile, PublishEvent

"""
Assets have a o2m relationship to AssetVariant
AssetVariants have a o2m relationship to AssetPublish
All AssetPublishes are also connected to the original Asset that the AssetVariant is connected to

All AssetVariants have a property called step: model, rig, look etc
All assets are connected to multiple Tasks, that also have a step property
AssetVariants are connected one-to-one to the corresponding Asset task with the same step
"""

def string(key, conf, no_events=False, **kwargs):
	return


class Asset2(
	base.EntityBase,
	base.DeclarativeBase,
	base.ProjectLink_mixin,
	base.Thumbnail_mixin
	):
	__tablename__ =  'Asset2'
	__repr_columns__ = [['projectname', 'code'], 'type']

	_column_config = {
		'docstrings': {
			'type': (
				'Distinguish between different asset categories, '
				'such as *char, prop, set, vehicle* and *setdress*'
			),
			'name': 'Gui friendly version of the path',
			'url': 'Link to web page'
		}
	}
	_column = lambda k, t, cnf=_column_config, **kwargs: _make_column(k, t, cnf, **kwargs)

	code         = _column('code',        String(64))   # type: str | InstrumentedAttribute
	type         = _column('type',        String(64))   # type: str | InstrumentedAttribute
	subtype      = _column('subtype',     String(64))   # type: str | InstrumentedAttribute
	shortname    = _column('shortname',   String(64))   # type: str | InstrumentedAttribute
	status       = _column('status',      String(16))   # type: str | InstrumentedAttribute
	description  = _column('description', Text)         # type: str | InstrumentedAttribute
	tagstr       = _column('tagstr',      Text)         # type: str | InstrumentedAttribute
	url          = _column('url',         String(256))  # type: str | InstrumentedAttribute


class AssetVariant(base.EntityBase,
				   base.DeclarativeBase,
                   base.ProjectLink_mixin,
                   base.Thumbnail_mixin):
	__tablename__ =  'AssetVariant'

	_column_config = {
		'docstrings': {
			'code': 'foo',
			'name': 'Gui friendly version of the path'
		}
	}
	_column = lambda k, t, cnf=_column_config, **kwargs: _make_column(k, t, cnf, **kwargs)

	def __init__(self, *args, **kwargs):
		# Set project first; since we will need in order to remove project path root from file path
		if 'project' not in kwargs:
			raise qshot.exc.ArgumentError("'project' must be passed when initializing ProjectFile records")
		if kwargs.get('path_base'):
			# We normally extract path_base from code, unless it's passed explicitely
			self.path_base = kwargs.pop('path_base')
		super(AssetVariant, self).__init__(*args, **kwargs)


	code        = _column('code',       String(256))  # type: str      | InstrumentedAttribute
	name        = _column('name',       String(256))  # type: str      | InstrumentedAttribute
	path_root   = _column('path_root',  String(256))  # type: str      | InstrumentedAttribute
	path        = _column('path',       String(256))  # type: str      | InstrumentedAttribute
	filename    = _column('filename',   String(256))  # type: str      | InstrumentedAttribute
	filetype    = _column('filetype',   String(16))   # type: str      | InstrumentedAttribute
	full_path   = _column('full_path',  String(256))  # type: str      | InstrumentedAttribute
	_link_code  = _column('_link_code', String(256))  # type: str      | InstrumentedAttribute

	step        = _column('step',       String(256))  # type: str      | InstrumentedAttribute
	created     = _column('created',    DateTime)     # type: datetime | InstrumentedAttribute
	modified    = _column('modified',   DateTime)     # type: datetime | InstrumentedAttribute
	exists      = _column('exists',     Boolean)      # type bool      | InstrumentedAttribute
	size        = _column('size',       BigInteger)   # type int       | InstrumentedAttribute
	tagstr      = _column('tagstr',     String(2048)) # type str       | InstrumentedAttribute
	comments    = _column('comments',   Text)         # type str       | InstrumentedAttribute
	data        = _column('data',       PickleType,
				  		  no_events=True)             # type dict      | InstrumentedAttribute
	audit       = _column('audit',      String(256))  # type str       | InstrumentedAttribute
	_thumbnail  = _column('_thumbnail', String(128),
							   no_events=True)        # type str       | InstrumentedAttribute

	# type hinting helpers
	files      = [] # type: list[ProjectFile]  | InstrumentedAttribute
	publishes  = [] # type: list[PublishEvent] | InstrumentedAttribute

	def __init__(
		self,
		code             = '',    # type: str
		name             = '',    # type: str
		path_root        = '',    # type: str
		path             = '',    # type: str
		filename         = '',    # type: str
		filetype         = '',    # type: str
		full_path        = '',    # type: str
		_link_code       = '',    # type: str
		step             = '',    # type: str
		created          = None,  # type: datetime
		modified         = None,  # type: datetime
		exists           = False, # type bool
		size             = None,  # type int
		tagstr           = None,  # type str
		comments         = '',    # type str
		data             = None,  # type dict | None
		audit            = '',    # type str
		#thumbnail       = '',    # type dict | None
		project          = None,  # type: Project
		asset            = None,  # type: Asset2
		files            = None,  # type: list[ProjectFile] | None
		publishes        = None   # type: list[PublishEvent] | None
		):
		args = {
			k: v for k, v in locals().copy().items()
			if k not in ('self', '__class__') and v not in (None, '', False)
		}
		super(AssetVariant, self).__init__(**args)


sqh.setup_one_to_many(Asset2, AssetVariant, one_attr='asset', backref='variants')

##class AssetVersion(base.EntityBase,
##				   base.DeclarativeBase,
##                   base.ProjectLink_mixin,
##                   base.Thumbnail_mixin):


"""
# children - Downstream Variant records ( special variants derrived from default )
# parents - Upstream Variant records ( default )
_prfile_2_prfile = sq.Table(
	'x_projectfile_self',
	base.DeclarativeBase.metadata,
	sq.Column("parent_id", sq.Integer, sq.ForeignKey("ProjectFile.id"), primary_key=True),
	sq.Column("child_id", sq.Integer, sq.ForeignKey("ProjectFile.id"), primary_key=True),
)

children = sq.relationship(
	'ProjectFile',
	secondary     = _prfile_2_prfile,
	primaryjoin   = (id==_prfile_2_prfile.c.parent_id),
	secondaryjoin = (id==_prfile_2_prfile.c.child_id),
	backref       = 'parents')
"""
##from .model import ProjectFile, PublishEvent, Task




##
##AssetVariant.asset = sqh.setup_one_to_many(
##	AssetVariant, ProjectFile,
##	first_attr='variant', second_attr='publishes', lazy='select'
##)
##_relatuionshop = sqh.setup_one_to_many(
##	AssetVariant, PublishEvent,
##	first_attr='variant', second_attr='publishes', lazy='select'
##)
##AssetVariant.publishes = _relatuionshop[0]
##PublishEvent.variant = _relatuionshop[0]
##
##_relatuionshop = sqh.setup_many_to_many(
##	AssetVariant, PublishEvent,
##	first_attr='variants', second_attr='tasks', lazy='select'
##)
##AssetVariant.tasks = _relatuionshop[0]
##Task.variants = _relatuionshop[0]