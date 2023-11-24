from __future__ import absolute_import
from qshot.qsix import long

__all__ = ['AssetInfo',  'create_asset']

import time
import qshot
import qshot.config as CONFIG
import qshot.sql.model as m
Note = m.Note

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
                 return_type = _base.ReturnTypes.entity,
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
	   >>> asset.create(code='ball', type='char', subtype='animal', project=PROJECT)
	   Asset(code='ball', id=4806)
	   >>> asset.create(code='ball', type='animal', project=PROJECT)
	   Traceback (most recent call last):
	   ...
	   UniqueNameError: An Asset named 'ball' already exists on project 'my_happy_project'

	:param str code:
	    The unique code for the asset.
	:param str type:
	    The type category of the asset, such as 'char', 'prop', etc. Defaults to an empty string.
	:param str subtype:
	    The subtype of the asset. This might be deprecated in favor of tags. Defaults to an empty string.
	:param mixed project:
	    The project entity to which this asset will be linked. If not specified, the asset is considered to be without a project.
	:param str tagstr:
	    Tag string for the asset, useful for searches and filtering. Defaults to an empty string.
	:param str status:
	    The current status of the asset, which could be an empty string if not set.
	:param str description:
	    A detailed description of the asset. Defaults to an empty string.
	:param str url:
	    A link to a webpage associated with the asset. Defaults to an empty string.
	:param int priority:
	    The priority level of the asset, affecting its order or importance. Deprecated
	:param bool add_to_session:
	    Determines if the asset should be added to the current database session.
	:param bool commit:
	    Commit changes to the database immediately.
	:param str return_type: The expected return type of the function, which is an entity by default.

	"""
	# FixMe: Allow creating assets without project assigned, when doing a dry_run
	# FixMe: Seems this gets commited no matter what
	LOG.notice('Create Asset')
	args = {k: v for k, v in locals().copy().items()}
	args.update(args.pop('kwargs'))
	from .create import _create_entity
	return _create_entity('Asset', **args)
"""
	args = {
		k:v for k, v in locals().copy().items()
		if k not in (
			'assert_unique', 'add_to_session', 'commit', 'kwargs', 'project', 'code', 'return_type', 'valiodate'
		)
	}
	args.update(kwargs)

	if return_type not in _base.ReturnTypes._all:
		raise qshot.exc.ArgumentError(
			'return_type must be one of %s' % ', '.join(_base.ReturnTypes._all)
		)

	# Check that all values passed in kwargs are actual columns in asset
	columns = m.Asset.columns()
	wrongness = [k for k in sorted(args.keys()) if k not in columns]
	if wrongness:
		raise qshot.exc.SchemaError("Asset has no column(s) named %s" % ', '.join(wrongness))

	if not code:
		raise ValueError('Code missing')
	project = _base.resolve(
		'Project', project['id'], precommit=qshot.constants.precommit_false
	)

	if assert_unique:
		if not project or project.id is None:
			# project must be comitted in order to check uniqueness. Probably stupid
			raise qshot.exc.ArgumentError('Cannot check uniqueness of asset name when no project '
			                          'specified, or project hasn\'t been comitted yet')
		assets_w_same_code = db.execute_query(
		    "SELECT id, code from Asset where code='%s' and project_id=%s" % (code, project.id)
		)
		if assets_w_same_code:
			raise qshot.exc.UniqueNameError(
				"An Asset named '%s' already exists on project '%s'" % (code, project.code)
			)

	if validate:
		errors, warnings = validate_asset_code(code)
		if warnings:
			warnings_str = ', '.join(warnings).capitalize()
			print("Asset code '%s' may contain wrongenes: %s" % (code, warnings_str))
			LOG.warning("Asset code '%s' may contain wrongenes: %s" % (code, warnings_str))
		if errors:
			raise qshot.exc.ValidationError(
				"Asset code '%s' is invalid: %s" % (code, ', '.join(errors).capitalize())
			)

	asset = m.Asset(code, project, **args)
	if add_to_session or commit:
		asset.add_to_session()

	if commit:
		asset.commit()
		from . import cache
		cache.AssetCache._clear_cache()
		cache.AssetCache2._clear_cache()
		AssetInfo.clear()
	return _base.return_result(asset, return_type)

from qshot.lib.helpers import str_safe
def validate_asset_code(code):
	errors = []
	warnings = []
	if ' ' in code:
		errors.append('contains spaces')
	if '_' in code:
		errors.append('contains underscores')
	if code[0].isdigit():
		errors.append('starts with a number')
	if code[0] in list('ABCDEFGHIJKLMNOPQRSTUVWXYZ'):
		warnings.append('starts with a capital letter')
	if not str_safe(code, allow='_'):
		errors.append('contains illegal characters')
	return errors, warnings
"""


class AssetInfo(object):
	"""
	Holds various asset data. Fetches data the first time it is requested, then
	caches it and returns the cached data upon subsequent requets. Call each method
	with ``refresh=True``, or use ``AssetInfo.clear()`` to refresh the data.
	"""

	__shared_state__ = {'_types': {},
	                    '_subtypes': None,
	                    '_techniques': None,
	                    '_projects_with_subtypes': None,
	                    '_projects_with_descriptions': None,
	                    '_project_assets': {}}
##	                    '_assets':{}}
	def __init__(self):
		self.__dict__ = self.__shared_state__

	@classmethod
	def clear(cls):
		"""Remove all cached data from class"""
		for k in cls.__shared_state__.keys():
			cls.__shared_state__[k] = None
	_clear_cache = clear

	def _get_assets_in_project(self, projectname):  # unittest 237239
		"""
		DEPRECATED - use api.cache.AssetCache. Get code, type and id of all assets belonging to given project. Project
		may be passed as name or id
		"""
		if isinstance(projectname, (int,long)):
			projectname = db.execute_query("SELECT code FROM Project WHERE id=%s" % projectname)[0]['code']

		if not self._project_assets:
			self._project_assets = {}

		if not self._project_assets or projectname not in self._project_assets:
			querystr = ("SELECT code, type, id FROM asset"
			            " WHERE projectname = '%s' AND retired=0") % projectname
			self._project_assets[projectname] = \
			    db.execute_query(querystr, query_name = 'q::AssetInfo.get_assets_in_project')
		return self._project_assets[projectname]

	def get_projects_with_subtypes(self, refresh=False): # unittest 237239
		"""List of projects that have assets where the subtype field is set.
		This is so that Qshot knows we want to show the SubType filter in the
		Asset page.::

		  SELECT projectname FROM Asset WHERE subtype IS NOT NULL GROUP BY projectname
		"""
		if not self._projects_with_subtypes or refresh:
			tm = time.time()
			querystr = ('SELECT projectname FROM Asset'
			            ' WHERE subtype IS NOT NULL AND subtype!=""'
			            ' GROUP BY project_id')
			result = db.execute_query(querystr, query_name = 'q::AssetInfo.get_projects_with_subtypes')

			self._projects_with_subtypes = [x['projectname'] for x in result]
			LOG.debug('AssetInfo - get_projects_with_subtypes: {0:.2f}'.format(time.time()-tm))
		return self._projects_with_subtypes

	def _get_projects_with_descriptions(self, refresh=False): # unittest 237239
		"""NOT IN USE. Returns list of projects that have the description field set."""
		# This is meant to be used by asset_columns to decide whether to show the
		# description column. Should probably be extracted to separate function and
		# used in a lot more places.

		if not self._projects_with_descriptions or refresh:
			tm = time.time()
			querystr = ('SELECT projectname FROM Asset'
			            ' WHERE description IS NOT NULL'
			            ' AND description != "" AND projectname!="knutsen"'
			            ' GROUP BY projectname''')
			result = db.execute_query(querystr, query_name='q::AssetInfo.get_projects_with_descriptions')

			self._projects_with_descriptions = [x['projectname'] for x in result]
			LOG.debug('AssetInfo - get_projects_with_descriptions: {0:.2f}'.format(time.time()-tm))
		return self._projects_with_descriptions

	def get_types(self, project_id, refresh=False):
		"""DEPRECATED - use api.cache.AssetCache. Returns list of all asset types on given project"""
		if self._types is None:
			self._types = {}
		if project_id not in self._types or refresh:
			querystr = ("SELECT `type` FROM Asset"
			            " WHERE `type`!='' AND `type` IS NOT NULL AND project_id=%i"
			            " GROUP BY `type` ORDER BY `type`") % project_id
			result = db.execute_query(querystr, query_name = 'q::AssetInfo.get_subtypes')

			types = [x['type'] for x in result]
			types_lower = [x['type'] for x in result]

			for x in ('Char', 'Set', 'Prop'):
				if x.lower() not in types_lower:
					types.append(x)
			self._types[project_id] = sorted(set([t.capitalize() for t in types]))
		return self._types[project_id]

	def get_subtypes(self, refresh=False, project_id=None): # unittest 237239
		"""DEPRECATED - use api.cache.AssetCache. Returns list of all asset subtypes on all projects."""
		if not self._subtypes or refresh:
			tm = time.time()
			if project_id:
				querystr = ("SELECT subtype FROM Asset "
				            "WHERE project_id=%i AND retired=0 "
				            "GROUP BY subtype ORDER BY subtype") % project_id
			else:
				querystr = ("SELECT subtype FROM Asset"
				            " WHERE subtype NOT IN ('', 'Background Characters', 'LAUSUNGER',"
				            "    'Object Characters', 'Old School Characters', 'Character', 'Stationary')"
				            "    AND subtype IS NOT NULL"
				            " GROUP BY subtype ORDER BY subtype")
			result = db.execute_query(querystr, query_name = 'q::AssetInfo.get_subtypes')
			self.subtypes = [x['subtype'] for x in result if x['subtype']]
		return self.subtypes

	##def get_techniques(self, refresh=False): # unittest 237239
	##	"""Returns list of values that have been set in the Asset.techniques column
	##	on all projects."""
	##	if not self._techniques or refresh:
	##		tm = time.time()
	##		querystr = ('SELECT technique FROM asset '
	##		            'WHERE technique IS NOT NULL AND technique!="" '
	##		            'GROUP BY technique ORDER BY technique')
	##		result = db.execute_query(querystr, query_name = 'q::AssetInfo.get_techniques')
	##		self._techniques = [x['technique'] for x in result]
	##		LOG.debug('AssetInfo - get_techniques: {0:.3f}'.format(time.time()-tm))
	##	return self._techniques