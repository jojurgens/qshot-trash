from qshot.qsix import basestring
from qshot import odict, loggers, api
import qshot.qt.qtwidgets2 as qtw
import qshot.icons2 as qicons
import qshot.sql.model as m
import sqlalchemy as sqa
import qshot.gui.sidebar.sidebar as sidebar
import qshot.gui.sidebar.sidebar_box_projex as sidebar_box_projex
import qshot.entities.taskwork.page.taskwork_sidebar_boxes as taskwork_boxes

class SideBar(sidebar.SideBar):
	page_type = 'TaskGroup'
	_log = loggers.getLogger('qshot.gui.SIDEBAR.SideBar(TaskGroup)')

	def _boxConfig2018(self):

		bx18 = odict()
		bx18['project_id'] = {
		    'boxClass': taskwork_boxes.ProjectBox,
		    'boxTitle': 'Projects',
		    'boxSuper': 'ListFilterBox',
		    'maximumHeight': 200
		}

		bx18['id'] = {
		    'boxClass': TaskgGroupBox,
		    'boxTitle': 'Name',
		    'boxSuper': 'ListFilterBox',
		    'maximumHeight': 300
		}

		bx18['qshot_type'] = {
		    'boxClass': sidebar_box_projex.XTreeFilterBox,
		    'boxTitle': 'Qshot Type',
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


class TaskgGroupBox(taskwork_boxes.TaskgGroupBox):

	def getCondition(self, caller='?', ignore=None, returnEmpty=False):
		selectedData = self.getGuiValues()['selected']
		ids = []
		for entry in selectedData:
			if entry and entry['id']:
				ids.extend(entry['id'])

		if ids:
			return {
				'operator': 'all',
				'conditions': [['id', 'is', ids]],
				'_hello': '33ewjdjs',
			}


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
		if value:
			entry = {'code': value}
			result.append(entry)
	return result
