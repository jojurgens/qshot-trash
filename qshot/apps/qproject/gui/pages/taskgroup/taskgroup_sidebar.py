from qshot.qsix import basestring
from qshot import odict, loggers, api
import qshot.config.tasks as config_tasks
import qshot.gui.sidebar.sidebar as sidebar
import qshot.gui.sidebar.sidebar_box2 as sidebar_box2
import qshot.gui.sidebar.sidebar_seqlist as sidebar_seqlist
import qshot.gui.sidebar.sidebar_datebox as sidebar_datebox
import qshot.gui.sidebar.sidebar_box_projex as sidebar_box_projex
import qshot.gui.sidebar.sidebar_box_projex2 as sidebar_box_projex2
import qshot.apps.qproject.gui.pages.position.position_sidebar as role_sidebar

class ProkofievBox(sidebar_box_projex2.XTreeFilterBox2):

	def populate(self, **kwargs):
		#self.
		values = fetch_projects()
		#self.listWidget._populateXListFilterWidget2(values, groupBy='project_type')
		super(ProkofievBox, self).populate(values, groupBy='project_type')

	def getBoxSettings(self, updateBoxPrefs=None):
		return super(ProkofievBox, self).getBoxSettings(updateBoxPrefs)

	def getCondition(self, caller='?', ignore=None, returnEmpty=False):
		selectedData = self.getGuiValues()
		ids = [x['id'] for x in selectedData]
		if ids:
			return {
			    'operator': 'all',
			    'conditions': [['project_id', 'is', ids]],
			    '_hello': self.objectName()+'/1d13d1'
			}
class SideBar(sidebar.SideBar):
	page_type = 'TaskGroup'
	_log = loggers.getLogger('qshot.gui.SIDEBAR.SideBar(TaskGroup)')

	def _boxConfig2018(self):

		bx18 = odict()
		bx18['project_id'] = {
		    'boxClass': ProkofievBox,
		    'boxTitle': 'Projects',
			'dataGetter': fetch_projects,
		    'boxSuper': 'ListFilterBox',
		    'maximumHeight': 200
		}

		bx18['code'] = {
		    'boxClass': sidebar_box_projex.XTreeFilterBox,
		    'boxTitle': 'Category Label',
			'dataGetter': lambda **xx: funky_sqla_select('TaskGroup', ['code'], **xx),
		    'boxSuper': 'ListFilterBox',
		    'maximumHeight': 200
		}

		bx18['qshot_type'] = {
		    'boxClass': sidebar_box_projex.XTreeFilterBox,
		    'boxTitle': 'Entity Type',
			'dataGetter': lambda **xx: funky_sqla_select('TaskGroup', ['qshot_type'], **xx),
		    'boxSuper': 'ListFilterBox',
		    'maximumHeight': 80
		}
		return bx18

	def _afterSideBarBuild(self):
		self.populateBoxes()

	def populateBoxes(self, forceRefresh=False):
		# Experiment - same method exists in multiple places
		getterArgs = {}

		if getattr(self, 'getterArgs', None) != getterArgs or forceRefresh:
			for box in self.boxes.values():
				if hasattr(box, '_populateXListFilterBox'):
					isinstance(box, sidebar_box_projex.XTreeFilterBox)
					box._populateXListFilterBox(**getterArgs)
		self.getterArgs = getterArgs


import qshot.icons2 as qicons
import qshot.sql.model as m
import sqlalchemy as sqa


def fetch_projects(*x, **xx):
	querystr = """
SELECT prj.id, prj.code, prj.name, prj.project_type, prj.status, prj.department, prj.brand
FROM
	taskgroup AS tg
LEFT JOIN project AS prj ON  tg.project_id = prj.id
WHERE tg.project_id IS NOT NULL AND tg.retired=0
GROUP BY prj.id"""

	projects = api.execute_query(querystr)
	for project in projects:
		projectname = project['code']
		icon = api.project.get_project_icon(project)
		if not icon:
			if 'kardemomme' in projectname.lower():
				icon = api.project.get_project_icon({'code': 'kardemommeby'})
			elif 'kutoppen' in projectname.lower():
				icon = api.project.get_project_icon({'code': 'kutoppen'})
			elif 'aukrust' in projectname.lower():
				icon = api.project.get_project_icon({'code': 'aukrust'})
			else:
				icon = qicons.shotgun.Project
		if icon:
			project['icon'] = icon.QIcon
	return projects


def funky_sqla_select(table='TaskGroup', columns=None, **filters):
	"""
	:param table: Table name or sqlalchemy Table object
	:param columns: List of columns to select. Default is ['id', 'projectname']
	:param filters: Filter dict. Key is column name, value is filter value
	:return: List of dicts
	"""
	if isinstance(table, basestring):
		table = m.TABLES[table]

	columns = columns or ['id', 'projectname']
	select_columns = [getattr(table, col) for col in columns]

	query = sqa.select(select_columns).group_by(select_columns[0])

	for filter_column, value in filters.items():
		filter_column = getattr(m.Role, filter_column)
		query = query.where(filter_column==value)

	resultproxy = table.session.execute(query)

	result = []
	for row in resultproxy:
		value = row[0]
		if not value:

			continue
		if value is None:
			continue
		entry = {'code': value}
		if columns==['projectname']:
			projectname = value
			icon = None

			project = api.ProjectCache.get(projectname, None)
			icon = api.project.get_project_icon(project)

			if not icon:
				if 'kardemomme' in projectname.lower():
					icon = api.project.get_project_icon({'code': 'kardemommeby'})
				elif 'kutoppen' in projectname.lower():
					icon = api.project.get_project_icon({'code': 'kutoppen'})
				elif 'aukrust' in projectname.lower():
					icon = api.project.get_project_icon({'code': 'aukrust'})
				else:
					icon = qicons.shotgun.Project
			if icon:
				entry['icon'] = icon.QIcon
		result.append(entry)
	return result
