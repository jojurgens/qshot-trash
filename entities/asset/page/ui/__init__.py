import os, imp
"""
from qshot.qt import QtCore, QtGui
def tr(x, text, *xxx):
	return text
utf8 = unicode
utf = unicode
"""
parentdir = os.path.dirname(os.path.dirname(__file__)).replace('\\','/')
icondir = parentdir.split('packages/')[0]+'packages/gui/resources/'
icondir = icondir.replace('\\','/')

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

		script = open(py, 'r').read()
		script = script.split('\nclass ')
		script = '''
from qshot.qt import QtCore, QtGui, QtWebKit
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

			elif 'from PyQt4 import QtWebKit' in line:
				continue

			elif 'def retranslateUi(self, Form):' in line\
			     and 'asset_details_tab' in ui:
				code.append(line)
				code.append("""
		self.webView.settings().setAttribute(QtWebKit.QWebSettings.PluginsEnabled, True)
		self.webView.page().mainFrame().setScrollBarPolicy(QtCore.Qt.Vertical, QtCore.Qt.ScrollBarAlwaysOff)
		self.webView.page().mainFrame().setScrollBarPolicy(QtCore.Qt.Horizontal, QtCore.Qt.ScrollBarAlwaysOff)
		self.webView.setMinimumSize(QtCore.QSize(615, 400))\n\n""")

			elif not any([x in line for x in \
				       ('self.vboxlayout', 'self.placeHolderView', 'MainWindow.resize',
				        #'self.label', 'self.xml_lineEdit'
				        )]):

				#line = line.replace('../S:/pipeline/qScripts/qScripts_jj/qscripts/packages/', '../../../../')
				line = line.replace('../../../../../../../../gui/resources/', icondir)
				line = line.replace('../../../../../../../gui/resources/', icondir)
				line = line.replace('../../../../../../gui/resources/', icondir)
				line = line.replace('../../../../../gui/resources/', icondir)
				line = line.replace('../../../../gui/resources/', icondir)
				line = line.replace('../../../gui/resources/', icondir)
##				for x in (
##				    '
##				if '../icons/' in line:
##					line =
				code.append(line)
		code = '\n'.join(code)

##		code = code.replace('../../qgrid/','../qgrid/')
##		code = code.replace('../S:/pipeline/qScripts/qScripts_jj2/qscripts/packages/', '../../../')
##
##		code = code.replace('../../../../gui/resources', ICONS)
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