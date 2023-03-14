from qshot.qsix import basestring
from qshot import odict, loggers, api
import qshot.config.tasks as config_tasks
import qshot.gui.sidebar.sidebar as sidebar
import qshot.gui.sidebar.sidebar_box2 as sidebar_box2
import qshot.gui.sidebar.sidebar_seqlist as sidebar_seqlist
import qshot.gui.sidebar.sidebar_datebox as sidebar_datebox
import qshot.gui.sidebar.sidebar_box_projex as sidebar_box_projex
import qshot.apps.qproject.gui.pages.position.position_sidebar as role_sidebar


class SideBar(sidebar.SideBar):
	page_type = 'TaskWork'
	_log = loggers.getLogger('qshot.SIDEBAR.SideBar(TaskWork)')

	def _boxConfig2018(self):
		pageConf = self.config_page

		bx18 = odict()

		bx18['qs_projectname'] = {
		    'boxClass': sidebar_box_projex.XTreeFilterBox,
		    'boxTitle': 'Projects',
		    'dataGetter': funky_sqla_select,
		    'boxSuper': 'ListFilterBox',
		    'maximumHeight': 200
		}
		#bx18['BASJ'] = {
		#    'boxClass': NisseBolle,
		#    'boxTitle': 'Billy Bolle!',
		#	'dataGetter': funky_sqla_select,
		#    'boxSuper': 'ListFilterBox'
		#}

		bx18['qs_projectname'] = {
		    'boxClass': sidebar_box2.ListFilterBox,
		    'boxTitle': 'Qshot Project',
		    'values': self._getColumnValues('qs_projectname'),
		    'boxSuper': 'ListFilterBox',
		    'maximumHeight': 200
		}

		bx18['fm_projectname'] = {
		    'boxClass': sidebar_box2.ListFilterBox,
		    'boxTitle': 'Qore Project',
		    'values': self._getColumnValues('fm_projectname'),
		    'boxSuper': 'ListFilterBox',
		    'maximumHeight': 200
		}
		bx18['category_label'] = {
		    'boxClass': sidebar_box2.ListFilterBox,
		    'boxTitle': 'Category Label',
		    'values': self._getColumnValues('category_label'),
		    'boxSuper': 'ListFilterBox',
		    'maximumHeight': 200
		}

		bx18['Name'] = {
		    'boxClass': sidebar_box2.ListFilterBox,
		    'boxTitle': 'Name',
		    'values': self._getColumnValues('Name'),
		    'boxSuper': 'ListFilterBox',
		    'maximumHeight': 200
		}

		bx18['label'] = {
		    'boxClass': sidebar_box2.ListFilterBox,
		    'boxTitle': 'Activity Label',
		    'values': self._getColumnValues('label'),
		    'boxSuper': 'ListFilterBox',
		    'maximumHeight': 200
		}

		bx18['qs_entity_type'] = {
		    'boxClass': sidebar_box2.ListFilterBox,
		    'boxTitle': 'Entity Type',
		    'values': self._getColumnValues('qs_entity_type'),
		    'boxSuper': 'ListFilterBox'
		}

		bx18['qs_asset_type'] = {
		    'boxClass': sidebar_box2.ListFilterBox,
		    'boxTitle': 'Asset Type',
		    'values': self._getColumnValues('qs_asset_type'),
		    'boxSuper': 'ListFilterBox'
		}

		bx18['qs_step'] = {
		    'boxClass': sidebar_box2.ListFilterBox,
		    'boxTitle': 'Entity Type',
		    'values': self._getColumnValues('qs_step'),
		    'boxSuper': 'ListFilterBox'
		}
		return bx18

	def _afterSideBarBuild(self):
		self.populateBoxes()

	def populateBoxes(self, forceRefresh=False):
		# Experiment - same mothod exists in multiple places
		getterArgs = {}
		#if self.boxes.stuff.funnyOnly.isChecked():
		#	getterArgs['skattefunny'] = True
		#if self.boxes.stuff.hideIgnored.isChecked():
		#	getterArgs['ignore'] = False

		if getattr(self, 'getterArgs', None) != getterArgs or forceRefresh:
			for box in self.boxes.values():
				if hasattr(box, '_populateXListFilterBox'):
					#sidebar_box_projex.funky_sqla_select
					isinstance(box, sidebar_box_projex.XTreeFilterBox)
					box._populateXListFilterBox(**getterArgs)
		self.getterArgs = getterArgs

	def _getColumnValues(self, colname):
		stuff = api.execute_query('SELECT %s FROM Qa_activities' % colname)
		return sorted(set([x[colname] for x in stuff if x[colname]]))




from qshot.qt import QtGui, QtCore
import qshot.icons2 as qicons
import qshot.apps.qclock.gui.activity_panel.listwidgets as qclock_listwidgets
import qshot.sql.model as m
import sqlalchemy as sqa

# feeble refactor attempt. this will have to wait...

def funky_sqla_select(table='Qa_activities', columns=None, **filters):
	if isinstance(table, basestring):
		table = m.TABLES[table]

	columns = columns or ['id', 'fm_projectname', 'qs_projectname']
	select_columns = [getattr(table, col) for col in columns]

	query = (sqa.select(select_columns)
			           .group_by(select_columns[0])
			           .order_by(select_columns[0]))

	for filter_column, value in filters.items():
		filter_column = getattr(m.Role, filter_column)
		query = query.where(filter_column==value)

	resultproxy = table.session.execute(query)

	result = []
	for x in resultproxy:
		if x[0]:
			id, fm_project, qs_project = x
			entry = {'code': qs_project or fm_project}
			projectname = qs_project or fm_project
			# procrastinating...
			icon = None

			if qs_project:
				# SELECT * FROM qa_activities WHERE qs_projectname IS NULL AND fm_projectname IS NULL

				project = api.ProjectCache.get(qs_project, None)
				icon = api.project.get_project_icon(project)
				#entry['icon'] = icon.QIcon if icon else qicons.shotgun.Project.QIcon
			if not icon:
				if 'kardemomme' in projectname.lower():
					icon = api.project.get_project_icon({'code': 'kardemommeby'})
				elif 'kutoppen' in projectname.lower():
					icon = api.project.get_project_icon({'code': 'kutoppen'})
				elif 'aukrust' in projectname.lower():
					icon = api.project.get_project_icon({'code': 'aukrust'})
				else:
					icon = qicons.shotgun.Project
				entry['icon'] = icon.QIcon
			result.append(entry)
	return result

class NisseBolle(qclock_listwidgets.ProjectList):
	"""
	Standalone widget that acts like a standard SideBar box. This is
	ridiculously ugly, but it's the first step of a major 2025 refactor.
	"""
	_checkBoxConfigs = [
		('qshotOnly', 'Qshot Projects Only'),
	]

	signal_box_changed_2015 = QtCore.Signal(object)

	def __init__(self,
				 parent,          # type: QtGui.QWidget
				 dataGetter=None, # type: projectGetter
				 *args, **kwargs):
		#super(NisseBolle, self).__init__(parent, 'projects', 'id', {})
		QtGui.QWidget.__init__(self, parent)

		class FakeApp(object):
			def subscribe(self, widget, what):
				return self
		self.app = FakeApp() # type: ActivityApp
		self.app.subscribe(self, 'what')

##		self.setObjectName('ItemList-%s' % what)

##		self.checkBoxes = {}
##
##		from .activity_panel import get_app

		self._what = 'project'
		self._columnName = 'id'
		self.props = None
		self.checkBoxes = {}
		self.guiState = {}
		self.build()
		if dataGetter:
			data = dataGetter()
			data

	def hasFilters(self):
		return False

	def getCondition(self, *args, **kwargs):
		return {}
