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
	page_type = 'TaskGroupDefault'
	_log = loggers.getLogger('qshot.gui.SIDEBAR.SideBar(TaskGroupDefault)')

	def _boxConfig2018(self):

		bx18 = odict()

		bx18['misc'] = {
		    'boxClass': MiscBox,
		    'boxTitle': 'Misc',
		    'what': 'misc',
		    'APPX': self.app18
		}

		bx18['category'] = {
		    'boxClass': sidebar_box_projex.XTreeFilterBox,
		    'boxTitle': 'Category',
			'dataGetter': lambda **xx: funky_sqla_select('TaskGroupDefault', ['category'], **xx),
		    'boxSuper': 'ListFilterBox',
		    'maximumHeight': 400
		}

		bx18['qshot_type'] = {
		    'boxClass': sidebar_box_projex.XTreeFilterBox,
		    'boxTitle': 'Qshot Type',
			'dataGetter': lambda **xx: funky_sqla_select('TaskGroupDefault', ['qshot_type'], **xx),
		    'boxSuper': 'ListFilterBox',
		    'maximumHeight': 200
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


from qshot.qt import QtGui, QtCore
import qshot.icons2 as qicons
import qshot.apps.qclock.gui.activity_panel.listwidgets as qclock_listwidgets
import qshot.sql.model as m
import sqlalchemy as sqa

# feeble refactor attempt. this will have to wait...

def funky_sqla_select(table='TaskGroup', columns=None, **filters):
	if isinstance(table, basestring):
		table = m.TABLES[table]

	columns = columns or ['id', 'projectname']
	select_columns = [getattr(table, col) for col in columns]

	query = (sqa.select(select_columns)
			           .group_by(select_columns[0]))

	for filter_column, value in filters.items():
		filter_column = getattr(m.Role, filter_column)
		query = query.where(filter_column==value)

	resultproxy = table.session.execute(query)

	result = []
	for row in resultproxy:
		value = row[0]
		print(row)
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


class MiscBox(sidebar_box2.Box2):
	signal_box_is_dirty = QtCore.pyqtSignal(bool)
	signal_box_changed_2015 = QtCore.pyqtSignal()

	_log = loggers.getLogger('qshot.gui.SIDEBAR.taskbox.DateBox')

	def buildBox(self):
		self._log.debug('')
		from qshot.qt import qtwidgets2 as qtw
		from qshot.qt.widgets import lineEdit2 as lineEdit

		with qtw.VBoxLayout(self) as self.mainLayout:
			self.w_name = lineEdit.FunkyLineEdit()
			self.w_name.setPlaceholderText('Name')
			self.w_name.funkyTextEditDone.connect(self.onChanged)
			self.mainLayout.addWidget(self.w_name)

			self.w_number = lineEdit.FunkyLineEdit()
			self.w_number.setPlaceholderText('NFI Number')
			self.w_number.funkyTextEditDone.connect(self.onChanged)
			self.mainLayout.addWidget(self.w_number)

			self.w_version = qtw.CheckBox('Version 2 Only',
										  clicked=self.onChanged)
			#self.w_important = qtw.CheckBox('Main Only',
			#							  clicked=self.onChanged)
			self.w_used = qtw.CheckBox('Only Show Used',
									   clicked=self.onChanged)


	def onChanged(self, *x):
		self._log.info('')
		if not self.signalsBlocked():
			self.signal_box_changed_2015.emit()

	def getGuiValues(self):
		values = {}
		if self.w_name.text():
			values['name'] = self.w_name.text()
		if self.w_number.text():
			values['number'] = self.w_number.text()
		#if self.w_important.isChecked():
		#	values['important'] = True
		if self.w_version.isChecked():
			values['version'] = True
		if self.w_used.isChecked():
			values['used'] = True
		return values

	def getCondition(self, caller='?'):
		values = self.getGuiValues()
		filters = []
		if values.get('name'):
			filters.append(['label', 'contains', values['name']])
		if values.get('number'):
			filters.append(['number', 'startswith', values['number']])
		#if values.get('important'):
		#	filters.append(['important', 'is', True])
		if values.get('version'):
			filters.append(['version', 'is', 2])
		if values.get('used'):
			filters.append(['taskgroup_count', 'larger', 0])
		if filters:
			return {
				'operator': 'all',
				'conditions': filters
			}
		else:
			return {}

	def hasFilters(self):
		return self.getGuiValues() != {}

	def clearSelection(self, *x):
		self.blockSignals(True)
		self.w_name.setText('')
		self.w_numbers.setText('')
		self.w_important.setChecked(False)
		self.w_version.setChecked(False)
		self.blockSignals(False)
		self._emitSignal(force=True)

	def _emitSignal(self, caller='?', force=False):
		if hasattr(self, '_blockingSignal') \
		   or (not force and not self.gui.enableFilters.isChecked()):
			return
		if hasattr(self, '_blockingSignal'):
			return
		self.signal_box_is_dirty.emit(self.gui.enableFilters.isChecked())
		self.signal_box_changed_2015.emit()