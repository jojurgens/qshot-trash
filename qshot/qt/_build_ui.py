#!/usr/bin/python
# -*- coding: utf-8-*-
import os, sys
from PyQt4 import QtCore, QtGui, uic
try:
	from qshot.lib.qpath import Path
except:
	opd = os.path.dirname
	sys.path.insert(0, opd(opd(opd(__file__))))
	from qshot.lib.qpath import Path

##PYUIC = 'C:/Python2x/Lib/site-packages/PyQt4/uic/pyuic.py'
##if not os.path.exists(PYUIC):
PYUIC = 'C:/Python27/Lib/site-packages/PyQt4/uic/pyuic.py'


def build(uidir):
	uidir = Path(uidir)
	if uidir.isfile():
		uidir = uidir.parent

	result = []
	for ui in uidir.files('*.ui'):
		py = ui.replace('.ui', '_ui.py')
		if py.exists() and py.newer(ui):
			result.append('Up to date: ' + py.name)
			continue
		doIt(ui, py)
		result.append('Generated:  ' + py.name)
	print '-' * 80
	print '\n'.join(result)

# C:\GIGAPY\PyQt4-QtDesigner\pyrcc4.exe -o "C:\Users\Jo\AppData\Roaming\Shotgun\bundle_cache\app_store\tk-multi-pythonconsole\v1.1.2\python\app\ui\resources_rc.py" "C:\Users\Jo\AppData\Roaming\Shotgun\bundle_cache\app_store\tk-multi-pythonconsole\v1.1.2\resources\resources.qrc"
##	print(r'"C:\Python2x\Lib\site-packages\PyQt4\pyrcc4.exe" '
##	          r'-o "C:\Users\joju\SkyDrive\pipeline\qscripts\qscripts_jj2\qscripts\packages\qshot\qshot_2_1\qshot\gui\ui\qrc.py" '
##	          r'"C:\Users\joju\SkyDrive\pipeline\qscripts\qscripts_jj2\qscripts\packages\qshot\qshot_2_1\qshot\gui\ui\qrc.qrc"')


def doIt(ui, py):
	parentdir = os.path.dirname(os.path.dirname(os.path.dirname(__file__))).replace('\\','/')
	icondir = parentdir + '/icons/'
	icondir = icondir.replace('\\','/')
	icondir = icondir.replace('qshot-dev','qshot')
	command = ('c:\python27\python.exe "%s" "%s" --execute --debug --indent 0 --output "%s"' % (PYUIC, ui, py))
	print command
	os.system(command)

	script = open(py, 'r').read()
	script = script.split('\nclass ')
	script = '''
from qshot import ROOT_PACKAGE
from qshot.qt import QtCore, QtGui
def tr(x, text, *xxx):
	return text
_translate = tr
utf8 = unicode
utf = unicode
_fromUtf8 = unicode

class ''' + script[1]

	code = []
	for line in script.split('\n'):
		if ' = ' in line:
			code.append('\n'+line)

		elif line=='from PyQt4 import QtWebKit':
			code.append('from qshot.qt import QtWebKit')

		elif 'setupUi(self' in line:
			code.append("""
	def __getitem__(self, key):
		return self.__dict__[key]\n\n"""+line)

		elif not any([x in line for x in \
	               ('self.vboxlayout', 'self.placeHolderView', 'MainWindow.resize',
	                #'self.label', 'self.xml_lineEdit'
	                )]):
			# 2014
			if 'IndianHeadTestPattern16x9' in line:
				line = '\t\ticon.addPixmap(QtGui.QPixmap("S:/pipeline/qshot_storage/placeholders/IndianHeadTestPattern16x9.png"))'

			if line=='import gui_rc':
				line = 'import qshot.ui.icons_gui.gui_qrc'
			elif 'gui/resources' in line:
				a,b = line.split('_fromUtf8(')
				b = b.split('resources/')[1]
				#b = b.split(')), QtGui.QIcon.Normal')[0]
				#line = ''\t\ticon2.addPixmap(QtGui.QPixmap('
				line = '{a}("{icondir}{b}'.format(**locals())

			#if any([x in line for x in ('/qshot/project/project_type/', '/qshot/project/technique/',
			#                            '/qshot/project/status/', 'qshot/icons/shotgun')]):
			if '"../../../../../../qshot' in line:
				line = line.replace('../../../../../../', 'C:/qvisten_pipeline/')

			else:
				line = line.replace('import qrc_rc', 'import qshot.ui.icons.qrc')
			if 'icons' in line:
				line = line.replace('"../qshot/', 'ROOT_PACKAGE+"/')
				line = line.replace('"../../qshot/', 'ROOT_PACKAGE+"/')
				line = line.replace('"../../../qshot/', 'ROOT_PACKAGE+"/')
				line = line.replace('"../../../../qshot/', 'ROOT_PACKAGE+"/')
				line = line.replace('"../../../icons/', 'ROOT_PACKAGE+"/icons')
				line = line.replace('"../../../../icons', 'ROOT_PACKAGE+"/icons')
			code.append(line)
	code = '\n'.join(code)

	FILE = open(py, 'w')
	FILE.write(code)
	FILE.close()