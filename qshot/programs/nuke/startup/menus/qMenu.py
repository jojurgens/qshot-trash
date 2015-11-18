# IF YOU EDIT THIS FILE, MAKE SURE YOU USE ONE TAB (not spaces) BEFORE EACH LINE


import os, sys
if 'nuke' in sys.executable.lower():
	import nuke
else:
	nuke = None # probably debugging outside Nuke
import qube_menu

_iconpath = r"S:/pipeline/qscripts/qScripts_beta/qscripts/packages/gui/resources/icons/qvisten/qvisten%s.png"
_version = 'release'
_icon = {'release': 'Green', 'beta': 'Yellow', 'alpha': 'Red'}
if 'beta' in __file__:
	_version = 'beta'
elif 'jj' in __file__:
	_version = 'alpha'


def qMenu():

	menubar = nuke.menu("Nuke");
	m = menubar.addMenu("&qMenu")

	m.addCommand('Knutsen qRead',
		         ('import menus.qMenu; menus.qMenu.load_qread()'),
		         icon = _iconpath % _icon[_version])
	m.addSeparator()

	m.addCommand('Reveal in Explorer',
		         ('import util.revealInExplorer as evensLittleHelper;'
		          'evensLittleHelper.revealInExplorer()'),"alt+r")

	m.addCommand('Play in Rv',
		         ('import menus.qMenu; menus.qMenu.play_selected_in_rv()'),"alt+f")
	m.addCommand('Play Proxy in Rv',
		         ('import menus.qMenu; menus.qMenu.play_selected_in_rv()'),"alt+f")
	m.addSeparator()

	m.addCommand('Make Dpx Proxy (all)',
		         ('import util.make_proxy as make_proxy;'
	              'reload(make_proxy);'
		          'make_proxy.make_proxy(False)'))
	m.addCommand('Make Dpx Proxy (selected)',
		         ('import util.make_proxy as make_proxy;'
	              'reload(make_proxy);'
		          'make_proxy.make_proxy(True)'))

	m.addSeparator()

	m.addCommand('PaintStroke to Next Frame',
		         ('import util.paintOnNextFrame as evensPaint;'
		          'evensPaint.paintOnNextFrame(1)'),"Ctrl+Alt+Right")
	m.addCommand('PaintStroke to Prev Frame',
		         ('import util.paintOnNextFrame as evensPaint;'
		          'evensPaint.paintOnNextFrame(-1)'),"Ctrl+Alt+Left")


	qscripts_version(m)

def load_qread():
	import qshot.programs.nuke.gui.load_shot as qload
	reload(qload)
	qload.QreadGui()

def play_selected_in_rv(proxy=False):
	try:
		footage = nuke.selectedNode()['file'].value()
		import subprocess
		subprocess.Popen(r'C:\qvisten_pipeline\programfiles\rv\bin\rv.exe "%s"'%footage)
	except:
		nuke.message('Please select a read or write node')

def qscripts_version(m):
	def current(version, project):
		if version in __file__:
			if project=='solan' and 'pelle2' not in __file__ and 'nuke2' not in __file__:
				return ' (active)'
			elif project in __file__:
				return ' (active)'
			elif version in __file__:
				return ' (active)'
		return ''


	m.addSeparator()
	pymenu = m.addMenu('Set Python Scripts Version')
##		pymenu.addCommand('Release Pelle', "menus.qMenu.setenv('S:/pipeline/qscripts/qScripts_current/qscripts/apps/nuke_pelle2')")
##		pymenu.addCommand('Release Solan', "menus.qMenu.setenv('S:/pipeline/qscripts/qScripts_current/qscripts/apps/nuke')")
##		pymenu.addSeparator()

	pymenu.addCommand('Release' + current('current', ''),
		              "menus.qMenu.setenv('S:/pipeline/qscripts/qScripts_current/qscripts/apps/nuke')",
		              icon = _iconpath % _icon['release'])
	pymenu.addCommand('Beta' + current('beta', ''),
		              "menus.qMenu.setenv('S:/pipeline/qscripts/qScripts_beta/qscripts/apps/nuke')",
		              icon = _iconpath % _icon['beta'])
	pymenu.addCommand('Alha' + current('jj2', ''),
		              "menus.qMenu.setenv('S:/pipeline/qscripts/qScripts_jj2/qscripts/apps/nuke')",
		              icon = _iconpath % _icon['alpha'])

##	pymenu.addCommand('Release Pelle' + current('current', 'pelle2'),
##		              "menus.qMenu.setenv('S:/pipeline/qscripts/qScripts_current/qscripts/apps/nuke_pelle2')",
##		              icon = _iconpath % _icon['release'])
##	pymenu.addCommand('Release Solan' + current('current', 'solan'),
##		              "menus.qMenu.setenv('S:/pipeline/qscripts/qScripts_current/qscripts/apps/nuke')",
##		              icon = _iconpath % _icon['release'])
##
##	if os.getenv('USERNAME')=='jo':
##		pymenu.addCommand('Release Nuke2' + current('current', 'nuke2'),
##				          "menus.qMenu.setenv('S:/pipeline/qscripts/qScripts_current/qscripts/apps/nuke2')",
##				          icon = _iconpath % _icon['release'])
##
##
##	pymenu.addSeparator()
##
##	pymenu.addCommand('Beta Pelle' + current('beta', 'pelle2'),
##		              "menus.qMenu.setenv('S:/pipeline/qscripts/qScripts_beta/qscripts/apps/nuke_pelle2')",
##		              icon = _iconpath % _icon['beta'])
##	pymenu.addCommand('Beta Solan' + current('beta', 'solan'),
##		              "menus.qMenu.setenv('S:/pipeline/qscripts/qScripts_beta/qscripts/apps/nuke')",
##		              icon = _iconpath % _icon['beta'])
##
##	if os.getenv('USERNAME')=='jo':
##		pymenu.addCommand('Beta Nuke2' + current('beta', 'nuke2'),
##				          "menus.qMenu.setenv('S:/pipeline/qscripts/qScripts_beta/qscripts/apps/nuke2')",
##				          icon = _iconpath % _icon['beta'])
##
##	if os.getenv('USERNAME')=='jo':
##		pymenu.addSeparator()
##
##		pymenu.addCommand('Alpha Pelle' + current('qScripts_jj', 'pelle2'),
##				          "menus.qMenu.setenv('S:/pipeline/qscripts/qScripts_jj2/qscripts/apps/nuke_pelle2')",
##				          icon = _iconpath % _icon['alpha'])
##		pymenu.addCommand('Alpha Solan' + current('qScripts_jj', 'solan'),
##				          "menus.qMenu.setenv('S:/pipeline/qscripts/qScripts_jj2/qscripts/apps/nuke')",
##				          icon = _iconpath % _icon['alpha'])
##		pymenu.addCommand('Alpha Nuke2' + current('qScripts_jj', 'solan'),
##				          "menus.qMenu.setenv('S:/pipeline/qscripts/qScripts_jj2/qscripts/apps/nuke2')",
##				          icon = _iconpath % _icon['alpha'])


def qGizmos():
	menubar = nuke.menu("Nuke");
	m = menubar.addMenu("&qGizmos")

	m.addCommand("ChromAbb", "nuke.createNode('ChromAbb.gizmo')", icon='ChromAbb.png')
	m.addCommand("GrowMatteEdge2", "nuke.createNode('GrowMatteEdge2.gizmo')")
	m.addCommand("KronosFrameMaker", "nuke.createNode('KronosFrameMaker.gizmo')")
	m.addCommand("HueMix", "nuke.createNode('hueMix.gizmo')")
	m.addCommand("Q_MultiPass", "nuke.createNode('Q_MultiPass.gizmo')")
	m.addCommand('Q_Slate', 'nuke.createNode("Q_Slate")', icon='Q_Slate.png')
	m.addCommand("Q_ToneMapper", "nuke.createNode('Q_ToneMapper.gizmo')")
	m.addCommand('V_CompareView','nuke.createNode("V_CompareView")', icon='V_CompareView.png')
	m.addCommand('V_ColorTracker','nuke.createNode("V_ColorTracker")', icon='V_ColorTracker.png')
	m.addCommand('V_CheckMatte','nuke.createNode("V_CheckMatte")', icon='V_CheckMatte.png')
	m.addCommand('DespillMadness','nuke.createNode("DespillMadness")')



def setenv(pth):
	os.system('setx NUKE_PATH "%s"' % pth)
	print 'os.system(\'setx NUKE_PATH "%s"\')' % pth
	print 'Restart Nuke'
	nuke.message("Scripts Path set to '%s'.\nPlease restart Nuke" % pth)