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
	pyuic = 'C:/Python27/Lib/site-packages/PyQt4/uic/pyuic.py'

	import os
	import sys
	from qshot.qt import QtCore, QtGui

	def doIt(ui, py):
		os.system('%s "%s" --execute --debug --indent 0 --output "%s"' % (pyuic, ui, py))

		FILE = open(py, 'r')
		code = []
		retranslateUi = False
		for line in FILE.readlines():
			#if 'QtGui.QSplitter' in line:
			#	line = '\n'+line.replace('QtGui.QSplitter', 'qshot.qt.widgets.stateful.StatefulSplitter')
			if 'retranslateUi' in line:
				retranslateUi = True
			if '.setObjectName(' in line:
				code.append('')
			elif not retranslateUi and ' = QtGui.' in line and 'QBrush' not in line:
				code.append('\n'+line)
			else:
				line = line.replace('../S:/pipeline/qScripts/qScripts_jj/qscripts/packages/', '../../../../')
				code.append(line)
		code = ''.join(code)
		code = code.replace('_fromUtf8', 'utf')
		code = code.replace('../../../../gui/resources', ICONS)


		#try:
		header, code = code.split('class ')
		header = header.replace('from qshot.qt import QtCore, QtGui',
		                        ('from qshot.qt import QtCore, QtGui\n'
		                         'import qshot.qt.widgets.stateful\n\n'))
		header += 'tr = QtGui.QApplication.translate\nutf8 = QtGui.QApplication.UnicodeUTF8\n\n'
		#header += 'import qshot.qt.widgets.stateful\n\n'

		code = code.replace('QtGui.QApplication.translate', 'tr')
		code = code.replace('QtGui.QApplication.UnicodeUTF8', 'utf8')
		code = code.replace('app = QtGui.QApplication(sys.argv)',
	                        'app = QtGui.QApplication(sys.argv)\n'+\
	                        '\tapp.setStyle("Plastique")')

		FILE = open(py, 'w')
		FILE.write(header+'\nclass '+code)
		FILE.close()
		#except:
##			FILE = open(py, 'w')
##			FILE.write(code)
##			FILE.close()

	from qshot.lib.qpath import Path
	for f in Path().files('*.ui'):
		doIt(f, f.replace('.ui', '_ui.py'))
	print 'Done'


"""
"C:\Python2x\Lib\site-packages\PyQt4\pyrcc4.exe" -o "C:\Users\joju\Documents\_SYNC\qscripts_jj2\qscripts\packages\qshot\qshot_1_6_5\qshot\gui\ui\qshot2_rc.py" "C:\Users\joju\Documents\_SYNC\qscripts_jj2\qscripts\packages\qshot\qshot_1_6_5\qshot\gui\ui\qshot2.qrc"
"""