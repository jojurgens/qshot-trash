#!/usr/bin/python
# -*- coding: utf-8-*-
# ------------------------------------------------------------------------------
# set sys.path
import imp, os, sys
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
# ------------------------------------------------------------------------------


PYUIC = 'C:/Python26/Lib/site-packages/PyQt4/uic/pyuic.py'

def build(path):
	from PyQt4 import QtCore, QtGui, uic

	from qshot.lib.qpath import Path
	for f in Path('.').files('*.ui'):
		doIt(f, f.replace('.ui', '_ui.py'))
	print 'Done'

##	print(r'"C:\Python26\Lib\site-packages\PyQt4\pyrcc4.exe" '
##	          r'-o "C:\Users\joju\SkyDrive\pipeline\qscripts\qscripts_jj2\qscripts\packages\qshot\qshot_2_1\qshot\gui\ui\qrc.py" '
##	          r'"C:\Users\joju\SkyDrive\pipeline\qscripts\qscripts_jj2\qscripts\packages\qshot\qshot_2_1\qshot\gui\ui\qrc.qrc"')


def doIt(ui, py):

	parentdir = os.path.dirname(os.path.dirname(os.path.dirname(__file__))).replace('\\','/')
	icondir = parentdir + '/icons/'
	icondir = icondir.replace('\\','/')

	os.system('%s "%s" --execute --debug --indent 0 --output "%s"' % (PYUIC, ui, py))

	script = open(py, 'r').read()
	script = script.split('\nclass ')
	script = '''
from qshot.qt import QtCore, QtGui
def tr(x, text, *xxx):
	return text
utf8 = unicode
utf = unicode
_fromUtf8 = unicode

class ''' + script[1]

	code = []
	for line in script.split('\n'):
		if '.setObjectName(' in line:
			code.append(line+'\n')
		elif line=='from PyQt4 import QtWebKit':
			code.append('from qshot.qt import QtWebKit')
		elif not any([x in line for x in \
	               ('self.vboxlayout', 'self.placeHolderView', 'MainWindow.resize',
	                #'self.label', 'self.xml_lineEdit'
	                )]):
			# 2014
			if 'IndianHeadTestPattern16x9' in line:
				line = '\t\ticon.addPixmap(QtGui.QPixmap("S:/pipeline/qshot_storage/placeholders/IndianHeadTestPattern16x9.png"))'

			if 'gui/resources' in line:
				a,b = line.split('_fromUtf8(')
				b = b.split('resources/')[1]
				#b = b.split(')), QtGui.QIcon.Normal')[0]
				#line = ''\t\ticon2.addPixmap(QtGui.QPixmap('
				line = '{a}("{icondir}{b}'.format(**locals())
			if any([x in line for x in ('../project_type/', '../technique/', '../status/')]):
				line = line.replace('../', parentdir + '/qshot/entities/project/page/')

			else:
				line = line.replace('import qrc_rc', 'import qshot.gui.ui.qrc_rc as qrc_rc')

			code.append(line)
	code = '\n'.join(code)
	code = code.replace('../S:/pipeline/qScripts/qScripts_jj2/qscripts/packages/', '../../../')

	FILE = open(py, 'w')
	FILE.write(code)
	FILE.close()