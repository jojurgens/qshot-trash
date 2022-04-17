"""
Made an Import Take tool, so you can fix wrongly named takes yourself

Just one thing first, if the problem is that a take has been created through
QTake - so that it's in the right place already - but is missing from Qshot,
you should simply dom the following

# Create the take on another machine
# Edit the machine entry on the new take, so that it points to the machine that the real take was created on
# Run Refresh Take Data

Anyway, if a take has been created under the wrong shot or through Dragon:
# Create the take you want to import the footage into
# Right click it in Qshot and select Import Take
# In the window that opens, load the take.xml file from the take your importing from
# Do the import
# Refresh Qshot, check the take in Rv and finish it in Qshot

So, if you created
G:\hakkebakke\studio_testing\animation_tests\Todor\Todor_ClausTest1.dgn\Todor_ClausTest1_Take_01
through Dragon, and want it to become q001.0_s001.0_anim1_t1:

# Create q001.0_s001.0_anim1_t1 in Qshot
# Right click, select Import Take
# Load the take.xml from the Todor take folder
# Do the import
# Refresh Qshot, check the take in Rv and finish it in Qshot
"""
from __future__ import print_function
import sys
import qshot
from qshot.qt import QtGui, QtCore, Qt
from qshot.qt import process_dialog
import qshot.icons2 as qicons
from qshot import Path

class ImportTakeDialog(QtGui.QDialog):
	def __init__(self, parent, target_take):
		super(ImportTakeDialog, self).__init__(parent)
		lay = QtGui.QVBoxLayout(self)
		self.setLayout(lay)
		self._progressWidget = ImportTakeProgressWidget(self, target_take)
		lay.addWidget(self._progressWidget)

		self.setWindowTitle('Import Take')
		self.setWindowIcon(qicons.actions.install.QIcon)

class ImportTakeProgressWidget(process_dialog.ProcessWidget):
	def __init__(self, parent, target_take):
		self._target_take = target_take
		self.commands = None
		super(ImportTakeProgressWidget, self).__init__(parent)

	def buildWidget(self, showStartButton=False):
		super(ImportTakeProgressWidget, self).buildWidget(False, simplified=True)
		from qshot.qt.widgets import pathWidget, separator

		lab0 = QtGui.QLabel('Close QTake before running Import Take!')

		self._path = pathWidget.PathWidget(self, fileMode='ExistingFile')
		lab1 = QtGui.QLabel('1. Select the take folder or take.xml file for the take you want to import into this one. '
		                    '(Click the folder button, or just drag and drop the folder or xml file into the text field')

		lab2 = QtGui.QLabel('2. Run Preview, and carefully check that the paths that show below look correct.')
		butt2 = QtGui.QPushButton('Preview')
		butt2.clicked.connect(lambda: self.run(True))

		lab3 = QtGui.QLabel('3. If everything looks correct, go ahead.')
		self.runButton = QtGui.QPushButton('Do It!')
		self.runButton.clicked.connect(lambda: self.run(False))

		i = 0
		self.verticalLayout.insertWidget(i, lab0); i += 1
		self.verticalLayout.insertWidget(i, lab1); i += 1
		self.verticalLayout.insertWidget(i, self._path); i += 1
		self.verticalLayout.insertWidget(i, separator.Separator(self)); i += 1

		self.verticalLayout.insertWidget(i, lab2); i += 1
		self.verticalLayout.insertWidget(i, butt2); i += 1
		self.verticalLayout.insertWidget(i, separator.Separator(self)); i += 1

		self.verticalLayout.insertWidget(i, lab3); i += 1
		self.verticalLayout.insertWidget(i, self.runButton); i += 1

	def _runButtonClicked(self):
		#self.commands = [[process_dialog.__file__, 'hello %i' % i] for i in range(10)]
 		#self.run(self.commands.pop(0))
		self.run(dry_run=True)

	def run(self, dry_run):
		sourcepath = Path(self._path.text().replace('"',''))
		if not sourcepath:
			QtGui.QMessageBox.warning(self, "Stuff ain't right",
			                          'No take folder or take.xml selected',
			                          QtGui.QMessageBox.Ok)
			return
		if not sourcepath.exists():
			QtGui.QMessageBox.warning(self, 'Not the way to do it',
			                          'Source take.xml does not exist',
			                          QtGui.QMessageBox.Ok)
			return
		if not sourcepath.endswith('xml'):
			if not Path(sourcepath, 'take.xml').exists():
				QtGui.QMessageBox.warning(self, 'Wrongness',
					                      'Please select a take folder or take.xml file',
					                      QtGui.QMessageBox.Ok)
				return
		#command =
		if not self._running:
			self._running = True
			self.output.setPlainText('')
			if self._showReport:
				self.report.setPlainText('')

			if self._showProgressBar:
				self.progressBar.show()
		# G:\hakkebakke\footage\q100.0\shots\q100.0_s005.0\take\q100-0_s005-0.dgn\q100-0_s005-0_Take_anim1-t1\take.xml
		#num = self.count-len(self.commands)
		#self.progressBar.setValue(num-1)
		#self.progressLabel.setText('Running %i of %i jobs' % (num, self.count))
		#if isinstance(command, basestring):
		#	command = [command]
		#args = self._target_take.copy()
		#args['sourcedir'] = Path(sourcepath).parent
##		args['dry_run'] = str(dry_run)
		command = [qshot.ROOT + r'\sm\footage\import_take.py',
		            '-take_id', str(self._target_take),
		            '-sourcedir', sourcepath]
		if dry_run:
			command.append('-dry_run')
		#           '{projectname} {seqname} {shotname} {layer} {takenum} "{sourcedir}" {dry_run}')\
		#    .format(**args)
		print(' '.join(map(str, command)))
		self.process.start(qshot._PYTHON, command)


	def commandDone(self, *x):
		self.finished.emit()
		self._running = False
		self.runButton.setEnabled(True)

if __name__ == '__main__':
	commands = [[__file__, x] for x in list('abcdefg')]
	from qshot.qt.style import applyStyle
	app = QtGui.QApplication([])
	# G:/solan3/footage/q001.0/shots/q001.0_s019.0/take/q001-0_s019-0.dgn/q001-0_s019-0_Take_anim1-t1/take.xml
	ui = ImportTakeDialog(None, 11255)
	ui.resize(1000,700)
	ui._progressWidget._path.setText(r'N:\kardemommeby\feature\output\shoot\slate_1404.dgn\slate_1404_Take_sm03test-t2\take.xml')
	ui.show()
	applyStyle()
	sys.exit(app.exec_())