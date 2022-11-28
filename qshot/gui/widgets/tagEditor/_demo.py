from __future__ import print_function

import qshot
from qshot.qt import QtGui
from qshot.qt.darkscheme import applyScheme
from qshot.gui.widgets.tagEditor import TagDialog


class Test(TagDialog):
	def __init__(self, *x, **xx):
		super(Test, self).__init__(*x, **xx)
		self.label = QtGui.QLabel('')
		self.verticalLayout.addWidget(self.label)
		self.setWindowTitle(xx['column'])

	def accept(self, *x):
		for k in ('f_add', 'f_replace', 'f_remove'):
			if getattr(self, k).isChecked():
				operation = k[2:]
		self.label.setText(operation + ': ' + ','.join(self.tagEdit.tags()))

if __name__=='__main__':
	qapp = QtGui.QApplication([])
	app = qshot.core.DemoApplication(id_2018=[qshot.__id2__,'Demo/TagDialog'])
	widget = Test(None, app, entity_type='Shot', column='tagstr', project_id=1008)
	applyScheme(widget)
	widget.show()


	app2 = qshot.core.DemoApplication(id_2018=[qshot.__id2__,'Demo/TagDialog'])
	widget2 = Test(None, app, entity_type='Shot', column='var_groom', project_id=1008)
	applyScheme(widget2)
	widget2.show()

	def cb(*x):
		print(x)

	widget.tagDialogValueChanged.connect(cb)
	widget2.tagDialogValueChanged.connect(cb)
	qapp.exec_()
