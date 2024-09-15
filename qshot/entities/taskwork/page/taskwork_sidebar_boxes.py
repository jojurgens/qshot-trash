import datetime as dt
import qshot.qt.qtwidgets2 as qtw
import qshot.gui.sidebar.datefilterbox.gui as datefilterbox
from qshot.gui.sidebar.sidebar_box_projex2 import XTreeFilterBox2
import qshot.entities.taskwork.page.taskwork_sidebar_queries as queries


class TaskWorkDateBox(datefilterbox.DateFilterBox):
	_filterColumn = 'date'

class ProjectBox(XTreeFilterBox2):
	def buildBox(self):
		super(ProjectBox, self).buildBox()
		self.showActiveOnly = qtw.CheckBox(
			self, 'Active Only', parentLayout=self.mainLayout,
			checked=True,
			clicked=self.populate
		)

	def populate(self, **kwargs):
		data = queries.fetch_projects(self.showActiveOnly.isChecked())
		# data looks like this:
		#[{'id': 1010, 'code': 'bukkene', 'name': 'Bukkene Bruse', 'project_type': 'Feature Film',
		#' status': 'Active', 'department': 2, 'brand': 'Bukkene Bruse',
		# 'icon': <PySide2.QtGui.QIcon...},
		super(ProjectBox, self).populate(data, groupBy='project_type')

	def getCondition(self, caller='?', ignore=None, returnEmpty=False):
		selectedData = self.getGuiValues()['selected']
		ids = [x['id'] for x in selectedData]
		if ids:
			return {
			    'operator': 'all',
			    'conditions': [['project_id', 'is', ids]],
			    '_hello': self.objectName()+'/1d13d1'
			}

	def getGuiValues(self):
		# FixMe: default is to just return selected, which is lame
		return {
			'activeOnly': self.showActiveOnly.isChecked(),
			'selected':self.listWidget.selectedData(stripIcons=True)
		}

	def getBoxSettings(self, updateBoxPrefs=None):
		return super(ProjectBox, self).getBoxSettings(updateBoxPrefs)


class UserBox(XTreeFilterBox2):
	def __init__(self, *args, **kwargs):
		super(UserBox, self).__init__(*args, **kwargs)

	def buildBox(self):
		super(UserBox, self).buildBox()
		self.showActiveOnly = qtw.CheckBox(
			self, 'Active Only', parentLayout=self.mainLayout,
			checked=True,
			clicked=self.populate
		)

	def populate(self, **kwargs):
		data = queries.fetch_users(self.showActiveOnly.isChecked())
		# data looks like this:
		#[{'code': 'Adrian.d', 'id': 1005, 'name': 'Adrian.d', 'shortname': 'Adrian.d'}]
		super(UserBox, self).populate(data)

	def getCondition(self, caller='?', ignore=None, returnEmpty=False):
		# FixMe: Filter key, for eample user_id in qshot.entities.taskwork.page.taskwork_sidebar.UserBox
		selectedData = self.getGuiValues()['selected']
		ids = [x['id'] for x in selectedData]
		if ids:
			return {
			    'operator': 'all',
			    'conditions': [['user_id', 'is', ids]],
			    '_hello': self.objectName() + '/13d123d',
			}

	def getGuiValues(self):
		# FixMe: default is to just return selected, which is lame
		return {
			'activeOnly': self.showActiveOnly.isChecked(),
			'selected':self.listWidget.selectedData()
		}


class TaskgGroupBox(XTreeFilterBox2):
	def buildBox(self):
		super(TaskgGroupBox, self).buildBox()
		self.showEnded = qtw.CheckBox(
			self, 'Ended', parentLayout=self.mainLayout,
			checked=False,
			clicked=self.populate
		)

	def populate(self, **kwargs):
		from qshot.qsix import reload
		reload(queries)
		data = queries.fetch_taskgroups(self.showEnded.isChecked())
		# data looks like this:
		# [{'number': 11, 'category_number': '666', 'taskgroup_category': 'Produsentforeningen',
		#   'taskgroup_label': 'Produsentforeningen', 'id': [421], 'ended': 0, 'groupColumn':
		#   '666 Produsentforeningen', 'code': '11: Produsentforeningen', 'name': '11: Produsentforeningen'}]
		super(TaskgGroupBox, self).populate(data, groupBy='groupColumn')

	def getCondition(self, caller='?', ignore=None, returnEmpty=False):
		from qshot.qsix import reload
		reload(queries)
		selectedData = self.getGuiValues()['selected']
		return queries.taskgroup_condition(selectedData)

	def getGuiValues(self):
		# FixMe: default is to just return selected, which is lame
		return {
			'ended': self.showEnded.isChecked(),
			'selected':self.listWidget.selectedData()
		}

if __name__=='__main__':
	from qshot.qt import QtGui
	_qapp = QtGui.QApplication([])
	#def dataGetter(*x):
	#	return [
	#		{'name':'AAA', 'code': 'a', 'id': 1},
	#		{'name':'BBB', 'code': 'b', 'id': 1},
	#		{'name':'CCC', 'code': 'c', 'id': 1}
	#	]
	#_args = {
	#	#'appPrefsPassToBox': {},
	#	'boxObjectName': 'dingDangDong',
	#	#'config_page': None,
	#	#'dataGetter': dataGetter,
	#	#'height': 175,
	#	#'kwargs': {'boxHeight': None,
	#	#		   'boxSuper': 'ListFilterBox',
	#	#		   'hello': 'fqw3ry3245'},
	#	#'maximumHeight': None,
	#	#'parent': <qshot.gui.sidebar.sidebar.SideBarGui object at 0x000001E6A6DF5208>,
	#	#'self': <qshot.entities.taskwork.page.taskwork_sidebar_boxes.UserBox 'user_id' at 0x000001E6A6DC6DC8>,
	#	#'setHeightFromItemCount': True,
	#	#'showFilterBar': True,
	#	'values': None,
	#	'what': 'user_id'
	#}
	_args = {
		'appPrefsPassToBox': {},
		'boxHeight': None,
		'boxObjectName': 'NO_PROJECT/TaskWork-page[3]/SideBar/bx/user_id',
		'boxSuper': 'ListFilterBox',
		'height': 175,
		'hello': 'fqw3ry3245',
		'maximumHeight': None,
		'setHeightFromItemCount': True,
		'values': None,
		'what': 'user_id'
	}
	_box = UserBox(-1, **_args)
	_box.populate()
	_box.show()
	def signal_boxfilters_changed(*x):
		print('signal_boxfilters_changed', x)
	def signal_boxChanged_2018(*x):
		print('signal_boxChanged_2018', x)
		print('getBoxSettings', _box.getBoxSettings())
		print('getCondition', _box.getCondition())
	_box.signal_boxfilters_changed.connect(signal_boxfilters_changed)
	_box.signal_boxChanged_2018.connect(signal_boxChanged_2018)
	_qapp.exec_()
