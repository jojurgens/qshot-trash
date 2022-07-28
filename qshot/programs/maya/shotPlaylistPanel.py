"""
Implementation of the shot playlist. The shot playlist is a customizable
editor for displaying and managing shot information.

The majority of this module has been auto-ported by PyMel from Autodesk's
default shotPlaylistPanel.mel script.

Copyright (C) 1997-2011 Autodesk, Inc., and/or its licensors.
All rights reserved.

The coded instructions, statements, computer programs, and/or related
material (collectively the "Data") in these files contain unpublished
information proprietary to Autodesk, Inc. ("Autodesk") and/or its licensors,
which is protected by U.S. and Canadian federal copyright law and by
international treaties.

The Data is provided for use exclusively by You. You have the right to use,
modify, and incorporate this Data into other products for purposes authorized
by the Autodesk software license agreement, without fee.
THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND. AUTODESK
DOES NOT MAKE AND HEREBY DISCLAIMS ANY EXPRESS OR IMPLIED WARRANTIES
INCLUDING, BUT NOT LIMITED TO, THE WARRANTIES OF NON-INFRINGEMENT,
MERCHANTABILITY OR FITNESS FOR A PARTICULAR PURPOSE, OR ARISING FROM A COURSE
OF DEALING, USAGE, OR TRADE PRACTICE. IN NO EVENT WILL AUTODESK AND/OR ITS
LICENSORS BE LIABLE FOR ANY LOST REVENUES, DATA, OR PROFITS, OR SPECIAL,
DIRECT, INDIRECT, OR CONSEQUENTIAL DAMAGES, EVEN IF AUTODESK AND/OR ITS
LICENSORS HAS BEEN ADVISED OF THE POSSIBILITY OR PROBABILITY OF SUCH DAMAGES.

Creation Date:  November 17, 2009

"""
from __future__ import print_function
from __future__ import division
from qshot.qsix import reload
from qshot.qsix import range2

def evalMel(code):
	return p.mel.eval(code)

import pymel.all as p
if not p.mel.exists("doImportSequencerScene"):
	p.mel.source("SequenceEdMenu")
uiRes = p.mel.uiRes

# Maintain the list of shots that existed when the widgets were created.
# This is used to find the widgets for a particular shot.
gShotPlaylistShots = []
gShotPlaylistShotWidgets = []
gPlayListJunior = True

import qshot.programs.maya.commands as qmc
import qshot.programs.maya.sequencer_setup as qmc2
import qshot.programs.maya.menus as qc_menus
import qshot.programs.maya.playlist as qplaylist
reload(qmc) # ok
reload(qc_menus) # ok
reload(qplaylist) # ok

qmc.refresh()
qc_menus.refresh()
qplaylist.refresh()

def getCameraChoicesForShots():
	"""
	Returns the list of all possible choices for cameras to be used
	by shots, including stereo cameras and cameraSets.
	"""
	allCameras = p.listCameras()
	if p.pluginInfo('stereoCamera', q=1, loaded=1):
		stereoRigs = p.ls(type = 'stereoRigTransform')
		allCameras += stereoRigs[:len(stereoRigs)]

	cameraSets = p.ls(type = 'cameraSet')
	allCameras += cameraSets[:len(cameraSets)]
	return allCameras

'''
// set some requred attrs on all shot nodes
python("shots = p.sequenceManager(listShots = True)\n"+
"if shots:\n"+
"    for s in shots:# s = shots[0]\n"+
"        if not 'version' in [a.split('.')[-1] for a in s.listAttr()]:\n"+
"            s.addAttr('version', at = 'long', k = True, dv = 1)");
'''

#
# If you change this, you must also change the one in
# initScriptedPanels.mel
#
#
#  Define the callbacks for the shotPlaylist panel.
if not p.scriptedPanelType('shotPlaylistPanel', exists=True):
	p.scriptedPanelType('shotPlaylistPanel', deleteCallback = "deleteShotPlaylistPanel",
		initCallback = "initShotPlaylistPanel",
		removeCallback = "removeShotPlaylistPanel",
		saveStateCallback = "saveStateShotPlaylistPanel",
		createCallback = "createShotPlaylistPanel",
		addCallback = "addShotPlaylistPanel")


def _shotPlaylistPanel():
	"""
	This procedure returns the name of the panel containing the
	shotPlaylist.  If there is no shotPlaylist in existence, the
	 behavior of this procedure is undefined.

	ASSUMPTION: This procedure assumes there is a maximum of one
	shotPlaylist open.
	"""
	shotPlaylistPanels = p.getPanel(scriptType = "shotPlaylistPanel")
	return shotPlaylistPanels[0]


#---------------------------------------------------------------------------
# Scripted panel support

def createShotPlaylistPanel(panel):
	"""
	Description:
	This procedure is called the first time the shotPlaylist is opened.
	This procedure creates the various UI entities that the shotPlaylist
	 will use, except for those UI entities which are controls.
	"""
	pass


def initShotPlaylistPanel(panel):
	"""
	This is called when the file changes to make sure that everything
	is up-to-date with the new file.
	"""
	rebuildShotPlaylist(panel)

def __build_gui(): pass


def addShotPlaylistPanel(panel):
	"""
	This procedure is called when the shotPlaylist is first opened.
	This procedure creates all of the UI for the shotPlaylist.
	"""
	createPlaylistMenus(panel)

	# Create any custom menus.
	keys = getPlaylistRowFormat()
	mainForm =  p.formLayout('mainForm')

	# Create the toolbar frame and toolbar.  The toolbar can be
	# customized by the user.
	toolbarFrame = p.frameLayout('toolbarFrame',
	                               visible = True,
	                               collapsable = True,
	                               labelVisible = False,
	                               collapse = False)
	toolbarForm = str(p.formLayout('toolbarForm'))

	createPlaylistToolbar(toolbarForm)
	p.setParent(mainForm)

	# Create a layout to contain the shot spreadsheet.
	shotLayoutForm = str(p.formLayout('shotLayout'))

	# Create the column headers.
	numCols = len(keys) // 2
	i = 0
	key = ""
	width = 0
	shotHeaders = p.rowColumnLayout('shotHeaders', numberOfColumns = numCols)
	# Set the column widths.
	for i in range2(0, numCols):
		width = int(keys[i * 2 + 1])
		p.rowColumnLayout(shotHeaders, columnWidth = ((i + 1), width), e=1)

	# Create the headers.
	for i in range2(0, numCols):
		key = keys[i * 2]
		width = int(keys[i * 2 + 1])
		if key=="SHOTNAME":
			p.text(width = width, align = "center", font = 'boldLabelFont',
			       label = (uiRes("m_shotPlaylistPanel.kShotName")))

		elif key=="START":
			p.text(width = width, align = "center", font = 'boldLabelFont',
			       label = (uiRes("m_shotPlaylistPanel.kStart")))

		elif key=="END":
			p.text(width = width, align = "center", font = 'boldLabelFont',
			       label = (uiRes("m_shotPlaylistPanel.kEnd")))

		elif key=="LEN":
			p.text(width = width, align = "center", font = 'boldLabelFont',
			       label = (uiRes("m_shotPlaylistPanel.kLen")))

		elif key=="SEQSTART":
			p.text(width = width, align = "center", font = 'boldLabelFont',
			       label = (uiRes("m_shotPlaylistPanel.kSeqStart")))

		elif key=="SEQEND":
			p.text(width = width, align = "center", font = 'boldLabelFont',
			       label = (uiRes("m_shotPlaylistPanel.kSeqEnd")))

		elif key=="SEQLEN":
			p.text(width = width, align = "center", font = 'boldLabelFont',
			       label = (uiRes("m_shotPlaylistPanel.kSeqLen")))

		elif key=="CAMERA":
			p.text(width = width, align = "center", font = 'boldLabelFont',
			       label = (uiRes("m_shotPlaylistPanel.kCamera")))

		elif key=="CLIP":
			p.text(width = width, align = "center", font = 'boldLabelFont',
			       label = (uiRes("m_shotPlaylistPanel.kClip")))

		elif key=="SEPARATOR":
			p.separator(hr = False, width = width)

		else:
			createPlaylistColumnHeader(key, shotHeaders)


	p.setParent('..') # from shotHeaders

	# Create a scroll layout to scroll the shot data.
	scrollLayout = str(p.scrollLayout('shotScrollArea', vst = 20, hst = 20))
	buildShotScrollArea(scrollLayout)
	p.setParent(shotLayoutForm) # from scrollLayout

	# Create a refresh button.
	refreshBtn = p.button(c = lambda *x: rebuildShotPlaylist(panel),
	                      label = (uiRes("m_shotPlaylistPanel.kShotRefreshBtn")),
	                      height = 30)
	p.formLayout(shotLayoutForm,
		edit = 1,
		attachNone = [(shotHeaders, "bottom"), (refreshBtn, "top")],
		attachControl = [(scrollLayout, "top", 0, shotHeaders), (scrollLayout, "bottom", 0, refreshBtn)],
		attachForm = [(shotHeaders, "left", 4), (shotHeaders, "right", 0), (shotHeaders, "top", 0), (scrollLayout, "left", 0), (scrollLayout, "right", 0), (refreshBtn, "left", 0), (refreshBtn, "right", 0), (refreshBtn, "bottom", 0)])
	p.setParent('..') # from shotLayoutForm

	# Create a form into which the user can put their own UI
	# and call the customizable procedure.
	customForm = str(p.formLayout('customForm'))
	createCustomPlaylistUI(customForm)
	p.setParent(mainForm)
	p.layout(mainForm, manage = False, e=1)
	numToolbarChildren = int(p.layout(toolbarFrame, q=1, numberOfChildren = 1))
	numCustomChildren = int(p.layout(customForm, q=1, numberOfChildren = 1))
	p.formLayout(mainForm,
		edit = 1, attachForm = [(shotLayoutForm, "left", 0), (shotLayoutForm, "right", 0), (shotLayoutForm, "top", 0), (shotLayoutForm, "bottom", 0)])

	if numToolbarChildren>0:
		p.formLayout(mainForm,
			edit = 1,
			attachNone = (toolbarFrame, "bottom"),
			attachControl = (shotLayoutForm, "top", 0, toolbarFrame),
			attachForm = [(toolbarFrame, "left", 0), (toolbarFrame, "right", 0), (toolbarFrame, "top", 0)])

	if numCustomChildren>0:
		p.formLayout(mainForm,
			edit = 1,
			attachNone = (customForm, "top"),
			attachControl = (shotLayoutForm, "bottom", 0, customForm),
			attachForm = [(customForm, "left", 0), (customForm, "right", 0), (customForm, "bottom", 0)])

	p.layout(mainForm, manage = True, e=1)
	p.setParent('..')
	# from mainForm


def removeShotPlaylistPanel(panel):
	"""
	This procedure is called when the shotPlaylist editor is being destroyed
	or reparented.
	"""
	pass


def saveStateShotPlaylistPanel(panel):
	"""
	  Return a string that when executed will set the panel's state.
	"""
	stateStr = ""
	return stateStr


def deleteShotPlaylistPanel(panel):
	"""
	Description:
	  Final deletion of the panel.  Clean up any resources that need to be
	  freed.
	"""
	pass

def shotPlaylistBuildCameraMenu(optionMenu):
	allCameras = getCameraChoicesForShots()
	i = 0
	for i in range2(0, len(allCameras)):
		p.menuItem(label = allCameras[i])


def rebuildShotPlaylist(panel):
	try:
		topControl = str(p.panel(panel, q=1, control = 1))
	except:
		qPlaylistWindow(junior=True)
		return
	if not p.control(topControl, exists = 1):
		return
		# If the passed panel's top control is the shotPlaylistPanel widget, use it.
		# Otherwise, look for the shotPlaylistPanel in the top control's children.

	panelControl = ""
	if topControl.startswith("shotPlaylistPanel"):
		panelControl = topControl
	else:
		c = ""
		children = p.layout(topControl, q=1, ca = 1)
		for c in children:
			if c.startswith("shotPlaylistPanel"):
				panelControl = topControl + "|" + str(c)
				break

	if panelControl !=  "":
		scrollArea = panelControl + "|mainForm|shotLayout|shotScrollArea"
		if p.control(scrollArea, exists = 1):
			shotRows = scrollArea + "|shotRows"
			if p.control(shotRows, exists = 1):
				p.deleteUI(shotRows)
				p.layout(scrollArea, manage = False, e=1)
				p.setParent(scrollArea)
				buildShotScrollArea(scrollArea)
				p.layout(scrollArea, manage = True, e=1)

# Standard callback procedures for Maya defined cells


def setShotName(shot, textField):
	p.shot(shot, shotName = p.textField(textField, q=1, text = 1), e=1)

def setShotStart(shot, floatField):
	p.shot(shot, e=1, st = p.floatField(floatField, q=1, value = 1))

def setShotEnd(shot, floatField):
	p.shot(shot, et = p.floatField(floatField, q=1, value = 1), e=1)

def setShotLen(shot, floatField):
	fieldDur = float(p.floatField(floatField, q=1, value = 1))
	# Lengthen or shorten the end frame by the amount
	# the duration value has changed.
	shotDur = float(p.shot(shot, q=1, sd = 1))
	delta = fieldDur - shotDur
	end = float(p.shot(shot, q=1, et = 1) + delta)
	p.shot(shot, et = end, e=1)

def setShotSequenceStart(shot, floatField):
	p.shot(shot, sst = p.floatField(floatField, q=1, value = 1), e=1)

def setShotSequenceEnd(shot, floatField):
	p.shot(shot, set = p.floatField(floatField, q=1, value = 1), e=1)

def setShotSequenceLen(shot, floatField):
	"""
	Lengthen or shorten the sequence end frame by the amount
	the duration value has changed.
	"""
	fieldDur = float(p.floatField(floatField, q=1, value = 1))
	shotDur = float(p.shot(shot, q=1, sqd = 1))
	delta = fieldDur - shotDur
	end = float(p.shot(shot, q=1, set = 1) + delta)
	p.shot(shot, set = end, e=1)

def setShotClip(shot, textField):
	p.shot(shot, e=1, clip = p.textField(textField, q=1, text = 1))

def shotPlaylistSetNameField(shot, textField):
	p.textField(textField, text = p.shot(shot, q=1, shotName = 1), e=1)

def shotPlaylistSetStartField(shot, floatField):
	p.floatField(floatField, e=1, value = p.shot(shot, q=1, st = 1))

def shotPlaylistSetEndField(shot, floatField):
	p.floatField(floatField, e=1, value = p.shot(shot, q=1, et = 1))

def shotPlaylistSetLenField(shot, floatField):
	p.floatField(floatField, e=1, value = p.shot(shot, q=1, sd = 1))

def shotPlaylistSetSeqStartField(shot, floatField):
	p.floatField(floatField, e=1, value = p.shot(shot, q=1, sst = 1))

def shotPlaylistSetSeqEndField(shot, floatField):
	p.floatField(floatField, e=1, value = p.shot(shot, q=1, set = 1))

def shotPlaylistSetSeqLenField(shot, floatField):
	p.floatField(floatField, e=1, value = p.shot(shot, q=1, sqd = 1))

def shotPlaylistSetClipField(shot, textField):
	ip = str(p.shot(shot, q=1, clip = 1))
	img = ""
	if ip !=  "":
		img = str(p.getAttr(ip + ".imageName"))

	p.textField(textField, text = img, e=1)

def shotPlaylistSetCameraField(shot, optionMenu):
	cc = str(p.shot(shot, q=1, cc = 1))
	if cc=="":
		return
	p.optionMenu(optionMenu, e=1, value = cc)


# -----------------------------------------------------------------------------
# Public Procedures to be called by the user

def getPlaylistCellWidgets(key):
	"""
	This procedure returns the set of widgets for the complete column defined
	 by the passed keyword.  The length of the string array will be equal to the
	 number of shots displayed in the playlist.  The SEPARATOR keyword is not
	 recognized and will return an empty list.
	"""
##	p.melGlobals.initVar('string[]', "p.melGlobals['gShotPlaylistShots'")
##	p.melGlobals.initVar('string', u'gShotPlaylistShotWidgets')
	widgets = []
	if not gShotPlaylistShotWidgets\
	   (not p.control(gShotPlaylistShotWidgets, exists = 1)) \
	   or (key=="SEPARATOR"):
		return widgets

	keys = getPlaylistRowFormat()
	numCols = len(keys) // 2
	# Find the column index containing the key.
	keyIndex = 0
	for keyIndex in range2(0, numCols):
		if keys[keyIndex * 2]==key:
			break

	if keyIndex==numCols:
		return widgets
		# Get the child widgets of the shotRows rowColumn widget.

	children = p.rowColumnLayout(gShotPlaylistShotWidgets, q=1, childArray = 1)
	# For each shot, obtain the widget corresponding to the key.
	shotIndex = 0
	for shotIndex in range2(0, len(gShotPlaylistShots)):
		widgetIndex = shotIndex * numCols + keyIndex
		if widgetIndex >= len(children):
			break

		widgets[shotIndex] = children[widgetIndex]

	return widgets

#-------------------------------------------------------------------------------
# Procedures to be overridden and customized by the user


##def getPlaylistRowFormat():

def getPlaylistShotList():
	"""
	This procedure returns the list of shots to be displayed in the Playlist.
	"""
	shotList = p.sequenceManager(listShots = 1)
	return shotList

##def createPlaylistMenus(parent):

def createPlaylistToolbar(parentForm):
	"""
	This procedure can be used to create a customized toolbar to be displayed
	in the Playlist.
	"""
	pass

def createCustomPlaylistUI(parentForm):
	"""
	This procedure can be used to create any customized UI to be displayed in
	 the Playlist below the list of shot information.
	"""
	pass

def createPlaylistCell(shot, key, parent):
	"""
	This procedure creates the widget to be displayed in the Playlist for the
	 given shot in the column defined by the custom column, $key.  The parent
	 widget is passed but is generally not needed.
	"""
	pass

##def createPlaylistColumnHeader(key, parent):


def __overrides(): pass


def buildShotScrollArea(scrollLayout):
##	p.melGlobals.initVar('string[]', 'gShotPlaylistShots')
##	p.melGlobals.initVar('string', 'gShotPlaylistShotWidgets')
	global gShotPlaylistShots
	keys = getPlaylistRowFormat()
	numCols = len(keys) // 2
	# Create the shot rows.
	gShotPlaylistShotWidgets = p.rowColumnLayout('shotRows',
	                                             numberOfColumns = numCols)
	i = 0
	key = ""
	width = 0
	total = 0

	for i in range2(numCols):
		width = int(keys[i * 2 + 1])
		p.rowColumnLayout(gShotPlaylistShotWidgets,
		                  columnWidth = ((i + 1), width), e=1)
		total = total + width
	p.rowColumnLayout(gShotPlaylistShotWidgets, width = total, e=1)

	# Create the rows and columns.  For each shot in the sequence,
	# Create a row using the set of keys as the format.  The shots
	# are sorted by their sequence start times.
	gShotPlaylistShots = getPlaylistShotList()
	if not gShotPlaylistShots:
		p.setParent('..') # from shotRows
		return

	p.mel.sortShotlist(gShotPlaylistShots)
	shot = ""
	for shot in gShotPlaylistShots:
		widget, cb, cmd, attr = '','','',''
		for i in range2(numCols):
			key = keys[i * 2]
			width = int(keys[i * 2 + 1])
			if key=="LEN":
				widget = str(p.floatField(pre = 1, width = width))
				attr = str(shot) + ".ef"
				p.floatField(widget,
					e=1,
					value = p.shot(shot, q=1, sd = 1),
					changeCommand = lambda *args: p.mel.eval(("setShotLen " + str(shot) + " " + widget)))
				# Register the callback function on both the start frame and end frame attributes.
				cb = "shotPlaylist" + str(shot) + "LenChanged"
				sattr = str(shot) + ".sf"
				eattr = str(shot) + ".ef"
				cmd = "global proc " + cb + "() " + "{ shotPlaylistSetLenField(\"" + str(shot) + "\", \"" + widget + "\"); }"
				evalMel(cmd)
				p.scriptJob(parent=widget, attributeChange = (sattr, cb))
				p.scriptJob(parent=widget, attributeChange = (eattr, cb))


			elif key=="SEQSTART":
				widget = str(p.floatField(pre = 1, width = width))
				p.floatField(widget,
					e=1,
					value = p.shot(shot, q=1, sst = 1),
					changeCommand = lambda *args: p.mel.eval(("setShotSequenceStart " + str(shot) + " " + widget)))
				cb = "shotPlaylist" + str(shot) + "SeqStartChanged"
				attr = str(shot) + ".ssf"
				cmd = "global proc " + cb + "() " + "{ shotPlaylistSetSeqStartField(\"" + str(shot) + "\", \"" + widget + "\"); }"
				evalMel(cmd)
				p.scriptJob(parent=widget, attributeChange = (attr, cb))


			elif key=="SEQEND":
				widget = str(p.floatField(pre = 1, width = width))
				p.floatField(widget,
					e=1,
					value = p.shot(shot, q=1, set = 1),
					changeCommand = lambda *args: p.mel.eval(("setShotSequenceEnd " + str(shot) + " " + widget)))
				cb = "shotPlaylist" + str(shot) + "SeqEndChanged"
				attr = str(shot) + ".se"
				cmd = "global proc " + cb + "() " + "{ shotPlaylistSetSeqEndField(\"" + str(shot) + "\", \"" + widget + "\"); }"
				evalMel(cmd)
				p.scriptJob(parent=widget, attributeChange = (attr, cb))


			elif key=="SEQLEN":
				widget = str(p.floatField(pre = 1, width = width))
				p.floatField(widget,
					e=1,
					value = p.shot(shot, q=1, sqd = 1),
					changeCommand = lambda *args: p.mel.eval(("setShotSequenceLen " + str(shot) + " " + widget)))

				# Register the callback function on both the sequence start frame, endFrame, scale,
				# or hold attributes change.
##				cb = "shotPlaylist" + str(shot) + "SeqLenChanged"
##				ssattr = str(shot) + ".ssf"
##				seattr = str(shot) + ".se"
##				sattr = str(shot) + ".s"
##				prattr = str(shot) + ".prh"
##				psattr = str(shot) + ".psh"
				cmd = "global proc " + cb + "() " + "{ shotPlaylistSetSeqLenField(\"" + str(shot) + "\", \"" + widget + "\"); }"
				evalMel(cmd)
				p.scriptJob(parent=widget, attributeChange = (str(shot) + '.ssf', cb))
				p.scriptJob(parent=widget, attributeChange = (str(shot) + '.se', cb))
				p.scriptJob(parent=widget, attributeChange = (str(shot) + '.s', cb))
				p.scriptJob(parent=widget, attributeChange = (str(shot) + '.prh', cb))
				p.scriptJob(parent=widget, attributeChange = (str(shot) + '.psh', cb))


			elif key=="CAMERA":
				def switchShotCamera(optionMenu, shot):
					camera = p.optionMenu(widget, q=1, v=1)
					p.shot(shot, e=True, currentCamera=camera)

				widget = str(p.optionMenu(width = width))
				p.mel.shotPlaylistBuildCameraMenu(widget)
				p.mel.shotPlaylistSetCameraField(shot, widget)
				p.optionMenu(widget, e=1,
				        changeCommand = lambda *x: switchShotCamera(widget, shot))

				cb = "shotPlaylist" + str(shot) + "CameraChanged"
				attr = str(shot) + ".currentCamera"
				cmd = "global proc " + cb + "() " + "{ shotPlaylistSetCameraField(\"" + str(shot) + "\", \"" + widget + "\"); }"
				evalMel(cmd)
				p.scriptJob(connectionChange = (attr, cb), parent=widget)

			if key=="CLIP":
				widget = str(p.textField(aie = True, width = width))
				p.textField(widget, enterCommand = lambda *args: p.mel.eval(("setShotClip " + str(shot) + " " + widget)), e=1)
				p.mel.shotPlaylistSetClipField(shot, widget)
				attr = str(shot) + ".clip"
				cb = "shotPlaylist" + str(shot) + "ClipChanged"
				cmd = "global proc " + cb + "() " + "{ shotPlaylistSetClipField(\"" + str(shot) + "\", \"" + widget + "\"); }"
				evalMel(cmd)
				p.scriptJob(connectionChange = (attr, cb), parent=widget)

			elif key=="SEPARATOR":
				p.text(width = width, align = "center", label = (p.mel.uiRes("m_shotPlaylistPanel.kSPACE")))

			else:
				createPlaylistCell(shot, key, gShotPlaylistShotWidgets)

	p.setParent('..') # from shotRows


def setPlaybackRange(mode, editor):
	"""
	0: Clear range
	1: Set range to selected
	2: Set range to current view"""
	seqManager = str(p.sequenceManager(q=1, node = True))

	if mode==0:
		p.setAttr(seqManager + ".rangeEnabled", 0)
		p.setAttr(seqManager + ".rangeMin", 0)
		p.setAttr(seqManager + ".rangeMax", 0)

	if mode==1:
		smin = str(p.mel.getSelectedShotMin())
		smax = str(p.mel.getSelectedShotMax())
		if smin=="" or smax=="":
			p.p.mel.error((p.mel.uiRes("m_SequenceEdMenu.kSetRangeNoShots")))
			return

		min = float(p.getAttr(smin + ".sequenceStartFrame"))
		max = float(p.getAttr(smax + ".sequenceEndFrame"))

		p.setAttr(seqManager + ".rangeEnabled", 1)
		p.setAttr(seqManager + ".rangeMin", min)
		p.setAttr(seqManager + ".rangeMax", max)

	elif mode==2:
		limits = p.clipEditor(editor, q=1, fr = 1)
		# Use whole frames, it's neater
		min = float(p.mel.trunc(limits[0]))
		max = float(p.mel.trunc(limits[1]))
		p.setAttr(seqManager + ".rangeEnabled", 1)
		p.setAttr(seqManager + ".rangeMin", min)
		p.setAttr(seqManager + ".rangeMax", max)

	qmc.playlistTimeChanged_callback()

def getPlaylistRowFormat():
	"""
  	This procedure returns the format to be used by the playlist.
    The format is defined as an array of strings specifying the arrangement
    of column information of each shot to be displayed. Each column is
    specified by a pair of strings, a keyword and a column width in pixels.

    The recognized keywords are:
      SHOTNAME  - The value of the shotName attribute
      START     - The Maya starting frame of the shot
      END       - The Maya ending frame of the shot
      LEN       - The duration of the shot in the Maya timeline
      SEQSTART  - The Sequence time at which the shot begins
      SEQEND    - The Sequence time at which the shot ends
      SEQLEN    - The duration of the shot in the Sequence timeline
      CAMERA    - The camera used to view the shot
      CLIP      - The playblasted clip, if any, attached to the shot
      SEPARATOR - A vertical bar used to break the playlist into sections

    Any unrecognized keywords will be passed to two procedures defined below,
    createPlaylistCell() and createPlaylistColumnHeader()."""

	keywords = []
	if p.optionVar(q = 'qPlaylist_junior'):
		keywords = ["SEQTIME", 20,
			"MAYATIME", 20,
			"SHOTNAME", "90",
			"SECONDS",
			"30"]
	else:
		keywords = ["SEQTIME", 20,
			"MAYATIME", 20,
			"SHOTNAME", "80",
			"SEPARATOR", "2",
			"START", "50",
			"END", "50",
			"SECONDS", "70",
			"SEPARATOR", "2",
			"SEQSTART", "50",
			"SEQEND", "50",
			"SEPARATOR", "2",
			"CAMERA", "150",
			"SEPARATOR", "2",
			"VERSION", "50",
			"AUDIO", "130",
			"AUDIO_OFFSET", "40",
			"AUDIO_POSITION",
			"40"]
		#"SETRANGE", "60",

	return keywords
	#"CLIP", "250"


def createPlaylistColumnHeader(key, parent):
	"""
	This procedure creates the widget to be displayed at the top of the column in
	the Playlist for the column defined by the custom column, $key. The parent
	widget is passed but is generally not needed."""

	if key=="MAYATIME":
		p.text(width=20, align="center", font='boldLabelFont', label="mt")

	if key=="SEQTIME":
		p.text(width=20, align="center", font='boldLabelFont', label="qt")

	if key=="SETRANGE":
		p.text(width=80, align="center", font='boldLabelFont', label="Set Range")

	if key=="SECONDS":
		p.text(width=80, align="center", font='boldLabelFont', label="Length")

	if key=="VERSION":
		p.text(width=80, align="left", font='boldLabelFont', label="Version")

	if key=="AUDIO":
		p.text(width=100, align="left", font='boldLabelFont', label="Audio")

	if key=="AUDIO_OFFSET":
		p.text(width=40, align="left", font='boldLabelFont', label="a.Off")

	if key=="AUDIO_POSITION":
		p.text(width=40, align="right", font='boldLabelFont', label="a.Start")


def createPlaylistCell(shot, key, parent):
	"""
	This procedure creates the widget to be displayed in the Playlist for the
	 given shot in the column defined by the custom column, $key.  The parent
	 widget is passed but is generally not needed.
	"""
	junior = int(p.optionVar(q = 'qPlaylist_junior'))
	width = 80

	shotName = str(p.shot(shot, q=1, shotName = 1))
	localStartTime = int(p.shot(shot, q=1, st = 1))
	localEndTime = int(p.shot(shot, q=1, et = 1))

	'''
	("python (\"qmc._updateRightAway('"+$shot+"')\");"+
							  "sequenceManager -currentTime `getAttr "+$shot+".sequenceStartFrame`;"+
							  "setTimelineRange "+$shot);'''
	if key=="SECONDS":
		length = float((localEndTime - localStartTime + 1.0) // 24.0)
		lengthText =  str(length).split('.')[0]

		if '.' in str(length):
			lengthText += ("." + str(length).split('.')[1][0])
		else:
			lengthText += ".0"

		widget = p.iconTextButton(c=lambda *x: _setShotCommand(shot),
		                          l = ("   " + lengthText),
		                          st = 'textOnly')
		shotPopup(widget, shot)

	if key=="MAYATIME":
		widget = str(p.symbolButton(("localTimeHighlight_" + shot),
			ann = ("Maya timeline"),
			c = lambda *args: setTimelineRange(shot)))
		shotPopup(widget, shot)


	elif key=="SEQTIME":
		widget = p.symbolButton("globalTimeHighlight_" + shot,
		                      ann = ("Sequencer timeline"),
		                      c = lambda *args: _setShotCommand(shot))
		shotPopup(widget, shot)


	elif key=="SHOTNAME":
		if junior:
			widget = p.iconTextButton(c = lambda: _setShotCommand(shot),
			                          l = ("   " + shotName),
			                          st = 'textOnly')
			shotPopup(widget, shot)
		else:
			widget = str(p.textField(aie = True, width = width))
			p.textField(widget, e=1,
			            enterCommand = lambda *x: setShotName(shot, widget),
			            text = p.shot(shot, q=1, shotName = 1))
			attr = shot + ".shotName"
			cb = "shotPlaylist" + shot + "NameChanged"
			cmd = "global proc " + str(cb) + "() " + "{ shotPlaylistSetNameField(\"" + shot + "\", \"" + widget + "\"); }"
			evalMel(cmd)
			p.scriptJob(parent=widget, attributeChange = (attr, cb))


	elif key=="START":
		if junior:
			widget = p.iconTextButton(c = lambda: _setShotCommand(shot),
			                          align = "right",
			                          l = localStartTime,
			                          st = 'textOnly')
			shotPopup(widget, shot)
		else:
			widget = str(p.floatField(pre = 1, width = width))
			p.floatField(widget,
				e=1,
				value = localStartTime,
				changeCommand = lambda: setShotStart(shot, widget))
			cb = "shotPlaylist" + shot + "StartChanged"
			attr = shot + ".sf"
			cmd = "global proc " + str(cb) + "() " + "{ shotPlaylistSetStartField(\"" + shot + "\", \"" + widget + "\"); }"
			evalMel(cmd)
			p.scriptJob(parent=widget, attributeChange = (attr, cb))


	elif key=="END":
		if junior:
			widget = p.iconTextButton(c = lambda: _setShotCommand(shot),
			                          align = "right", l = localEndTime,
			                          st = 'textOnly')
			shotPopup(widget, shot)

		else:
			widget = str(p.floatField(pre = 1, width = width))
			p.floatField(widget, e=1,
				value = localEndTime,
				changeCommand = lambda *args: p.mel.eval(("setShotEnd " + shot + " " + widget)))
			cb = "shotPlaylist" + shot + "EndChanged"
			cmd = "global proc " + str(cb) + "() " + "{ shotPlaylistSetEndField(\"" + shot + "\", \"" + widget + "\"); }"
			evalMel(cmd)
			p.scriptJob(parent=widget, attributeChange = (shot + ".ef", cb))


	elif key=="VERSION":
		if junior:
			widget = str(p.iconTextButton(c = lambda *args: p.mel.seqTimeCommand(), align = "right", l = localEndTime, st = 'textOnly'))
			shotPopup(widget, shot)
		else:
			widget = str(p.intField(width = width, v = 33))
			p.connectControl(widget, (shot + ".version"))


	elif key=="AUDIO":
		if junior:
			widget = str(p.iconTextButton(c = lambda *args: p.mel.seqTimeCommand(), align = "right", l = localEndTime, st = 'textOnly'))
			shotPopup(widget, shot)
		else:
			widget = str(p.textField(width = width))
			audioAttrs = p.ls(shot + ".audioPath")
			if len(audioAttrs):
				p.connectControl(widget, (shot + ".audioPath"))

	elif key=="AUDIO_OFFSET":
		if junior:
			widget = str(p.iconTextButton(c = lambda *args: p.mel.seqTimeCommand(), align = "right", l = localEndTime, st = 'textOnly'))
			# help text
			shotPopup(widget, shot)
		else:
			widget = p.floatField(width = width, precision = 0)
			audioAttrs = p.ls(shot + ".audioOffset")
			if len(audioAttrs):
				p.connectControl(widget, (shot + ".audioOffset"))


	elif key=="AUDIO_POSITION":
		if junior:
			widget = str(p.iconTextButton(c = lambda *args: p.mel.seqTimeCommand(), align = "right", l = localEndTime, st = 'textOnly'))
			# help text
			shotPopup(widget, shot)


		else:
			widget = str(p.floatField(width = width, precision = 0))
			audioAttrs = p.ls(shot + ".audioOffset")
			if len(audioAttrs):
				p.connectControl(widget,
					(shot + ".audioStart"))


def setTimelineRange(shot):
	start = int(p.shot(shot, q=1, startTime = 1))
	end = int(p.shot(shot, q=1, endTime = 1))
	p.playbackOptions(max = end, ast = start, aet = end, min = start)
	p.currentTime(start)


def createPlaylistMenus(parent):
	"""
	This procedure can be used to create a customized menu bar to be displayed
	 in the Playlist.
	"""
	p.melGlobals.initVar('int', 'gPlayListJunior')
	qc_menus.qPlayerMenu('qPlaylistWindow', gPlayListJunior)


def highlightCurrentShot(shot):
	start = int(p.shot(shot, q=1, startTime = 1))
	end = int(p.shot(shot, q=1, endTime = 1))
	p.playbackOptions(max = end, ast = start, aet = end, min = start)


def shotPopup(widget, shot):
	popup = str(p.popupMenu(mm = 1, p = widget))
	sequencer = p.sequenceManager(q=1, node = True)
	p.popupMenu(popup, e = True,
	    pmc = lambda *x: qplaylist.timeline_popup(sequencer, shot, popup, widget))


def _setShotCommand(shot):
	qmc.setShot(shot)


def timeline_popup(menu, button, shot):
	p.popupMenu(menu, e=1, dai = 1)
	p.setParent(menu, menu = 1)
	p.menuItem(l = (shot + " (local)"))


def playlistTimeChangedCB():
	qplaylist.playlistTimeChanged_callback()


def qPlaylistWindow(junior=False):
	junior = True if junior else False
	global gPlayListJunior
	width, height = None, None
	if p.window('qPlaylistWindow', q=1, ex = 1):
		if gPlayListJunior == junior:
			width,height = (p.window('qPlaylistWindow', q=1, width=True),
			                p.window('qPlaylistWindow', q=1, height=True))
		p.deleteUI('qPlaylistWindow')
	if not width:
		if junior:
			width = 247
		else:
			width = 434

	gPlayListJunior = junior
	p.optionVar(iv = ('qPlaylist_junior', junior))

	import qshot
	win = p.window('qPlaylistWindow',
	               title = ("QPlaylist beta" + qshot.__version__))
	p.window(win, e=1, w = 195)
	qmc2.addCustomShotAttrs()

	addShotPlaylistPanel(win)
	playList_timeChangedSJ = p.scriptJob(event = ('timeChanged', playlistTimeChangedCB),
	                                     parent = win)
	#int $playList_rangeChangedSJ =
	#  `scriptJob -parent $win -event rangeSliderUIChanged playlistTimeChangedCB`;

	p.scriptJob(e = ("SceneOpened", lambda: qPlaylistWindow(junior)),
	            parent = win)

	if width:
		win.setWidth(width)
	if height:
		win.setHeight(height)

	p.showWindow()
	playlistTimeChangedCB()
	print(__file__, win)
	return [win, playList_timeChangedSJ]