##import qshot
##from qshot import odict, loggers, api
##from qshot.qt import QtGui
##from qshot.api import Keywords as op
##import qshot.config.tasks as config_tasks
import qshot.qt.qtwidgets2 as qtw
##import qshot.icons2 as qicons
import qshot.gui.sidebar.sidebar_datebox2 as sidebar_datebox2
##import qshot.gui.sidebar.sidebar_box_projex as sidebar_box_projex
import qshot.gui.sidebar.sidebar_box_projex2 as sidebar_box_projex2
##import qshot.apps.qproject.gui.pages.taskgroup.taskgroup_sidebar as taskgroup_sidebar
import qshot.entities.taskwork.page.taskwork_sidebar_queries as queries




class TaskWorkDateBox(sidebar_datebox2.DateBox2):
	_filterColumn = 'date'
	def buildBox(self):
		super(TaskWorkDateBox, self).buildBox()
		self.gui.w_before_after.setMaximumWidth(70)


class ProjectBox(sidebar_box_projex2.XTreeFilterBox2):
	def buildBox(self):
		super(ProjectBox, self).buildBox()
		self.showActiveOnly = qtw.CheckBox(
			self, 'Active Only', parentLayout=self.mainLayout,
			checked=True,
			clicked=self.populate
		)

	def populate(self, **kwargs):
		data = queries.fetch_projects(self.showActiveOnly.isChecked())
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


class UserBox(sidebar_box_projex2.XTreeFilterBox2):
	def buildBox(self):
		super(UserBox, self).buildBox()
		self.showActiveOnly = qtw.CheckBox(
			self, 'Active Only', parentLayout=self.mainLayout,
			checked=True,
			clicked=self.populate
		)

	def populate(self, **kwargs):
		data = queries.fetch_users(self.showActiveOnly.isChecked())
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


class TaskgGroupBox(sidebar_box_projex2.XTreeFilterBox2):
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