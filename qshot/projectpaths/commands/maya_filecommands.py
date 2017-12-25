import qshot
from qshot.qt import QtGui,QtCore,Qt
import qshot.qt.qthelpers as qth
import qshot.icons2 as qicons
from qshot import Path


##import subprocess
##cmd = r'"C:\Users\jo\Desktop\maya2018_kutoppen_dev.bat" "N:\kutoppen\footage\q031.0\anim\q031.0_s022_s042_anim.ma"'
##print cmd
##subprocess.Popen(cmd, shell=False)
##print 123093


def launch_mayafile(filepath):
	startfile = 'C:\Program Files\Autodesk\Maya2018\bin\maya.exe'
	if 'kutoppen' in filepath.lower():
		startfile = r'N:\kutoppen\maya2018_kutoppen_qload_beta.bat'

	command = '"%s" "%s"' %  (startfile, filepath)
	import subprocess
	subprocess.Popen(command)


class MayaShotActions(QtCore.QObject):
	"""
	Todo: This should be a submenu that only gets called omnce it's made
	visible, not when showing main context menu. Deal with later.
	"""
	signal_command = QtCore.pyqtSignal(str, object)

	def __init__(self, parent, lazy=False):
		super(MayaShotActions, self).__init__(parent)
		self.menu = parent
		self.DICT = self.__dict__

	def build(self):
		print 'MAYACOCKSUCKER'
		booger = qth.makeAction(self.menu, 'Open Anim Scene')
		booger = qth.makeAction(self.menu, 'Open Light Scene')
		booger = qth.makeAction(self.menu, 'This is too much hassle')

	def refresh(self, shot):
		self._shot = shot



def buildMayaMenu(parentMenu, shot, subMenu=False, stopMotion=False):
	if subMenu:
		mayaMenu = QtGui.QMenu(parentMenu)
		mayaMenu.setTitle('Maya')
		mayaMenu.setIcon(qicons.logos.maya.QIcon)
		parentMenu.addMenu(mayaMenu)
	else:
		mayaMenu = parent
	mayaMenu._mayaActions = MayaShotActions(mayaMenu, 'Shot')
	mayaMenu._mayaActions.refresh(shot)
	mayaMenu._mayaActions.build()
	return mayaMenu


# Trash from shot_menu
"""
####
####	def setup_maya_actions(self):
####		self.__debug('')
####		scene_name = self.first.sourcedata['scene'] + '.ma'
####		anim_dir = self.projectpaths.get('animdir')# / scene_name
####
####		if 'maya' not in sys.executable:
####			folders_submenu = QtGui.QMenu(self)
####			folders_submenu.setTitle('Maya')
####			folders_submenu.setIcon(qicons2.maya_logo.getQIcon())
####			self.addAction(folders_submenu.menuAction())
####		else:
####			self.addSeparator()
####			folders_submenu = self
####
####		scenes = {}
####
####		for step in ('anim', 'light'):
####			scene_name = scene_name.replace('anim', step)
####			scene_path = anim_dir / scene_name.replace('anim', step)
####			scenes[step] = scene_path, scene_name, scene_path.exists()
####
####		# load actions inside maya
####		if 'maya' in sys.executable:
####			for step in ('anim', 'light'):
####				scene_path, scene_name, exists = scenes[step]
####				if scene_name and self.single:
####					#if 'maya' in sys.executable:
####					makeAction(folders_submenu, 'Load %s' % scene_name,
####						        lambda x, p=scene_path: self.open_maya_scene(p, True),
####						        qicons2.filetypes.ma, enabled=exists)
####			self.addSeparator()
####
####		# open in new maya
####		in_new_maya = ''#(' in new Maya', '')[sys.executable=='maya']
####		for step in ('anim', 'light'):
####			scene_path, scene_name, exists = scenes[step]
####			makeAction(folders_submenu, 'Open %s%s' % (scene_name, in_new_maya),
####		                lambda x, p=scene_path: self.open_maya_scene(p, False),
####		                qicons2.maya_logo, enabled=exists)
####
####
####	def setup_nuke_actions(self):
####		self.__debug('')
####		folders_submenu = QtGui.QMenu(self)
####		folders_submenu.setTitle('Nuke')
####		folders_submenu.setIcon(qicons2.apps.nuke.getQIcon())
####		self.addAction(folders_submenu.menuAction())
####
####		makeAction(folders_submenu, 'Open Nuke file (v001)', None, qicons2.apps.nuke, enabled=False)
####		makeAction(folders_submenu, 'Open Shot in Template', None, qicons2.apps.nuke, enabled=False)
####		folders_submenu.addSeparator()
####		makeAction(folders_submenu, 'Create Nuke File', None, qicons2.apps.nuke, enabled=False)
####		folders_submenu.addSeparator()
####		makeAction(folders_submenu, 'Submit Comp v001', None, qicons2.apps.qube, enabled=False)
####		makeAction(folders_submenu, 'Submit Slap', None, qicons2.apps.qube, enabled=False)
##
##
##	def open_maya_scene(self, scenefile, this_maya):
##		self.__debug('')
##		if this_maya:
##			import pymel.all as p
##			try:
##				p.mel.svnSave()
##			except:
##				p.mel.eval('file -save')
##			p.openFile(unicode(scenefile), f=True)
##		else:
##			cmd = r'"C:\Program Files\Autodesk\Maya2012\bin\maya.exe" "%s"' % scenefile
##			print scenefile
##			from qshot.lib.qpath import Path
##			import subprocess
####			prinxt 'start subprocess'
####			#process = subprocess.Popen(cmd)
####			prinxt 'leave subprocess'
####			prinxt process.communicate()
####			prinxt 'subprocess done'
##			Path().tempfile(suffix='.bat').write(cmd).startfile()

"""