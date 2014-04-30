# -*- coding: utf-8-*-
import qshot.config as CONFIG
import qshot.sql.model as m
import qshot.sql.helpers as sqh
import qshot.api._base as base
Note = m.Note

_logger = base.register_logger(base.get_logname(__file__))
DEBUG = _logger.debug
CRITICAL = _logger.critical


def create(
       code        = '',
       assert_unique = True,
       commit = True,
       project = None,
       **kwargs):
	'''Create an Asset record. The ``project`` and ``code`` arguments are required.

	This only sets the main asset data and links to a project. Thumbnails,
	tasks, shots, notes etc must be added to the new asset afterwards. ::

	   >>> from qshot.api import asset, project
	   >>> PROJECT = project.create('My Happy Project')
	   >>> PROJECT
	   Project(name='My Happy Project', code='my_happy_project', id=896)
	   >>> asset.create(code='monkey', type='char', subtype='animal', project=PROJECT)
	   Asset(code='monkey', id=4806)
	   >>> asset.create(code='monkey', type='animal', project=PROJECT)
	   qshot.api._base.UniqueNameError: An Asset named 'monkey' already exists on project 'my_happy_project'
	'''
	CRITICAL('create ASSET')

	args = locals().copy()

	if not code:
		raise ValueError('Code field is empty')
	project = base.resolve_entity('Project', project)

	if assert_unique:
		if not project or project.id is None:
			raise Exception('Cannot check uniqueness of asset name when no project'
			                'specified, or project hasn\'t been comitted yet')
		assets_w_same_code = sqh.execute(
		    "SELECT id, code from Asset where code='%s' and project_id=%s" % (code, project.id))
		if assets_w_same_code:
			raise base.UniqueNameError("An Asset named '%s' already exists on project '%s'"
			                           % (code, project.code))

	ARGS = {}
	columns = m.Asset.columns()
	for k, v in locals().copy().items():
		if k in columns:
			ARGS[k] = v

	ENTITY = m.Asset(**ARGS)
	ENTITY.add_to_session()

	if commit:
		ENTITY.commit()

	return ENTITY

def columns():
	from sqlalchemy.orm import RelationshipProperty
	columns = {}
	for n,c in m.Asset.columns().items():
		columns[n] = c.columns[0].type
	return columns

class AssetCache(object):
	'''Holds various asset data. Fetches data the first time it is requested, then
	caches it and returns the cached data upon subsequent requets. Call each method
	with ``refresh=True``, or use Use ``AssetCache.clear()`` to refresh the data.'''

	__shared_state__ = {'_subtypes': None,
	                    '_techniques': None,
	                    '_projects_with_subtypes': None,
	                    '_projects_with_descriptions': None,
	                    '_assets':{}}
	def __init__(self):
		self.__dict__ = self.__shared_state__

	def clear(self):
		for k in ('_subtypes', '_techniques', '_projects_with_subtypes',
				  '_projects_with_descriptions'):
				self.__dict__[k] = None
		self._assets = {}


	def get_projects_with_subtypes(self, refresh=False):
		"""List of projects that have assets where the subtype field is set.
		This is so that qShot knows we want to show the SubType filter in the
		Asset page.::

		  SELECT projectname FROM Asset WHERE subtype IS NOT NULL GROUP BY projectname
		"""
		if not CONFIG.debug['load_asset_sidebar']:
			return []
		if not self._projects_with_subtypes or refresh:
			result = sqh.execute(
			    ('SELECT projectname FROM Asset WHERE subtype IS NOT NULL '
			     'GROUP BY projectname'''))
			self._projects_with_subtypes = [x['projectname'] for x in result]
		return self._projects_with_subtypes


	def get_projects_with_descriptions(self, refresh=False):
		"""Returns list of projects that have the description field set. Not quite
		sure what this is for"""
		if not CONFIG.debug['load_asset_sidebar']:
			return []
		if not self._projects_with_descriptions or refresh:
			result = sqh.execute(
			    ('SELECT projectname FROM Asset WHERE description IS NOT NULL AND projectname!="knutsen" '
			     'GROUP BY projectname'''))
			self._projects_with_descriptions = [x['projectname'] for x in result]
		return self._projects_with_descriptions


	def get_subtypes(self, refresh=False):
		"""Returns list of all asset subtypes on all projects."""
		if not CONFIG.debug['load_asset_sidebar']:
			return []
		if not self._subtypes or refresh:
			result = sqh.execute('''SELECT subtype FROM Asset
			        WHERE subtype NOT IN ('Background Characters', 'LAUSUNGER',
			           'Object Characters', 'Old School Characters', 'Character', 'Stationary')
			        GROUP BY subtype ORDER BY subtype''')
			self.subtypes = [x['subtype'] for x in result]
		return self.subtypes

	def get_techniques(self, refresh=False):
		"""Returns list of values that have been set in the Asset.techniques column
		on all projects."""
		if not CONFIG.debug['load_asset_sidebar']:
			return []
		if not self._techniques or refresh:
			result = sqh.execute(('SELECT technique FROM asset '
			                      'WHERE technique IS NOT NULL AND technique!="" '
			                      'GROUP BY technique ORDER BY technique'))
			self._techniques = [x['technique'] for x in result]
		return self._techniques

	def get_assets(self, projectname): # todo: use project_id
		'''Broken'''
		if projectname not in self._projects:
			self._projects[projectname] = \
			    sqh.execute(("SELECT code, type, id FROM asset "
			                 "WHERE projectname = '%s' AND retired!=1 and retired is not NULL"))
		return self._projects[projectname]


# ------------------------------------------------------------------------------

import qshot.sql.helpers as sqh
import qshot.sql.events as events
import qshot.sql.config as config
import qshot.api.note as api_note
from qshot.lib.helpers import assert_raises

def _mysql_test_assets_w_same_code():
	events.NO_EVENTS = True
	#m.set_sqlite_session('sqlite', in_memory=config.UNITTEST_IN_MEMORY)
	prj = m.Project('a')
	#prj.add_to_session()
	#prj.add_to_session()
	ass1 = create('fish', project=prj, commit=False)
	ass2 = create('fish2', project=prj, commit=False)
	prj.commit()
	try:
		ass3 = create('fish', project=prj)
		raise Exception('Shoulda raised')
	except  base.UniqueNameError:
		return
	raise Exception('Shoulda raised')


def _test_AssetCache():
	c = AssetCache()
	get_projects_with_subtypes = c.get_projects_with_subtypes()
	get_projects_with_descriptions = c.get_projects_with_descriptions()
	get_subtypes = c.get_subtypes()
	get_techniques = c.get_techniques()
	try:
		get_assets = c.get_assets('big_buck_bunny')
	except:
		print 'get_assets still rasing'

def _run_tests(mysql=False):
	if mysql:
		_mysql_test_assets_w_same_code()
	_test_AssetCache()

def _test_create():
	1

if __name__=='__main__':
	_run_tests()