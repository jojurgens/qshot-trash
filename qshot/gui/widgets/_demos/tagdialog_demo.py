import qshot
from qshot.qt import QtGui
from qshot.qt.darkscheme import applyScheme
from qshot.gui.widgets.tagEditor import TagDialog


if __name__=='__main__':
	class Test(TagDialog):
		def __init__(self, *x, **xx):
			super(Test, self).__init__(*x, **xx)
			self.label = QtGui.QLabel('')
			self.verticalLayout.addWidget(self.label)

		def accept(self, *x):
			for k in ('f_add', 'f_replace', 'f_remove'):
				if getattr(self, k).isChecked():
					operation = k[2:]
			self.label.setText(operation + ': ' + ','.join(self.tagEdit.tags()))

	qapp = QtGui.QApplication([])
	app = qshot.core.Application(id_2018=[qshot.__id2__,'Demo/TagDialog'])
	widget = Test(None, app, entity_type='Shot', column='tagstr', project_id=958)
	applyScheme(widget)
	widget.show()

	def cb(*x):
		print(x)

	widget.tagDialogValueChanged.connect(cb)
	qapp.exec_()