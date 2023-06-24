import qshot
from qshot.config.projects import default_projects
from qshot import icons2 as qicons
from qshot.qt import QtGui
from qshot.api import GigaCache
import qshot.config.projects as pconfig
from qshot.gui.form import entity_form
from qshot.entities.project.form.ui import project_form_ui # fuck python 3
from qshot.entities.project.form.ui import project_form_horizontal_ui


class VeryNewForm(entity_form.Form):
	entity_type = 'Project'
	uiClass = project_form_ui.Ui_Form


	def buildForm(self, parent):
		super(VeryNewForm, self).buildForm(parent)
		if qshot._QPROJECT:
			# the various tabs are part of the form ui, which is a bit hacky. Fix later
			tabWidget = self.widget.gui.tabWidget

			#from qshot.apps.qproject.gui.pages.position import position_page
			#self.taskgroupPage = position_page.Page(self.widget, self.appx,
			#									   default_projects['NO_PROJECT'],
			#									   objectName2018 = 'ProjectForm/Role',
			#									   has_sidebar = False)
			#self.taskgroupPage.buildPage()

			from qshot.apps.qproject.gui.pages.taskgroup import taskgroup_page
			self.taskgroupPage = taskgroup_page.Page(self.widget, self.appx,
													 default_projects['NO_PROJECT'],
													 objectName2018 = 'ProjectForm/TaskGroup',
													 has_sidebar = False)
			self.taskgroupPage.buildPage()



			icon = QtGui.QIcon()
			icon.addPixmap(QtGui.QPixmap(":/entities/User"))
			tabWidget.addTab(self.taskgroupPage.widget, icon, ' Activities ')

	def loadForm(self, rows, **xx):
		super(VeryNewForm, self).loadForm(rows)
		if not isinstance(rows, (list, tuple)):
			rows = [rows]
		if qshot._QPROJECT:
			if rows:
				conditionHack = {
					'conditions': {
						'conditions': [
							{'_hello': u'dfwpfouwhfeu',
							 'conditions': [['project_id', 'is', rows[0]['id']]],
							 'operator': 'all'}]}}
				self.taskgroupPage._on_sidebar_filters_changed(
					caller='VeryNewForm.loadForm', filters=conditionHack
				)
			else:
				self.taskgroupPage._clearPage()

	def populateWidgets(self):
		for column, values in [
			('status', pconfig.statuses()),
			('technique', pconfig.techniques()),
			('project_type', pconfig.project_types()),
			('year', pconfig.years()),
			('resolution', pconfig.resolutions()),
			('fps', pconfig.fps())
			]:
			combo = self.widget.widgets[column]
			combo._comboPopulate(values)

		super(VeryNewForm, self).populateWidgets()

class VeryNewHorizontalForm(VeryNewForm):
	uiClass = project_form_horizontal_ui.Ui_Form

if __name__=='__main__':
	PROJECT = {
		'agency': None,
		'client': u'',
		'code': u'heltsuper',
		'entity_type': 'Project',
		'fm': 191,
		'fps': 24,
		'id': 1007,
		'name': u'Helt Super',
		'description': 'slakdlskdskd',
		'path_root': u'N:/heltsuper/feature',
		'path_unc': u'//qfile02.qvisten.no/heltsuper/feature',
		'project_type': u'Feature Film',
		'resolution': u'1858x778',
		'retired': 0,
		'start_date': None,
		'due_date': None,
		'status': u'Active',
		'tag_str': u'foo#barf',
		'technique': u'3d',
		'year': 2021,
		'thumbnail': {
			'thumbnail_fit': '16:9',
			'thumbnail_path': u'S:/pipeline/qshot_storage2/thumbnails/NO_PROJECT/Project/1007/thumbnail_320.jpg',
			}
	}
	from  qshot.qt import QtGui
	app = QtGui.QApplication([])
	widget = VeryNewForm(None, None)
	widget.loadForm(PROJECT)
	from qshot.qt.style import applyStyle
	applyStyle()
	widget.show()
	app.exec_()