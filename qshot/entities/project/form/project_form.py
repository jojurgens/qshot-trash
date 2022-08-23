from qshot.api import GigaCache
import qshot.config.projects as pconfig
from qshot.gui.form import entity_form
from qshot.entities.project.form.ui import project_form_ui # fuck python 3
from qshot.entities.project.form.ui import project_form_horizontal_ui


class VeryNewForm(entity_form.Form):
	entity_type = 'Project'
	uiClass = project_form_ui.Ui_Form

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