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
       project     = '',
       code        = '',
       description = '',
       assert_unique = True,
       commit = True):
	'''Create an Sequence record. The ``project`` and ``code`` arguments are required.

	This only sets the main asset data and links to a project. Thunbnails,
	tasks, shots, notes etc must be added to the new asset afterwards.'''

	CRITICAL('create SEQUENCE')

	args = locals().copy()

	if not code:
		raise ValueError('Code field is empty')
	project = base.resolve_entity('Project', project)

	if assert_unique and project.id is not None:
		assets_w_same_code = sqh.execute(
		    "SELECT id, code from Sequence where code='%s' and project_id=%s" % (code, project.id))
		if assets_w_same_code:
			raise base.UniqueNameError("A Sequence named '%s' already exists on project '%s'"
			                           % (code, project.code))

	ARGS = {}
	columns = m.Sequence.columns()
	for k, v in locals().copy().items():
		if k in columns:
			ARGS[k] = v

	ENTITY = m.Sequence(**ARGS)
	ENTITY.add_to_session()

	if commit:
		ENTITY.commit()

	return ENTITY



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


def _test_SequenceCache():
	c = SequenceCache()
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
	_test_SequenceCache()

if __name__=='__main__':
	_run_tests()