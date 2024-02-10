from qshot.qsix import basestring
from qshot import odict, loggers, api
import qshot.config.tasks as config_tasks
import qshot.gui.sidebar.sidebar as sidebar
import qshot.gui.sidebar.sidebar_box2 as sidebar_box2
import qshot.gui.sidebar.sidebar_seqlist as sidebar_seqlist
import qshot.gui.sidebar.datefilterbox.old_datebox as sidebar_datebox
import qshot.gui.sidebar.sidebar_box_projex as sidebar_box_projex
import qshot.gui.sidebar.sidebar_box_projex2 as sidebar_box_projex2
import qshot.apps.qproject.gui.pages.position.position_sidebar as role_sidebar
import qshot.sql.model as m
import sqlalchemy as sqa

class SideBar(sidebar.SideBar):
	page_type = 'UserService'
	_log = loggers.getLogger('qshot.gui.SIDEBAR.SideBar(TaskGroup)')

	def _boxConfig2018(self):

		bx18 = odict()
		bx18['_softwarename'] = {
		    'boxClass': sidebar_box_projex.XTreeFilterBox,
		    'boxTitle': 'Software',
			'dataGetter': lambda **xx: funky_sqla_select('SoftwareAssignment', ['_softwarename'], **xx),
		    'boxSuper': 'ListFilterBox',
		    'maximumHeight': 400
		}
		bx18['_username'] = {
		    'boxClass': sidebar_box_projex.XTreeFilterBox,
		    'boxTitle': 'Users',
			'dataGetter': lambda **xx: funky_sqla_select('SoftwareAssignment', ['_username'], **xx),
		    'boxSuper': 'ListFilterBox',
		    'maximumHeight': 300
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



def funky_sqla_select(table, columns, **filters):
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
		"""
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
				entry['icon'] = icon.QIcon"""
		result.append(entry)
	return result
