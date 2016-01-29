import qshot
from qshot.qt import QtGui,QtCore,Qt

class CreateFilesDialog(QtGui.QDialog):
	signal_create_files = QtCore.Signal(list)
	import qshot.ui.dialog_buttonsRight_ui as _dialog_ui

	def __init__(self, parent, entity_type, projectname):
		super(CreateFilesDialog, self).__init__(parent)
		self.DICT = self.__dict__
		self.entity_type = entity_type
		self.projectname = projectname

		self.gui = self._dialog_ui.Ui_Dialog()
		self.gui.setupUi(self)
		self.resize(10,10)

		lay = QtGui.QVBoxLayout(self.gui.frame)
		lay.setMargin(10)

		settings = self.settings().get('steps', {})
		self.checkboxes = {}
		for step in ('Root Folder','Public Files',
		             'Design','Model','Look','Texture','Rig'):
			step_code = step.split(' ')[0].lower()
			cb = QtGui.QCheckBox(step)
			cb.setChecked(settings.get(step_code, False))
			self.checkboxes[step_code] = cb
			lay.addWidget(cb)
		lay.addWidget(QtGui.QPushButton('Yeah!'))
		if not settings:	
			self.checkboxes['root'].setChecked(True)	

	def getValues(self):
		return [x for x,cb in self.checkboxes.items() if cb.isChecked()]

	def accept(self):
		steps = [x for x,cb in self.checkboxes.items() if cb.isChecked()]
		self.signal_create_files.emit(steps)

	def closeEvent(self, event):
		self.saveSettings()
		super(CreateFilesDialog, self).closeEvent(event)

	def saveSettings(self):
		qsettings = QtCore.QSettings(*qshot.__id__)
		steps = dict((k,cb.isChecked()) for k,cb in self.checkboxes.items())
		qsettings.setValue(('CreateFilesDialog-%s-%s' 
		                    % (self.entity_type, self.projectname)), 
		                   {'steps':steps})

	def settings(self):
		qsettings = QtCore.QSettings(*qshot.__id__)
		return qsettings.value(('CreateFilesDialog-%s-%s' 
		                        % (self.entity_type, self.projectname)),{})



def createFilesAction(parent, entities, steps):
	import qshot.projectpaths.assetpath as assetpath
	reload(assetpath)
	result = assetpath.create_default_files(entities[0]['projectname'], 
	                                        [entities[0]], steps)
	message = []
	if result['exists']:
		message.append('Skipped %i files/folders that already exist.' % len(result['exists']))
	if result['created']:
		message.append('Created %i files/folders:' % (len(result['created'])))
		for f in result['created']:
			message.append('   '+f)
	else:
		message.append('No new files/folders created.')
	QtGui.QMessageBox.information(parent, 'Create Files/Folders', 
                                  '\n'.join(message),
                                  QtGui.QMessageBox.Ok)
if __name__=='__main__':
	app = QtGui.QApplication([])
	widget = CreateFilesDialog(None, [{'projectname': 'babab', 
	                                   'entity_type': 'napkin_sim'}])
	def happy():
		print 'YEAH'
	def sad():
		print 'NO WAY'
	widget.accepted.connect(happy)
	widget.rejected.connect(sad)
	widget.show()
	app.exec_()