import datetime as dt
import qshot.qt.qtwidgets2 as qtw
import qshot.gui.sidebar.datefilterbox.taskworks_datebox as sidebar_datebox2
import qshot.gui.sidebar.datefilterbox.gui as datefilterboxBeta
import qshot.gui.sidebar.sidebar_box_projex2 as sidebar_box_projex2
import qshot.entities.taskwork.page.taskwork_sidebar_queries as queries



class TaskWorkDateBox(sidebar_datebox2.DateBox2):
	_filterColumn = 'date'
	def buildBox(self):
		super(TaskWorkDateBox, self).buildBox()
		self.gui.w_before_after.setMaximumWidth(70)

class TaskWorkDateBoxBeta(datefilterboxBeta.DateBox2):
	_filterColumn = 'date'
	def buildBox(self):
		super(TaskWorkDateBoxBeta, self).buildBox()
		#self.gui.w_before_after.setMaximumWidth(70)
		#self.gui.enableFilters.setChecked(False)


class BoxWithFilters(sidebar_box_projex2.XTreeFilterBox2):
	#def loadWithFilters(
	#	self,
	#	department, # type: int
	#	start_date, # type: dt.date
	#	end_date # type: dt.date
	#):
	#	self
    #
	#def dataGetter(self, values=None, dataGetter=None):
	#	if values:
	#		return values
	#	if dataGetter:
	#		return
    #
	def populate(self, values=None, dataGetter=None, groupBy='', **kwargs):
		super(BoxWithFilters, self).populate(values, dataGetter, groupBy, **kwargs)

class ProjectBox(BoxWithFilters):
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


class UserBox(BoxWithFilters):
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


class TaskgGroupBox(BoxWithFilters):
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
