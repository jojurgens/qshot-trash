# doc
from __future__ import absolute_import

__all__ = ['create_asset']

import qshot
import qshot.sql.model as m

from . import db
from . import _base

from qshot import loggers
LOG = loggers.getLogger(__name__)


def create_asset(code, # type: str
                 type = '', # type: str
                 subtype = '', # type: str
                 project = None, # type: qshot.sql.mode.Project | qshot.api.ProjectEntity | int | dict
                 tagstr = '', # type: str
                 status = '', # type: str
                 description = '', # type: str
                 url = '', # type: str
                 priority = 50, # type: int
                 add_to_session = True,
                 commit = True,
                 validate = True,
                 return_type = _base.ReturnTypes.entity,
                 **kwargs):
	"""
	Create an Asset record. The ``project`` and ``code`` arguments are required.

	This only sets the main asset data and links to a project. Thumbnails,
	tasks, shots, notes etc must be added to the new asset afterwards. ::

	   >>> from qshot.api import asset, project
	   >>> PROJECT = project.create('My Happy Project')
	   >>> PROJECT
	   Project(name='My Happy Project', code='my_happy_project', id=...)
	   >>> asset.create_asset(code='ball', type='char', subtype='animal', project=PROJECT)
	   Asset(code='ball', id=4806)
	   >>> asset.create_asset(code='ball', type='animal', project=PROJECT)
	   Traceback (most recent call last):
	   ...
	   UniqueNameError: An Asset named 'ball' already exists on project 'my_happy_project'

	:param str code:
	    The unique code for the asset. Required.
	:param str type:
	    The type/category of the asset, such as *'Char', 'Prop', 'Set', 'Vehicle'*, etc.
	:param str subtype:
	    The subtype of the asset.
	:param mixed project:
	    The project this asset will be linked to. Required.
	:param str tagstr:
	    Tag string for the asset, list separated by *'#'*
	:param str status:
	    The current status of the asset. Not really used as much as it ought
		to in the Qshot gui - the one important status is *'omt'* (omit).
	:param str description:
	    A detailed description of the asset. Not much used.
	:param str url:
	    A link to a webpage associated with the asset.
	:param int priority:
	    The priority level of the asset - meaning it needs t9o get done FAST. Deprecated
	:param bool add_to_session:
	    Determines if the asset should be added to the current database session immediately upon creation.
	:param bool commit:
	    Commit changes to the database immediately.
	:param str return_type: The expected return type of the function.

	"""
	# FixMe: Allow creating assets without project assigned, when doing a dry_run
	# FixMe: Seems this gets commited no matter what
	LOG.notice('Create Asset')
	args = {k: v for k, v in locals().copy().items()}
	args.update(args.pop('kwargs'))
	from .create import _create_entity
	return _create_entity('Asset', **args)

# Removed AssetInfo - used to contain methods _get_assets_in_project()
#   get_projects_with_subtypes() _get_projects_with_descriptions() get_types()
#   get_subtypes() get_techniques(). Last seen in 44117e7b8dba3601e04e769372529dedc3ef324d
