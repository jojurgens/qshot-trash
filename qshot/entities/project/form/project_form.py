from qshot.qt import QtGui
from qshot.gui.form import entity_form2
from qshot.entities.project.form import project_form_old_ui # from .


class Form(entity_form2.Form):
	#entity_type = 'Form'
	uiClass = project_form_ui.Ui_Form

	_comboColumns = []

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
	app = QtGui.QApplication([])
	widget = Form(None, None)
	widget.loadForm(PROJECT)
	from qshot.qt.style import applyStyle
	applyStyle()
	widget.show()
	app.exec_()