from qshot.qsix import basestring, unicode
from qshot import odict, loggers
from qshot.qt import QtGui, QtCore
import qshot.sql.model as m
import sqlalchemy as sqa
import qshot.gui.sidebar.sidebar as sidebar
import qshot.gui.sidebar.sidebar_box2 as sidebar_box2
import qshot.gui.sidebar.sidebar_box_projex as sidebar_box_projex


class SideBar(sidebar.SideBar):
	page_type = 'TidsBanken'
	_log = loggers.getLogger('qshot.gui.SIDEBAR.SideBar(TidsBanken)')

	def _boxConfig2018(self):

		bx18 = odict()

		bx18['misc'] = {
		    'boxClass': MiscBox,
		    'boxTitle': 'Misc',
		    'what': 'misc',
		    'APPX': self.app18
		}

##		bx18['category'] = {
##		    'boxClass': sidebar_box_projex.XTreeFilterBox,
##		    'boxTitle': 'Category',
##			'dataGetter': self._categorySetter,
##		    'boxSuper': 'ListFilterBox',
##		    'maximumHeight': 200
##		}
##		bx18['version'] = {
##		    'boxClass': sidebar_box_projex.XTreeFilterBox,
##		    'boxTitle': 'Version',
##			'dataGetter': lambda **xx: funky_sqla_select('TidsBanken', ['version'], **xx),
##		    'boxSuper': 'ListFilterBox',
##		    'maximumHeight': 80
##		}
##
##		bx18['qshot_type'] = {
##		    'boxClass': sidebar_box_projex.XTreeFilterBox,
##		    'boxTitle': 'Qshot Type',
##			'dataGetter': lambda **xx: funky_sqla_select('TidsBanken', ['qshot_type'], **xx),
##		    'boxSuper': 'ListFilterBox',
##		    'maximumHeight': 50
##		}

		return bx18

	def _categorySetter(self, *x):
		data = funky_sqla_select('TidsBanken', ['category'])
		default = [
			{'code': '43 ANIMASJON'},
			{'code': '45 STOPMOTION'},
			{'code': '46 ANIMASJON'},
			{'code': '666 QVISTEN CUSTOM'},
			{'code': ''}
		]
		result = default[:]
		result.extend([x for x in data if x not in default])

		for x in result:
			x['code'] = ' '.join([y.capitalize() for y in x['code'].split(' ')])
		return result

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



# feeble refactor attempt. this will have to wait...

def funky_sqla_select(table='TaskGroup', columns=None, **filters):
	if isinstance(table, basestring):
		table = m.TABLES[table]

	columns = columns or ['id', 'projectname']
	select_columns = [getattr(table, col) for col in columns]

	query = sqa.select(select_columns)\
		       .group_by(select_columns[0])

	for filter_column, value in filters.items():
		filter_column = getattr(table, filter_column)
		query = query.where(filter_column==value)

	resultproxy = table.session.execute(query)

	result = []
	for row in resultproxy:
		value = row[0]
		print(row)
		if value is None:
			continue
		entry = {'code': unicode(value)}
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

			self.w_used = qtw.CheckBox('Only Show Used', clicked=self.onChanged)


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

	def clearSelection(self, *x, **xx):
		self.blockSignals(True)
		self.w_name.setText('')
		self.w_number.setText('')
		self.w_used.setChecked(False)
		self.blockSignals(False)
		self._emitSignal(force=True)

	def _emitSignal(self, caller='?', force=False):
		if hasattr(self, '_blockingSignal') \
		   or (not force and not self.gui.enableFilters.isChecked()):
			return
		if hasattr(self, '_blockingSignal'):
			return
		self.signal_box_is_dirty.emit(self.getCondition() != {})
		self.signal_box_changed_2015.emit()