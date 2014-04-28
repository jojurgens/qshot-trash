# -*- coding: utf-8-*-

import qshot.sql.model as m
import qshot.sql.helpers as sqh
import qshot.api._base as base
Note = m.Note

_logger = base.register_logger(base.get_logname(__file__))
DEBUG = _logger.debug
CRITICAL = _logger.critical


def create(
       code        = '',
       type        = '',
       subtype     = '',
       project     = '',
       technique   = '',

       status      = '',
       #tag_str     = '',
       int_ext     = None,
       description = '',
       #parents     = None,
       #sub_assets  = None,

       thumbnail_path = '',
       path_root      = '',
       path_ref       = '',
       url            = '',

       auto_create = False, # project, shot, asset, task
       magic = True,
       commit = True):
	CRITICAL('create ASSET')

	args = locals().copy()

	if not code:
		raise ValueError('Code field is empty')
	project = base.resolve_entity('Project', project)

	ARGS = {}
	columns = m.Asset.columns()
	for k, v in locals().copy().items():
		if k in columns:
			ARGS[k] = v

	ENTITY = m.Asset(**ARGS)

	if commit:
		ENTITY.commit()

	return ENTITY


class AssetCache(object):
	__shared_state__ = {'_subtypes': None,
	                    '_techniques': None,
	                    '_projects_with_subtypes': None,
	                    '_projects_with_descriptions': None,
	                    '_assets':{}}
	def __init__(self):
		self.__dict__ = self.__shared_state__
		#if not self.__shared_state__:
		#	self._subtypes = None

	def get_projects_with_subtypes(self, refresh=False):
		if not self._projects_with_subtypes or refresh:
			result = sqh.execute(
			    ('SELECT projectname FROM Asset WHERE subtype IS NOT NULL '
			     'GROUP BY projectname'''))
			self._projects_with_subtypes = [x['projectname'] for x in result]
		return self._projects_with_subtypes

	def get_projects_with_descriptions(self, refresh=False):
		if not self._projects_with_descriptions or refresh:
			result = sqh.execute(
			    ('SELECT projectname FROM Asset WHERE description IS NOT NULL AND projectname!="knutsen" '
			     'GROUP BY projectname'''))
			self._projects_with_descriptions = [x['projectname'] for x in result]
		return self._projects_with_descriptions

	def get_subtypes(self, refresh=False):
		if not self._subtypes or refresh:
			result = sqh.execute('''SELECT subtype FROM Asset
			        WHERE subtype NOT IN ('Background Characters', 'LAUSUNGER',
			           'Object Characters', 'Old School Characters', 'Character', 'Stationary')
			        GROUP BY subtype ORDER BY subtype''')
			self.subtypes = [x['subtype'] for x in result]
		return self.subtypes

	def get_techniques(self, refresh=False):
		if not self._techniques or refresh:
			result = sqh.execute(('SELECT technique FROM asset '
			                      'WHERE technique IS NOT NULL AND technique!="" '
			                      'GROUP BY technique ORDER BY technique'))
			self._techniques = [x['technique'] for x in result]
		return self._techniques

	def get_assets(self, projectname): # todo: use project_id
		if projectname not in self._projects:
			self._projects[projectname] = \
			    sqh.execute(("SELECT code, type, id FROM asset "
			                 "WHERE projectname = '%s' AND retired!=1 and retired is not NULL"))
		return self._projects[projectname]





import qshot.sql.helpers as sqh
import qshot.sql.events as events
import qshot.sql.config as config
from qshot.lib.helpers import assert_raises

def _test_create():
	events.NO_EVENTS = True
	m.set_sqlite_session('sqlite', in_memory=config.UNITTEST_IN_MEMORY)

	project = m.Project('prj')
	ass = m.Asset('ass', project=project)
	task = m.Task('anim', asset=ass, project=project)

	# api.note.create

	note1 = create(subject='laidi dai', assets=ass)

	assert_raises('ValueError', create, subject='laidi dai',
		          error_message='Note must be linked to an asset or a shot')

	assert note1.code == 'laidi_dai', "note1.code"
	assert note1.tasks == [], "note1.tasks"
	assert ass.notes == [note1]

	note2 = create(subject=u'svikk plaink æ ø å', tasks=task)

	assert note2.assets == [ass], 'note2.assets == [ass]'
	assert note2.linked_entity_type == 'Asset', "note2.linked_entity_type == 'Asset'"
	assert note2.link_code == 'ass', "note2.link_code"
	assert note2.code == 'svikk_plaink_e_o_a', "note2.code"
	assert note2.tasks == [task], "note2.tasks"
	assert ass.notes == [note1, note2]

	assert note1.assets             == note2.assets             == [ass],   'note.assets == [ass]'
	assert note1.linked_entity_type == note1.linked_entity_type == 'Asset', "note.linked_entity_type == 'Asset'"
	assert note1.link_code          == note2.link_code          == 'ass',   "note.link_code == 'ass'"
	assert note1.project            == note2.project            == project, "note.project == project"



if __name__=='__main__':
	_test_create()