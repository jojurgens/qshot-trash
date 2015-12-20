import os
from qshot.qt import QtCore, QtGui
try:
	import pymel.all as p
	import qshot.programs.maya.commands as qcmd
	import qshot.programs.maya.sequencer_setup as seqsetup
	import qshot.programs.maya.hud as hud
except:
	import qshot.finalcut._dependencies._fake_pymel.pymel.all as p
	class MayaPlaceHolder(object):
		pass
	qcmd = MayaPlaceHolder()
	hud = MayaPlaceHolder()


##try:
##	import commands as qcmd
##	import hud
##except:
##	import qshot.programs.maya.commands as qcmd
##	import qshot.programs.maya.hud as hud
##
##reload(qcmd)
##reload(hud)

def refresh():
	pass

class qPlayerMenu(object): # junior = 1
	def __init__(self, parentLayout, junior=1, lazy=False):
		self.parentLayout = parentLayout
		self.junior = junior
		if not lazy:
			self.build()

	def build(self):
		if self.parentLayout is None:
			p.window()
		self.menuBarLayout = p.menuBarLayout()
		self.menu = p.menu('Options', tearOff=True)

##		p.menuItem(l = "Playblast All Shots 1.3", c = lambda x: qcmd.playblast(False))
##		p.menuItem(l = "Playblast Selected Shots", c = lambda x: qcmd.playblast(True))
		p.menuItem(l = "Submit Public PlayBlast...", c = self.playblast)
		p.menuItem(l = "Playblast Cleanup", c = self.playblast_cleanup)
		p.menuItem(d=1)
		item = p.menuItem(l = "Set Shot Range with Handles",
		                  cb = p.optionVar.get('qPlayer_timelineHandles', False),
			              ann = "Set the timeline to the selected shot's range plus x number of frames before and after",
			              c = lambda state: qcmd.setTimelineHandles(state=state))
		#p.menuItem(item, edit=True,
		#           c = lambda x:
		p.menuItem(optionBox=True,
			       c = lambda x: self.setPreferenceWindow(\
		                                 label = 'Handle Length', \
		                                 optionVarName = 'qPlayer_timelineHandleSize',
		                                 dataType = 'int',
		                                 default = 2,
		                                 callback = qcmd.setTimelineHandles))
		#  setPreferenceWindow(self, label, name, dataType, default, callback)
		p.menuItem(d=1)


		# ----------------------------------------------------------------------

		p.radioMenuItemCollection()
		import qshot.programs.maya.shotPlaylistPanel as shotPlaylistPanel
		p.menuItem(l = "Show Basic Gui",
			       c = lambda *x: shotPlaylistPanel.qPlaylistWindow(1),
		           rb=self.junior)
		p.menuItem(l = "Show Editor Gui",
			       c = lambda *x: shotPlaylistPanel.qPlaylistWindow(0),
		           rb=(not self.junior))
##		p.menuItem(l = "Show Basic Gui",
##			       c = lambda x: p.mel.qPlaylistWindow(1), rb=self.junior)
##
##		p.menuItem(l = "Show Editor Gui",
##			       c = lambda x: p.mel.qPlaylistWindow(0), rb=(not self.junior))

		p.menuItem(d=1)

		# ----------------------------------------------------------------------

		p.optionVar['qPlayer_huds'] = False
		p.optionVar['qPlayer_huds_all'] = False
		huds_main = p.optionVar.get('qPlayer_huds', False)
		huds_all  = p.optionVar.get('qPlayer_huds_all', False)

		p.radioMenuItemCollection()
		p.menuItem(l = "Show Main HUDs (buggy)",
			       c = lambda x: hud.showHideHuds(True, False),
			       rb = huds_main)
		p.menuItem(l = "Show Playblast HUDs (buggy)",
			       c = lambda x: hud.showHideHuds(False, True),
			       rb = huds_main)
		p.menuItem(l = "Hide HUDs",
			       c = lambda x: hud.showHideHuds(False, False),
			       rb = (not huds_main and not huds_all))
		p.menuItem(d=1)

		# ----------------------------------------------------------------------

		p.menuItem(l = "Set Preferred Camera Panel",
			       ann = qcmd.setPreferredCameraPanel.__doc__,
			       c = lambda x: qcmd.setPreferredCameraPanel())

		p.menuItem(l='Camera Tech', sm=True, to=True)

		p.menuItem(l = "Set Aspect Ratio (1.777)",
			       c = lambda x: qcmd.setAspectRatio(1.777777777),
		           ann = 'Set aspect ratio appropiate for 16:9 resolution')

		p.menuItem(l = "Set Aspect Ratio (1.85)",
			       c = lambda x: qcmd.setAspectRatio(1.85),
		           ann = 'Set aspect ratio appropiate for widescreen 1:1.85 resolution')

		p.menuItem(l = "Fix Cameras",
		           ann = ('Sets overScan, filmGate, safeAction on each shot camera.'
		                  'Also locks Horizontal/Vertical Fit on cameras with aspect ratio 1.5'),
			       c = self.setupCameras)

		p.menuItem(l = "Set Overscan",
			       c = self.setOverscan)
		p.setParent(self.menu, menu=True)


		p.menuItem(l='Image Planes', sm=True, to=True)

		item = p.menuItem(l = "Set Image Plane Transparency",
			              ann = seqsetup.setClipTransparency.__doc__,
			              c = lambda x: seqsetup.setClipTransparency())
		p.menuItem(optionBox=True,
			       c = lambda x: self.setPreferenceWindow(\
		                                 label = 'Image Plane Transparency', \
		                                 optionVarName = 'qPlayer_clipTransparency',
		                                 dataType = 'float',
		                                 default = 0.9,
		                                 callback = seqsetup.setClipTransparency))

		item = p.menuItem(l = "Set ImagePlane Cache",
			              ann = qcmd.setImagePlaneCache.__doc__,
			              c = lambda x: seqsetup.setImagePlaneCache())

		item = p.menuItem(l = "Clear ImagePlane Cache",
			              ann = qcmd.setImagePlaneCache.__doc__,
			              c = lambda x: seqsetup.clearImagePlaneCache())
		item = p.menuItem(l = "Delete Image Planes", c = self.deleteImagePlanes)

		p.setParent(self.menu, menu=True)
		p.menuItem(d=1)

##		# ----------------------------------------------------------------------
##
##		item = p.menuItem(l = "Publish ShotList",
##			              ann = 'Save shotlist to text file. Used for Rv playback.',
##			              c = self.shotlist_publish)
##		item = p.menuItem(l = "Submit ShotList to Shotgun",
##			              ann = 'Save shotlist to Shotgun',
##			              c = self.shotlist_submit_shotgun)
		p.menuItem(d=1)

		# ----------------------------------------------------------------------

##		item = p.menuItem(l = "Fix Pelle Audio Bug",
##		                  c = self.fixAudioBug,
##		                  ann = 'Try this if sound isn\'t playing')

		p.menuItem(d=1)
		item = p.menuItem(l = "Reload qPlayer scripts",
		                  c = lambda x: qcmd.sourceMel(True))


	def fixAudioBug(self, *x):
		sequenceManager = p.ls(type='sequenceManager')
		if sequenceManager:
			sequenceManager[0].enabled.set(False)

	def deleteImagePlanes(self, *x):
		planes = p.ls(type='imagePlane')
		p.delete(planes)
		print 'Deleted %i imagePlanes' % len(planes)

	def setupCameras(self, *x):
		import apps.maya.scene.sceneState as sceneState
		reload(sceneState)
		sceneState.setupCameras()

	def setOverscan(self, *x):
		overscan = 1.2
		from random import randint
		gugge = 'valueWin%i' % randint(1, 9999)
		def doIt(*x):
			value = p.floatField(gugge, q=1, v=1)

			import apps.maya.scene.sceneState as sceneState
			reload(sceneState)
			for cam in sceneState.getShotCameras():
				cam.overscan.set(value)

		with p.window(title='overscan', toolbox=True) as window:
			with p.rowLayout(nc=2):
				p.floatField(gugge, v=overscan)
				p.button(l='OK', c=doIt)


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

	def playblast(self, *x):
		import playblast_gui as plb
		reload(plb)
		plb.PlayblastGui()


	def playblast_cleanup(self, *x):
		import playblast
		playblast.blastRestore()

	def shotlist_publish(self, *x):
		import qshot.publish.publish3 as pub
		reload(pub)
		pub.MayaPublish() # NEW

	def shotlist_submit_shotgun(self, *x):
		import qshot.publish.publish3 as pub
		reload(pub)
		pub.shotgun_submit()


class MayaCommandsMenu(QtGui.QMenu, qPlayerMenu):
	changed = QtCore.pyqtSignal(str)
	#restore_defaults = QtCore.pyqtSignal()
	#changed_beta_settings = QtCore.pyqtSignal(str, bool)

	def __init__(self, parent, app_id=None):
		QtGui.QMenu.__init__(self, parent)
		self.setTearOffEnabled(True)
		self._app_id = app_id
		self.parent = parent



class MayaMenu(QtGui.QMenu, qPlayerMenu):

	def __init__(self, parent, tearOff=True, mel=False):
		super(MayaMenu, self).__init__(parent)
		self.mel=mel
		self.setTitle('Maya')
		self.setTearOffEnabled(True)
		self.actions = {}
		#self.build()

	def showEvent(self, event):
		self.clear()
		self.build()

##	def showEvent(self, event):
##		shots = p.sequenceManager(listShots=True)
##		for k, action in self.actions.items():
##			if k == 'Reload qPlayer scripts' or 'HUD' in k:
##				continue
##			if shots:
##				action.setEnabled(True)
##			else:
##				action.setDisabled(True)

	def menuItem(self, label='', command=None, d=False, annotation='', enabled=True,
	             checkable=False, checked=False, parent=None, **kwargs):
		label = label or kwargs.pop('l','')
		command = command or kwargs.pop('c','')
		tooltip = annotation or kwargs.pop('ann','')
		parent = parent or self
		#checkable = checkable or kwargs.pop('cb','')
		#checked =
		print 'menuItem', label
		if d:
			parent.addSeparator()
			return

		action = QtGui.QAction(self)
		self.actions[label] = action
		action.setText(label)

		if command:
			action.triggered.connect(command)

##		if icon:
##			qicon = QtGui.QIcon()
##			qicon.addPixmap(QtGui.QPixmap(icon), QtGui.QIcon.Normal, QtGui.QIcon.Off)
##			action.setIcon(qicon)
##
		if tooltip:
			action.setToolTip(tooltip)
			action.setStatusTip(tooltip)

		if not enabled:
			action.setDisabled(True)

		if checkable:
			action.setCheckable(True)
			if checked:
				action.setChecked(True)

		parent.addAction(action)
		return action


	def build(self):
		self.menuItem(l = "Submit PlayBlast...", c = self.playblast)
		self.menuItem(l = "Playblast Cleanup", c = self.playblast_cleanup)
		self.menuItem(d=1)
		self.setTimeLineHandles()
		self.menuItem(d=1)

		# ----------------------------------------------------------------------

		self.cameraSequencerMenu()
		self.hudMenu()
		self.menuItem(d=1)

		# ----------------------------------------------------------------------

##		item = self.menuItem(l = "Publish ShotList",
##			              ann = 'Save shotlist to text file. Used for Rv playback.',
##			              c = self.shotlist_publish)
##		item = self.menuItem(l = "Submit ShotList to Shotgun",
##			              ann = 'Save shotlist to Shotgun',
##			              c = self.shotlist_submit_shotgun)
		self.menuItem(d=1)

		# ----------------------------------------------------------------------

		item = self.menuItem(l = "Reload qPlayer scripts", c = lambda x: qcmd.sourceMel(True))

	def addSubMenu(self, label):
		submenu = QtGui.QMenu(self)
		submenu.setTitle(label)
		submenu.setTearOffEnabled(True)
		self.addAction(submenu.menuAction())
		return submenu

	def cameraSequencerMenu(self):
		submenu = self.addSubMenu('Camera Sequencer')
		self.menuItem(l = "Set Preferred Camera Panel",
	               ann = qcmd.setPreferredCameraPanel.__doc__,
	               c = lambda x: qcmd.setPreferredCameraPanel(),
	               parent = submenu)

		self.menuItem(l = "Set Aspect Ratio (1.777)",
	                  c = lambda x: qcmd.setAspectRatio(),
	                  parent = submenu)

		self.menuItem(d=1, parent=submenu)

		# ----------------------------------------------------------------------

		item = self.menuItem(l = "Set Image Plane Transparency...",
	                      ann = seqsetup.setClipTransparency.__doc__,
	                      c = lambda x: self.setPreferenceWindow(\
	                          label = 'Image Plane Transparency', \
	                          optionVarName = 'qPlayer_clipTransparency',
	                          dataType = 'float',
	                          default = 0.9,
	                          callback = seqsetup.setClipTransparency),
	                      parent=submenu)

		item = self.menuItem(l = "Set ImagePlane Cache",
	                      ann = seqsetup.setImagePlaneCache.__doc__,
	                      c = lambda x: seqsetup.setImagePlaneCache(),
	                      parent=submenu)

		item = self.menuItem(l = "Clear ImagePlane Cache",
	                      ann = seqsetup.setImagePlaneCache.__doc__,
	                      c = lambda x: seqsetup.clearImagePlaneCache(),
	                      parent=submenu)

		self.menuItem(d=1, parent=submenu)

		self.menuItem(l="Fix Audio Bug", c=self.fixAudioBug, parent=submenu)

	def hudMenu(self):

		p.optionVar['qPlayer_huds'] = False
		p.optionVar['qPlayer_huds_all'] = False
		huds_main = p.optionVar.get('qPlayer_huds', False)
		huds_all  = p.optionVar.get('qPlayer_huds_all', False)

		submenu = self.addSubMenu('Heads Up Display')

		self.showMainHuds = self.menuItem(l = "Show Main HUDs (buggy)",
	                                      c = lambda x: hud.showHideHuds(True, False),
	                                      rb = huds_main,
		                                  parent = submenu)
		self.menuItem(l = "Show Playblast HUDs (buggy)",
	               c = lambda x: hud.showHideHuds(False, True),
	               rb = huds_main,
		           parent = submenu)
		self.menuItem(l = "Hide HUDs",
	               c = lambda x: hud.showHideHuds(False, False),
	               rb = (not huds_main and not huds_all),
		           parent = submenu)

	def setTimeLineHandles(self):
		def onOff(action):
			currentSetting = p.optionVar.get('qPlayer_timelineHandles', False)
			enable = not currentSetting
			p.optionVar['qPlayer_timelineHandles'] = enable
			action.setChecked(enable)

			if enable or p.optionVar.get('qPlayer_timelineHandleSize', 0)<1:
				def setHandles(value):
					qcmd.setTimelineHandles(value)
					if value:
						action.setText("Set Shot Range with Handles (%s)..." % value)
					else:
						action.setText("Set Shot Range with Handles...")

				self.setPreferenceWindow(
				              label = 'Handle Length',
				              optionVarName = 'qPlayer_timelineHandleSize',
				              dataType = 'int',
				              default = 1,
				              callback = setHandles)
			else:
				action.setText("Set Shot Range with Handles...")

##			prinxt ("p.optionVar.get('qPlayer_timelineHandles', 0) #",
##			       'qPlayer_timelineHandles:', p.optionVar.get('qPlayer_timelineHandles', 0),
##			       '- qPlayer_timelineHandleSize:', p.optionVar.get('qPlayer_timelineHandleSize', 0))


		label = ''
		if p.optionVar.get('qPlayer_timelineHandles') and p.optionVar.get('qPlayer_timelineHandleSize'):
			label = "Set Shot Range with Handles (%s)..." % p.optionVar.get('qPlayer_timelineHandles', 0)
			enabled = True
		else:
			label = "Set Shot Range with Handles..."
			enabled = False

		action = self.menuItem(
		    l = label,
		    ann = "Set the timeline to the selected shot's range plus x number of frames before and after",
		    checkable = True,
		    checked = enabled)
		action.triggered.connect(lambda x, a=action: onOff(a))


if __name__=='__main__':
	with p.window() as win:
		self = qPlayerMenu(win)
		p.toQtObject(self.menu)