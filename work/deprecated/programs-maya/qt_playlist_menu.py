import sys, os
from random import randint
from qshot.qt import QtCore, QtGui
try:
	import pymel.all as p
	import qshot.programs.maya.commands as qcmd
	import qshot.programs.maya.hud as hud
except:
	#import qshot.programs.maya._fake_pymel.pymel.all as p
	class MayaPlaceHolder(object):
		def setTimelineHandles(self, *args, **kwargs):
			pass
		def setPreferredCameraPanel(self, *args, **kwargs):
			pass
		def setAspectRatio(self, *args, **kwargs):
			pass
		def setClipTransparency(self, *args, **kwargs):
			pass
		def setImagePlaneCache(self, *args, **kwargs):
			pass
		def clearImagePlaneCache(self, *args, **kwargs):
			pass
		def fixAudioBug(self, *args, **kwargs):
			pass
		def clearImagePlaneCache(self, *args, **kwargs):
			pass
		def sourceMel(self, *args, **kwargs):
			pass
		pass
	qcmd = MayaPlaceHolder()
	hud = MayaPlaceHolder()


import qshot.icons2 as qicons


class MayaCommandsMenu(QtGui.QMenu):
	changed = QtCore.pyqtSignal(str)

	def __init__(self, parent, app_id=None, all_items=True):
		assert parent is not None
		QtGui.QMenu.__init__(self, parent)
		self._app_id = app_id
		self.parent = parent
		self.setTearOffEnabled(True)

		if all_items:
			self.all_items()


	def all_items(self):
		self.cmd_submit_playblast()
		self.cmd_playblast_cleanup()
		self.addSeparator()

		self.cmd_show_playlist()
		self.cmd_show_playlist_editor()
		self.addSeparator()

		self.cmd_publish_shotlist()
		self.addSeparator()

		self.cmd_set_shot_handles()
		self.addSeparator()

		submenu = self.add_submenu('Cameras')


		#submenu = self.addSubMenu('Camera Sequencer')
		self.camera_menu(submenu)

		# ----------------------------------------------------------------------

		submenu = self.add_submenu('Image Planes')

		self.imageplane_menu(submenu)

		self.addSeparator()
		self.cmd_fix_audio_bug()
		self.addSeparator()
		self.cmd_reload_scripts()

	def camera_menu(self, parent):
		self.cmd_camera__set_prefrd_panel(parent)
		self.cmd_camera__fix_cameras(parent)
		self.cmd_camera__set_overscan(parent)
		self.cmd_camera__set_aspect_ratio(parent)

	def imageplane_menu(self, parent):
		self.cmd_set_implane_transparency(parent)
		self.cmd_set_implane_cache(parent)
		self.cmd_clear_implane_cache(parent)
		self.cmd_delete_imageplanes(parent)

	def cmd_submit_playblast(self):
			make_action(self, "Submit PlayBlast...", self.playblast)

	def cmd_playblast_cleanup(self):
			make_action(self, "Playblast Cleanup", self.playblast_cleanup)

	def cmd_show_playlist(self):
			make_action(self, "Show PlayList Window...",
				        lambda x: self.show_playlist_window(True))

	def cmd_show_playlist_editor(self):
		make_action(self, "Show PlayList Editor...",
	                lambda x: self.show_playlist_window(False))

	def cmd_publish_shotlist(self):
		make_action(self, "Publish ShotList",
	                self.shotlist_publish,
	                tooltip = 'Save shotlist to text file. Used for Rv playback.')

	def cmd_set_shot_handles(self):
		checked = 'maya' in sys.executable and p.optionVar.get('qPlayer_timelineHandles', False) or False
		make_action(self, "Set Shot Range with Handles",
	                #lambda state: qcmd.setTimelineHandles(state=state),
	                lambda x: self.setPreferenceWindow(\
	                                     label = 'Handle Length', \
	                                     optionVarName = 'qPlayer_timelineHandleSize',
	                                     dataType = 'int',
	                                     default = 2,
	                                     callback = qcmd.setTimelineHandles),
	                checkable = True,
	                checked = checked,
	                tooltip = ("Set the timeline to the selected shot's range "
	                           "plus x number of frames before and after"))

	def cmd_camera__set_prefrd_panel(self, submenu):
		make_action(submenu, "Set Preferred Camera Panel",
	                lambda x: qcmd.setPreferredCameraPanel(),
	                tooltip = 'qcmd.setPreferredCameraPanel.__doc__')

	def cmd_camera__fix_cameras(self, submenu):
		make_action(submenu, "Fix Cameras",
	                self.setupCameras,
	                tooltip = ('Sets overScan, filmGate, safeAction on each shot camera.'
	                           'Also locks Horizontal/Vertical Fit on cameras with aspect ratio 1.5'))

	def cmd_camera__set_overscan(self, submenu):
			make_action(submenu, "Set Overscan", self.setOverscan)

	def cmd_camera__set_aspect_ratio(self, submenu):
		make_action(submenu, "Set Aspect Ratio (1.777)",
	                  lambda x: qcmd.setAspectRatio())

	def cmd_set_implane_transparency(self, submenu):
		make_action(submenu, "Set Image Plane Transparency...",
	                lambda x: self.setPreferenceWindow(\
	                                label = 'Image Plane Transparency', \
	                                optionVarName = 'qPlayer_clipTransparency',\
	                                dataType = 'float',\
	                                default = 0.9,\
	                                callback = qcmd.setClipTransparency))

	def cmd_set_implane_cache(self, submenu):
		make_action(submenu, "Set ImagePlane Cache",
	                lambda x: qcmd.setImagePlaneCache(),
	                tooltip = qcmd.setImagePlaneCache.__doc__)

	def cmd_clear_implane_cache(self, submenu):
		make_action(submenu, "Clear ImagePlane Cache",
	                lambda x: qcmd.clearImagePlaneCache(),
	                tooltip = qcmd.setImagePlaneCache.__doc__)

	def cmd_delete_imageplanes(self, submenu):
		make_action(submenu, "Delete ImagePlanes",
	                self.deleteImagePlanes)

	def cmd_reload_scripts(self):
		make_action(self, "Reload qPlayer scripts",
	                lambda x: qcmd.sourceMel(True))

	def cmd_fix_audio_bug(self):
			make_action(self, "Fix Audio Bug", self.fixAudioBug)



	def playblast(self, *x):
		import playblast_gui as plb
		reload(plb)
		plb.PlayblastGui()

	def playblast_cleanup(self, *x):
		import playblast
		playblast.blastRestore()

	def show_playlist_window(self, junior):
		if not p.mel.exists('qPlaylistWindow'):
			here = os.path.dirname(__file__).replace('\\','/')
			p.mel.source(here + '/shotPlaylistPanel.mel')
		p.mel.qPlaylistWindow(junior)

	def shotlist_publish(self, *x):
		import qshot.publish.publish3 as pub
		reload(pub)
		pub.MayaPublish() # NEW

	def shotlist_submit_shotgun(self, *x):
		import qshot.publish.publish3 as pub
		reload(pub)
		pub.shotgun_submit()

	def fixAudioBug(self, *x):
		sequenceManager = p.ls(type='sequenceManager')
		if sequenceManager:
			sequenceManager[0].enabled.set(False)

	def deleteImagePlanes(self, *x):
		planes = p.ls(type='imagePlane')
		p.delete(planes)
		print 'Deleted %i imagePlanes' % len(planes)

	def setupCameras(self, *x):
		import qshot.programs.maya.scene.sceneState as sceneState
		reload(sceneState)
		sceneState.setupCameras()

	def setOverscan(self, *x):
		overscan = 1.2
		gugge = 'valueWin%i' % randint(1, 9999)
		def doIt(*x):
			value = p.floatField(gugge, q=1, v=1)

			import qshot.programs.maya.scene.sceneState as sceneState
			reload(sceneState)
			for cam in sceneState.getShotCameras():
				cam.overscan.set(value)

		with p.window(title='overscan', toolbox=True) as window:
			with p.rowLayout(nc=2):
				p.floatField(gugge, v=overscan)
				p.button(l='OK', c=doIt)

	def add_submenu(self, label):
		submenu = QtGui.QMenu(self)
		submenu.setTitle(label)
		submenu.setTearOffEnabled(True)
		self.addAction(submenu.menuAction())
		return submenu

	def setPreferenceWindow(self, label, optionVarName, dataType, default, callback):
		window = None
		def do(x):
			if dataType=='float':
				value = p.floatField(gugge, q=1, v=1)
			if dataType=='int':
				value = p.intField(gugge, q=1, v=1)
			callback(value)
			p.deleteUI(window)

		with p.window() as window:
			with p.rowLayout(nc=3):
				p.text('  %s  '%label)
				if dataType=='float':
					gugge = p.floatField(v=p.optionVar.get(optionVarName, default))
				if dataType=='int':
					gugge = p.intField(v=p.optionVar.get(optionVarName, default))

				p.button(l='OK', c=do)

def make_action(parent, label, callback=None, icon='', tooltip='', enabled=True,
                checkable=False, checked=False):
	action = QtGui.QAction(parent)

	action.setText(label)

	if callback:
		action.triggered.connect(callback)

	if icon:
		qicon = QtGui.QIcon()
		qicon.addPixmap(QtGui.QPixmap(icon), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		action.setIcon(qicon)

	if tooltip:
		action.setToolTip(tooltip)
		action.setStatusTip(tooltip)

	if not enabled:
		action.setDisabled(True)

	action.blockSignals(True)
	action.setCheckable(checkable)
	action.setChecked(checked)
	action.blockSignals(False)

	parent.addAction(action)
	return action


class MayaScenesMenu(QtGui.QMenu):

	def __init__(self, parent, app_id=None):
		QtGui.QMenu.__init__(self, parent)
		self._app_id = app_id
		self.parent = parent
		#self.setTearOffEnabled(True)

		self.shotdir = ''
		self.scenes = None
		self.dirty = False

	def showEvent(self, event):
		if self.dirty:
			self.clear()
			self.add_items()

	def add_items(self):
		try:
			scenes = self.shotdir.files('*.ma')
		except:
			make_action(self, 'Missing: '+self.shotdir, None, qicons.firebug)
			return

##		for scene in self.scenes:
##			if scene
##		scenes = [(scn, scn.exists()) for scn in self.scenes]

		scenes_sorted = {'anim':[],'light':[],'other':[]}
		for scene in scenes:
			scenename = os.path.basename(scene)
			if 'anim' in scenename:
				scenes_sorted['anim'].append(scene)
			elif 'light' in scenename:
				scenes_sorted['light'].append(scene)
			else:
				scenes_sorted['other'].append(scene)

		for typ in ('anim','light','other'):
			for scene in sorted(scenes_sorted[typ]):
				scenename = os.path.basename(scene)
				if 'maya' in sys.executable:
					make_action(self, scenename,
						        lambda x, scenepath=scene: self.open_scene(scenepath),
						        qicons.filetypes.ma)
				else:
					make_action(self, scenename,
						        lambda x, scenepath=scene: os.startfile(scenepath),
						        qicons.maya_logo)

			self.addSeparator()

##		for scene in scenes:
##			scenename = os.path.basename(scene)
##			make_action(self, 'Start '+scenename, None, qicons.maya_logo,
##			            enabled=scene.exists())

	def set_scenes(self, shotdir, scenes):
		#self.scenes = [sc, os.path.exists(sc) for  sc in scenes
		self.shotdir = shotdir
		self.scenes = [(self.shotdir / scene) for scene in scenes]
		self.dirty = True

	def open_scene(self, scenepath):
		p.mel.svnDoSave(0)
		filetype = ('mayaBinary','mayaAscii')['.ma' in scenepath]
		#p.mel.eval('pv_performAction "%s" "%s"' % (scenepath, filetype))
		p.mel.eval(('file -f -options "v=0"  -typ "%s" -o "%s";' % (filetype, scenepath) +\
		            'addRecentFile("%s", "%s")' % (scenepath, filetype)))


if __name__=='__main__':
	qapp = QtGui.QApplication([])
	butt = QtGui.QPushButton()
	menu = MayaCommandsMenu()
	butt.setMenu(menu)
	butt.show()
	qapp.exec_()