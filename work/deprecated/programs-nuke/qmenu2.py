"""Adds commands to existing qmenu"""
import nuke
import qshot
from qshot.qsix import reload
qshot.RAISE_HELL('qshot.puke deprecated!')

def qmenu(menu=None):
	if not menu:
		menubar = nuke.menu('Nuke')
		menu = menubar.addMenu('&QMenu')

	menu.addSeparator()
	menu.addCommand('Qshot 3 beta wohoo!')
	menu.addCommand('Load Hakke Takes...',
		            'import qmenu2; qmenu2.load_shot()')

_SHOT_INPUT_TEXT = {'shot':'q000.0_s000.0'}

def load_shot(*x):
	from qshot.qt import QtGui,QtCore,Qt
	parent = QtGui.QApplication.activeWindow()

	template = [n for n in nuke.allNodes('BackdropNode') if n.name()=='qshot_template']
	if not template:
		template = nuke.allNodes('qshot_template.gizmo') or nuke.allNodes('qshot_template')
	if not template:
		QtGui.QMessageBox.information(parent, 'Nope, sorry',
		                              "Please load a Hakkebakke template or comp",
		                              QtGui.QMessageBox.Ok)
		return

	shotname, ok = QtGui.QInputDialog.getText(None, "Load Hakke Takes",
		                                  "Enter shotname:",
		                                  QtGui.QLineEdit.Normal,
		                                  _SHOT_INPUT_TEXT['shot'])

	if ok:
		if len(shotname)!=13:
			QtGui.QMessageBox.information(parent, 'Huh?',
						                  "You sure that's a shot name?",
						                  QtGui.QMessageBox.Ok)

		import qshot.sm.nuke.load_takes_comp as load
		reload(load) # ok
		import qshot.api as api
		#shot = api.find_one('Shot', projectname='hakkebakke', code=shot)
		load.main('hakkebakke', shotname, force=True)
	_SHOT_INPUT_TEXT['shot'] = shotname
