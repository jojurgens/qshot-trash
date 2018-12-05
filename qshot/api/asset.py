# -*- coding: utf-8-*-
__all__ = ['AssetInfo', 'batch_create', 'create_asset']

import time
import qshot
import qshot.config as CONFIG
import qshot.sql.model as m
Note = m.Note

if qshot.debug.API_REORGANIZE:
	from .. import db
	from .. import _base
else:
	import db
	import _base

import qshot.loggers2 as loggers
LOG = loggers.getLogger(loggers.getLogName(__file__))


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
	LOG.notice('Create Asset')
	args = dict((k,v) for k,v in locals().items()
	                  if k not in ('assert_unique', 'add_to_session', 'commit',
	                               'kwargs', 'project', 'code'))
	args.update(kwargs)

	columns, wrongness = m.Asset.columns(), []
	for k in sorted(args.keys()):
		if k not in columns:
			wrongness.append(k)
	if wrongness:
		raise qshot.exc.SchemaError("Asset has no column(s) named %s" % ', '.join(wrongness))

	if not code:
		raise ValueError('Code field is empty')
	project = _base.resolve('Project', project)

	if assert_unique:
		if not project or project.id is None:
			# project must be comitted in order to check uniqueness. Probably stupid
			raise qshot.exc.ArgumentError('Cannot check uniqueness of asset name when no project '
			                          'specified, or project hasn\'t been comitted yet')
		assets_w_same_code = db.execute(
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
		cache.AssetCache.clear()
		AssetInfo.clear()
	return ENTITY

def create(*args, **kwargs):
	qshot.RAISE_HELL('renamed function create')
	return find_galleryitems(*args, **kwargs)


class AssetInfo(object):
	"""
	Holds various asset data. Fetches data the first time it is requested, then
	caches it and returns the cached data upon subsequent requets. Call each method
	with ``refresh=True``, or use Use ``AssetInfo.clear()`` to refresh the data.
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
##		self._assets = {}

	def get_assets_in_project(self, projectname):  # unittest 237239
		"""
		Get code, type and id of all assets belonging to given project. Project
		may be passed as name or id
		"""
		if isinstance(projectname, (int,long)):
			projectname = db.execute("SELECT code FROM Project WHERE id=%s" % projectname)[0]['code']

		if not self._project_assets:
			self._project_assets = {}

		if not self._project_assets or projectname not in self._project_assets:
			self._project_assets[projectname] = \
			    db.execute(("SELECT code, type, id FROM asset"
			                 " WHERE projectname = '%s' AND retired=0") % projectname,
			               query_name = 'q::AssetInfo.get_assets_in_project')
		return self._project_assets[projectname]

	def get_projects_with_subtypes(self, refresh=False): # unittest 237239
		"""List of projects that have assets where the subtype field is set.
		This is so that Qshot knows we want to show the SubType filter in the
		Asset page.::

		  SELECT projectname FROM Asset WHERE subtype IS NOT NULL GROUP BY projectname
		"""
		if not self._projects_with_subtypes or refresh:
			tm = time.time()
			result = db.execute(('SELECT projectname FROM Asset'
			                     ' WHERE subtype IS NOT NULL AND subtype!=""'
			                     ' GROUP BY project_id'),
			                    query_name = 'q::AssetInfo.get_projects_with_subtypes')

			self._projects_with_subtypes = [x['projectname'] for x in result]
			LOG.debug('AssetInfo - get_projects_with_subtypes: {0:.2f}'.format(time.time()-tm))
		return self._projects_with_subtypes

	def get_projects_with_descriptions(self, refresh=False): # unittest 237239
		"""Returns list of projects that have the description field set."""
		# This is meant to be used by asset_columns to decide whether to show the
		# description column. Should probably be extracted to separate function and
		# used in a lot more places.

		if not self._projects_with_descriptions or refresh:
			tm = time.time()
			result = db.execute(('SELECT projectname FROM Asset'
			                     ' WHERE description IS NOT NULL'
			                     ' AND description != "" AND projectname!="knutsen"'
			                     ' GROUP BY projectname'''),
			                    query_name = 'q::AssetInfo.get_projects_with_descriptions')

			self._projects_with_descriptions = [x['projectname'] for x in result]
			LOG.debug('AssetInfo - get_projects_with_descriptions: {0:.2f}'.format(time.time()-tm))
		return self._projects_with_descriptions

	def get_types(self, project_id, refresh=False):
		"""Returns list of all asset types on given project"""
		if project_id not in self._types or refresh:
			querystr = ("SELECT `type` FROM Asset"
			            " WHERE `type`!='' AND `type` IS NOT NULL AND project_id=%i"
			            " GROUP BY `type` ORDER BY `type`") % project_id
			result = db.execute(querystr, query_name = 'q::AssetInfo.get_subtypes')

			types = [x['type'] for x in result]
			types_lower = [x['type'] for x in result]

			for x in ('Char', 'Set', 'Prop'):
				if x.lower() not in types_lower:
					types.append(x)
			self._types[project_id] = sorted(set([t.capitalize() for t in types]))
		return self._types[project_id]

	def get_subtypes(self, refresh=False, project_id=None): # unittest 237239
		"""Returns list of all asset subtypes on all projects."""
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
			result = db.execute(querystr, query_name = 'q::AssetInfo.get_subtypes')
			self.subtypes = [x['subtype'] for x in result if x['subtype']]
		return self.subtypes

	def get_techniques(self, refresh=False): # unittest 237239
		"""Returns list of values that have been set in the Asset.techniques column
		on all projects."""
		if not self._techniques or refresh:
			tm = time.time()
			result = db.execute(('SELECT technique FROM asset '
			                      'WHERE technique IS NOT NULL AND technique!="" '
			                      'GROUP BY technique ORDER BY technique'),
			                     query_name = 'q::AssetInfo.get_techniques')
			self._techniques = [x['technique'] for x in result]
			#print 'AssetInfo - get_techniques', round(time.time()-tm, 3)
		return self._techniques



if __name__=='__main__':
	import doctest
	doctest.testmod(verbose=True)
	import imp, sys
	import qshot
	test = imp.load_module('test', *imp.find_module('api_asset', [qshot.testdir]))
	test._run()
