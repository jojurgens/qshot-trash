from __future__ import absolute_import
from qshot.qsix import long

__all__ = ['create_asset']

import time
import qshot
import qshot.sql.model as m

from . import db
from . import _base

from qshot import loggers
LOG = loggers.getLogger(__name__)


def create_asset(code, type='',
                 project = None,
                 assert_unique = True,
                 add_to_session = True,
                 commit = True,
                 **kwargs):
	"""
	Create an Asset record. The ``project`` and ``code`` arguments are required.

	This only sets the main asset data and links to a project. Thumbnails,
	tasks, shots, notes etc must be added to the new asset afterwards.
	::
	   >>> import
	   >>> from qshot.api import asset, project
	   >>> PROJECT = project.create('My Happy Project')
	   >>> PROJECT
	   Project(name='My Happy Project', code='my_happy_project', id=...)
	   >>> asset.create(code='monkey', type='char', subtype='animal', project=PROJECT)
	   Asset(code='monkey', id=4806)
	   >>> asset.create(code='monkey', type='animal', project=PROJECT)
	   Traceback (most recent call last):
	   ...
	   UniqueNameError: An Asset named 'monkey' already exists on project 'my_happy_project'
	"""
	# FixMe: Allow creating assets without project assigned, when doing a dry_run
	# FixMe: Seems this gets commited no matter what
	LOG.notice('Create Asset')
	args = dict((k,v) for k,v in locals().copy().items()
	                  if k not in ('assert_unique', 'add_to_session', 'commit',
	                               'kwargs', 'project', 'code'))
	args.update(kwargs)
	# Check that all values passed in kwargs are actual columns in asset
	columns, wrongness = m.Asset.columns(), []
	for k in sorted(args.keys()):
		if k not in columns:
			wrongness.append(k)
	if wrongness:
		raise qshot.exc.SchemaError("Asset has no column(s) named %s" % ', '.join(wrongness))

	if not code:
		raise ValueError('Code missing')
	project = _base.resolve('Project', project['id'],
							precommit=qshot.constants.precommit_false)

	if assert_unique:
		if not project or project.id is None:
			# project must be comitted in order to check uniqueness. Probably stupid
			raise qshot.exc.ArgumentError('Cannot check uniqueness of asset name when no project '
			                          'specified, or project hasn\'t been comitted yet')
		assets_w_same_code = db.execute_query(
		    "SELECT id, code from Asset where code='%s' and project_id=%s" % (code, project.id))
		if assets_w_same_code:
			raise qshot.exc.UniqueNameError("An Asset named '%s' already exists on project '%s'"
			                           % (code, project.code))

	ENTITY = m.Asset(code, project, **args)
	if add_to_session or commit:
		ENTITY.add_to_session()

	if commit:
		ENTITY.commit()
		from . import cache
		cache.AssetCache._clear_cache()
		cache.AssetCache2._clear_cache()
		AssetInfo.clear()
	return ENTITY
# Removed AssetInfo - used to contain methods _get_assets_in_project()
#   get_projects_with_subtypes() _get_projects_with_descriptions() get_types()
#   get_subtypes() get_techniques(). Last seen in 44117e7b8dba3601e04e769372529dedc3ef324d