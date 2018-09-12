# -*- coding: utf-8-*-
__all__ = ['AssetCache', 'batch_create', 'create_asset']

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
_log = loggers.getLogger(loggers.getLogName(__file__))


def create_asset(code    = '',
                 project = None,
                 assert_unique = True,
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
	_log.notice('Create Asset')
	args = kwargs.copy()
	args['code'] = code

	if not code:
		raise ValueError('Code field is empty')
	project = _base.resolve('Project', project)
	args['project'] = project

	if assert_unique:
		if not project or project.id is None:
			# project must be comitted in order to check uniqueness. Probably stupid
			raise qshot.ArgumentError('Cannot check uniqueness of asset name when no project '
			                          'specified, or project hasn\'t been comitted yet')
		assets_w_same_code = db.execute(
		    "SELECT id, code from Asset where code='%s' and project_id=%s" % (code, project.id))
		if assets_w_same_code:
			raise qshot.UniqueNameError("An Asset named '%s' already exists on project '%s'"
			                           % (code, project.code))

	ARGS = {}
	columns = m.Asset.columns()
	for k, v in args.items():
		if k in columns:
			ARGS[k] = v

	ENTITY = m.Asset(**ARGS)
	ENTITY.add_to_session()
	qshot.constants.GALLERY
	if commit:
		ENTITY.commit()
		AssetCache.clear()
	else:
		raise qshot.ArgumentError('commit is False') # must have done something stupid

	return ENTITY

def create(*args, **kwargs):
	qshot.RAISE_HELL('renamed function create')
	return find_galleryitems(*args, **kwargs)

def batch_create_assets(project, xassets, assert_unique = True,
                        add_to_session = None, commit = True,
                        error_callback=None):
	# TODO: Not sure if add_to_session works correcvtly
	_log.notice('create ASSET')
	if add_to_session is False and commit is True:
		raise qshot.ArgumentError("add_to_session is False and commit is True")
	if commit:
		add_to_session = True

	if not error_callback:
		def error_callback(error):
			raise Exception(error)

	asset_codes = [x.get('code') for x in xassets]
	if any([x is None for x in asset_codes]):
		error_callback('Name missing on some assets')

	if len(xassets) != len(set(asset_codes)):
		import collections
		dupes = set([x for x in asset_codes if asset_codes.count(x) > 1])
		error_callback('Duplicate asset names: %s' % dupes)

	project = _base.resolve('Project', project)
	querystr = ("SELECT code FROM Asset where project_id=%i AND retired=0 AND code IN ('%s')"
	            % (project.id, "','".join(asset_codes)))
	dupes = db.execute(querystr)

	if len(dupes)==1:
		error_callback("An asset named '%s' already exists" % dupes[0]['code'])
	elif len(dupes) > 1:
		error_callback("Assets named '%s' already exists" % '","'.join(asset_codes))

	db_assets = []
	for data in xassets:
		ass = m.Asset()
		db_assets.append(ass)
		if add_to_session:
			ass.project = project
		#db_assets.
		columns = m.Asset.columns()
		for k, v in data.items():
			if k in columns:
				ass[k] = v
			else:
				print "Warning: No column named '%s' exists on table Asset" % k
		print ass

	if commit or add_to_session:
		[ass.add_to_session() for ass in db_assets]
	if commit:
		m.Asset.commit()
		AssetCache.clear()

	return db_assets


class AssetCache(object):
	"""
	Holds various asset data. Fetches data the first time it is requested, then
	caches it and returns the cached data upon subsequent requets. Call each method
	with ``refresh=True``, or use Use ``AssetCache.clear()`` to refresh the data.
	"""

	__shared_state__ = {'_subtypes': None,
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
			               query_name = 'q::AssetCache.get_assets_in_project')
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
			                    query_name = 'q::AssetCache.get_projects_with_subtypes')

			self._projects_with_subtypes = [x['projectname'] for x in result]
			print 'AssetCache - get_projects_with_subtypes', round(time.time()-tm, 3)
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
			                    query_name = 'q::AssetCache.get_projects_with_descriptions')

			self._projects_with_descriptions = [x['projectname'] for x in result]
			print 'AssetCache - get_projects_with_descriptions', round(time.time()-tm, 3)
		return self._projects_with_descriptions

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
			result = db.execute(querystr, query_name = 'q::AssetCache.get_subtypes')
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
			                     query_name = 'q::AssetCache.get_techniques')
			self._techniques = [x['technique'] for x in result]
			print 'AssetCache - get_techniques', round(time.time()-tm, 3)
		return self._techniques



if __name__=='__main__':
	import doctest
	doctest.testmod(verbose=True)
	import imp, sys
	import qshot
	test = imp.load_module('test', *imp.find_module('api_asset', [qshot.testdir]))
	test._run()
