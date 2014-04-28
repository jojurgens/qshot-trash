import os, imp

if __name__=='__main__':

	# ------------------------------------------------------------------------------
	# set sys.path
	import imp
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	startup = imp.load_module('startup', *imp.find_module('startup', [x]))
	startup.startup()
	del(imp, startup)
	# ------------------------------------------------------------------------------

	ICONS = '../../../'
	pyuic = 'C:/Python26/Lib/site-packages/PyQt4/uic/pyuic.py'

	import os
	import sys
	from PyQt4 import QtCore, QtGui, uic

	def doIt(ui, py):
		os.system('%s "%s" --execute --debug --indent 0 --output "%s"' % (pyuic, ui, py))

		FILE = open(py, 'r')
		code = []
		for line in FILE.readlines():
			if '.setObjectName(' in line:
				code.append('\n')
			elif not any([x in line for x in \
				       ('self.vboxlayout', 'self.placeHolderView', 'MainWindow.resize',
				        #'self.label', 'self.xml_lineEdit'
				        )]):

				line = line.replace('../S:/pipeline/qScripts/qScripts_jj/qscripts/packages/', '../../../../')
				code.append(line)
		code = ''.join(code)
		code = code.replace('_fromUtf8', 'utf')

		code = code.replace('../../qgrid/','../qgrid/')
		code = code.replace('../S:/pipeline/qScripts/qScripts_jj/qscripts/packages/', '../../../')
		#code.replace('../../../../../gui/', '../../../../gui/')
		#../S:/pipeline/qScripts/qScripts_jj/qscripts/packages/

		for kill in (
		    'self.menuView.addAction(self.menu_Columns.menuAction())',
		    'self.menuView.addAction(self.menu_Grouping.menuAction())',
		    'self.menuView.addAction(self.action_Restore_Defaults)',
		    'self.menubar.addAction(self.menu_Publish.menuAction())',
		    'self.menubar.addAction(self.menuDebug.menuAction())',
		    'self.menubar.addAction(self.menuCrap.menuAction()'):
			code = code.replace(kill, '#'+kill)
##		code = code.replace('../../../../../../gui/resources', ICONS)
##		code = code.replace('../../../../../gui/resources', ICONS)
##		code = code.replace('../../../../gui/resources', ICONS)
##		code = code.replace('../../../gui/resources', ICONS)
##		code = code.replace('../../gui/resources', ICONS)
##		code = code.replace('../gui/resources', ICONS)
		code = code.replace('../../../../gui/resources', ICONS)


		try:
			header, code = code.split('class Ui_MainWindow')
			header += 'tr = QtGui.QApplication.translate\nutf8 = QtGui.QApplication.UnicodeUTF8\n\n'
			code = code.replace('QtGui.QApplication.translate', 'tr')
			code = code.replace('QtGui.QApplication.UnicodeUTF8', 'utf8')
			code = code.replace('app = QtGui.QApplication(sys.argv)',
				                'app = QtGui.QApplication(sys.argv)\n'+\
				                '\tapp.setStyle("Plastique")')

			FILE = open(py, 'w')
			FILE.write(header+'\nclass Ui_MainWindow'+code)
			FILE.close()
		except:
			FILE = open(py, 'w')
			FILE.write(code)
			FILE.close()

	from qshot.lib.qpath import Path
	for f in Path().files('*.ui'):
		doIt(f, f.replace('.ui', '_ui.py'))
	print 'Done'


"""
"C:\Python26\Lib\site-packages\PyQt4\pyrcc4.exe" -o "C:\Users\joju\Documents\_SYNC\qscripts_jj2\qscripts\packages\qshot\qshot_1_6_5\qshot\gui\ui\qshot2_rc.py" "C:\Users\joju\Documents\_SYNC\qscripts_jj2\qscripts\packages\qshot\qshot_1_6_5\qshot\gui\ui\qshot2.qrc"
"""