from __future__ import print_function
import os, sys

if __name__=='__main__':
	sys.path.append('../../')

from qshot import Path
from qshot.qt import QtGui, QtCore, QT_VERSION

def build(uidir, force=True):
	uidir = Path(uidir)
	if uidir.isfile():
		uidir = uidir.parent

	result = []
	for ui in uidir.files('*.ui'):
		py = ui.replace('.ui', '_ui.py')
		if py.exists() and py.newer(ui) and not force:
			result.append('Up to date: ' + py.name)
			continue
		doIt(str(ui), py)
		result.append('Generated:  ' + py.name)
	print('-' * 80)
	print('\n'.join(result))

def doIt(ui, py):
	parentdir = os.path.dirname(os.path.dirname(os.path.dirname(__file__))).replace('\\','/')
	icondir = parentdir + '/icons/'
	icondir = icondir.replace('\\','/')
	icondir = icondir.replace('qshot-dev','qshot').replace('QSHOT_DEPLOY-DEV','qshot')
	if QT_VERSION=='PyQt4':
		if os.path.exists('C:/Python27/Lib/site-packages/PyQt4/uic/pyuic.py'):
			command = ('c:\python27\python.exe "C:/Python27/Lib/site-packages/PyQt4/uic/pyuic.py"'
					   ' "%s" --execute --debug --indent 0 --output "%s"') % (ui, py)
		else:
			raise OSError('Could not find pyuic')
		print(command)
		os.system(command)
	else:
		import pyside2uic
		ui_file = open(ui, 'r')
		py_file = open(py, 'w')
		pyside2uic.compileUi(ui, py, execute=True, indent=0)
		ui_file.close()
		py_file.close()

	script = open(py, 'r').read()
	script = script.split('\nclass ')
	script = '''
from qshot.qsix import unicode
from qshot import PACKAGE_ROOT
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
					)]):
			# 2014
			if 'IndianHeadTestPattern16x9' in line:
				line = '\t\ticon.addPixmap(QtGui.QPixmap("S:/pipeline/qshot_storage2/placeholders/IndianHeadTestPattern16x9.png"))'

			if line=='import gui_rc':
				line = 'import qshot.gui.ui.icons_gui.gui_qrc'
			elif 'gui/resources' in line:
				a,b = line.split('_fromUtf8(')
				b = b.split('resources/')[1]
				line = '{a}("{icondir}{b}'.format(**locals())

			if '"../../../../../../qshot' in line:
				line = line.replace('../../../../../../', 'C:/qvisten_pipeline/')

			else:
				line = line.replace('import qrc_rc', 'import qshot.gui.ui.icons.qrc')
			if 'icons' in line:
				line = line.replace('"../qshot/', 'PACKAGE_ROOT+"/')
				line = line.replace('"../../qshot/', 'PACKAGE_ROOT+"/')
				line = line.replace('"../../../qshot/', 'PACKAGE_ROOT+"/')
				line = line.replace('"../../../../qshot/', 'PACKAGE_ROOT+"/')
				line = line.replace('"../../../icons/', 'PACKAGE_ROOT+"/icons')
				line = line.replace('"../../../../icons', 'PACKAGE_ROOT+"/icons')
				line = line.replace('qshot-dev', 'qshot')\
					       .replace('qshot-beta', 'qshot')\
					       .replace('QSHOT_DEPLOY-DEV','qshot')\
					       .replace('qshot/qshot/icons', 'qshot/icons')
			code.append(line)
	code = '\n'.join(code)

	FILE = open(py, 'w')
	FILE.write(code)
	FILE.close()

if __name__=='__main__':
	build(r'C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\entities\note\ui\note4.ui', True)