import qshot
import qshot.sql.helpers as sqh
import qshot.config as CONFIG

if qshot.debug.API_REORGANIZE:
	from .. import db
	from .. _base import _auto_session, m, UniqueNameError
else:
	import db
	from _base import _auto_session, m, UniqueNameError

@_auto_session
def create(code='', name='', commit=True, **kwargs):
	if not name:
		import qshot.lib.helpers as h
		name = code
		code = h.str_safe(code.lower())
	entity = m.Project(code=code, name=name, **kwargs)
	return entity


class ProjectConfig(object):
	projects = {}
	all = {}
	def __init__(self, ids=None):
		result = db.execute("SELECT * FROM config",
		                    query_name = 'q::api.project.ProjectConfig #59891')
		for res in result:
			self._do_ding_dong(res)
		self.__class__.all = result

	@classmethod
	def get(self, projectname, key, default=qshot.NO_VALUE):
		value = self.projects.get(projectname, {}).get(key)
		if not value:
			if default != qshot.NO_VALUE:
				return default
			return self.projects['default'][key]
		return value

	def get_all(self, key, value_only=False):
		entries = []
		for entry in self.all:
			if key==entry['key']:
				entries.append(entry)
		if value_only:
			return [x['value'] for x in entries]
		return entries

	def _do_ding_dong(self, res):
		if res['datatype'] == 'int':
			res['value'] = int(res['value'])
		if res['datatype'] == 'bool':
			res['value'] = res['value'] == '1'
		if res['datatype'] == 'list':
			res['value'] = res['value'].split('#')
			for i, v in enumerate(res['value']):
				if all([x.isdigit() for x in v]):
					res['value'][i] = int(v)
				elif all([x in ('0','1','2','3','4','5','6','7','8','9','0','.')for x in v]):
					res['value'][i] = float(v)
				elif v=='True':
					res['value'][i] = True
				elif v=='False':
					res['value'][i] = False
				elif v=='None':
					res['value'][i] = None

		pname = res['projectname'] or 'default'
		self.__class__.projects.setdefault(pname, {})
		self.__class__.projects[pname][res['key']] = res['value']

def get_project_icon(projectname):
	import qshot.icons2 as qicons
	projectname = projectname.lower()
	if 'pelle' in projectname:
		return qicons.qvisten.pelle
	elif 'elias' in projectname:
		return qicons.qvisten.elias
	elif 'knerten' in projectname:
		return qicons.qvisten.knerten
	elif 'olsenbanden' in projectname:
		return qicons.qvisten.olsenbanden
	elif 'sabeltann' in projectname:
		return qicons.qvisten.sabeltann
	elif 'knutsen' in projectname:
		return qicons.qvisten.knutsen
	elif 'solan' in projectname:
		return qicons.qvisten.ludvig
	elif projectname == 'odd':
		return qicons.qvisten.odd
	elif 'hakkebakke' in projectname:
		return qicons.qvisten.klatremus
	elif 'rulletrappen' == projectname:
		return qicons.qvisten.rulletrappen
	elif projectname == 'big_buck_bunny':
		return qicons.qvisten.big_buck_bunny
	elif projectname in ('all','assetlib','assetlib_demo'):
		return qicons.qvisten.stratos
	elif 'kongsberg' in projectname:
		return qicons.qvisten.kongsberg
	elif 'kutoppen' in projectname:
		return qicons.qvisten.kutoppen


def create_default_project():
	from qshot.sql.model import Project
	data = CONFIG.default_projects['qshot_test_project'].copy()
	data.pop('id',None)
	project = Project(**data)
	project.add_to_session()
	project.commit()
	return project

if __name__=='__main__':
	pcache = ProjectCache
	get_active_projects            = pcache.get_active_projects()
	get_active_projects2           = pcache.get_active_projects2()
	get_active_projects_with_tasks = pcache.get_active_projects_with_tasks()
	solan2a = pcache.get_project('solan2')
	solan2b  = pcache.get_project(879)
	solan2c  = pcache.get_project('big_buck_bunny')
	solan2a