__all__ = ['NodeList', 'disableIsolate', 'doShit', 'enableIsolate', 'findShot',
           'fixNames', 'getAllShotData', 'getClip', 'getCurrentShots', 'getHandles',
           'getNextShot', 'getPreviousShot', 'getSelectedShots', 'getShotData',
           'getShotIndex', 'getShotNodes', 'getShots', 'getShotsAtSeqTime',
           'getTimelineShot', 'goToShot', 'hasShots', 'loadShotAudio', 'setAspectRatio',
           'setGlobalRange', 'setLocalRange', 'setPreferredCameraPanel',
           'setShot', 'setTimelineHandles',
           'setTimelineRange', 'sourceMel', 'tempIsolateSelectNoneHack']



import os, sys
import pprint
import warnings

if 'maya' in sys.executable:
	import pymel.all as p
	import maya.cmds as m
else:
	import qshot.programs.maya._fake_pymel.pymel.all as p
	import qshot.programs.maya._fake_pymel.maya.cmds as m

from qshot.lib.dicts import odict

if not 'qPlayer_clipTransparency' in p.optionVar:
	p.optionVar['qPlayer_clipTransparency'] = 0.999

import qshot.loggers as _loggers
_logger = _loggers.register_logger('qshot.maya.commands')
INFO, DEBUG = _logger.info, _logger.debug
DEBUG2 = lambda x: x

import UserList
class NodeList(UserList.UserList):
	def __init__(self, initlist=None, *args, **kwargs):
		initlist = initlist or []
		super(NodeList, self).__init__(initlist)

	@classmethod
	def ls(cls, pymel=False, *args, **kwargs):
		nodes = m.ls(*args, **kwargs)
		nodes = pymel and [p.PyNode(n) for n in nodes] or nodes
		return cls(nodes)


	@classmethod
	def sl(cls, pymel=False, *args, **kwargs):
		return cls.ls(pymel=pymel, *args, **kwargs)

	@classmethod
	def transforms(cls, pymel=False, *args, **kwargs):
		return cls.ls(pymel=pymel, transforms=True, *args, **kwargs)

	@classmethod
	def joints(cls):
		return cls.ls(pymel=pymel, type='joint', *args, **kwargs)

	@property
	def selected(self):
		'''Return nodes in current list that are currently selected, in selection order'''
		return self.__class__([n for n in m.ls(sl=1) if n in self.data])

	@property
	def animated(self):
		'''Return nodes in current list that are animated.'''
		import qshot.programs.maya.commands as anim
		animated = anim.getAnimated()
		return self.__class__([n for n in self.data if n in animated])

	def filter_referenced(self, ref=''):
		pass

	def filter_local(self):
		pass

	def by_namespace(self, flat=True):
		pass

	def by_type(self):
		pass

	def print_(self):
		raise NotImplementedError('print_')
##		import pprint
##		for i, x in enumerate(self):
##			print '# %i'i
##			print pprint.pformat(x)


def getAllShotData(skipMuted=False):
	DEBUG('  getAllShotData')
	shots = p.sequenceManager(listShots=True)
	if not shots:
		return []
	data = [getShotData(s) for s in shots]
	if skipMuted:
		return [x for x in data if not x['mute']]
	return data
getShots = getAllShotData


def getShotNodes():
	DEBUG2('getShotNodes')
	shots = p.sequenceManager(listShots=True)
	if not shots:
		return NodeList()
	return NodeList(shots)


def getSelectedShots():
	DEBUG('  getSelectedShots')
	return map(p.PyNode, p.mel.getSelectedShots())


def getShotData(shotNode):
	'''Returns dict of all attr values on given shotNode'''
	DEBUG("  getShotData('%s'" % shotNode)
	shotNode = p.PyNode(shotNode)
	data = {'shotNode':shotNode}
	for k in p.listAttr(shotNode):
		if k not in [u'caching',
		             u'isHistoricallyInteresting',
		             u'nodeState']:
			data[str(k)] = p.getAttr(shotNode+'.'+k)
	data['mute'] = p.shot(shotNode, q=True, mute=True)
	data['audio'] = p.shot(shotNode, q=True, mute=True)

	connections = shotNode.startFrame.listConnections()
	if connections:
		data['audioNode']    = connections[0]
		data['audio_path']   = data['audioNode'].filename.get()
		data['audio_offset'] = data['audioNode'].offset.get()

	return data


def getShotIndex(shot):
	'''Returns list index for given shot, based on the list that is returned by getShots'''
	DEBUG("  getShotIndex('%s'" % shot)
	index = [i for i,s in enumerate(allShots) if s['shot']==thisShot]
	return index and index[0] or None


def getShotsAtSeqTime(startFrame=None, shots=None, track=-1): # getShotsAtSeqTime()
	'''List the shots passed that start *exactly* on given frame.

	:param int startFrame:
	    The frame to look at. Default is sequenceManager's currentTime
	:param list shots:
	    Subset of shots to look at, Default is all shots.
	:param int  track:
	    Track to return shots from. Default is all tracks (-1). Count starts
	    from 1, top to bottom.
	    1. on track ``track``  (note: ``track`` < 0 implies accepting all tracks)
	    2. beginning at time $time
	    3. not named ``exclude``

	Exposes proc in ``C:\Program Files\Autodesk\Maya2012\scripts\others\sequenceEditorPanel.mel``.
	Returns list of pymel Shot nodes.
	'''
	INFO("getShotsAtSeqTime")
	# deprecate:

	def getShots():
		shots = odict()
		listShots = p.sequenceManager(listShots=True)
		for s in listShots:
			shots[str(s)] = getShotData(s)
		return shots

	shots = shots or map(str, p.sequenceManager(listShots=True))
	startFrame = startFrame or p.sequenceManager(q=True, currentTime=True)
	result = p.mel.getShotsAtSeqTime(shots, startFrame, track, '')
	return NodeList(map(p.PyNode, result))


def getCurrentShots(sequenceTime=False, frame=None, name_range=False, shots=None,
                    include_handles=True): # sequenceTime=True; frame=None
	'''List shots at given time. Returns ``NodeList`` of PyMel ``Shot`` nodes.

	This returns list of *all* shots on given frame; use getCurrentShot to only
	return a single shot node.

	:param bool sequenceTime:
	   If True, returns shot at current frame in sequenceTime. If False (default)
	   returns shot in standard Maya timeline.
	:param int frame:
	    The frame to look at. Default is currentTime - or CameraSequencer's
	    currentTime if ``sequenceTime`` is True.
	:param bool name_range:
	    Return list of dicts containing shot, startFrame and endFrame.
	    Default is returning ``NodeList``. DEPRECATE?
	:param list shots:
	    Subset of shots to look at, Default is all shots.
	:param int  track:
	    Not implemented. Track to return shots from. Default is all tracks (-1).
	    Count starts from 1, top to bottom.
	:param bool include_handles:
	    Include handles when figuring out if a certain frame (in the Maya timeline)
	    includes a certain shot.

	Returns list of pymel Shot nodes (unless ``name_range`` is True).
	'''
	DEBUG2("  getCurrentShots")
	if shots:
		if not all([isinstance(s, p.Shot) for s in shots]):
			raise TypeError('shots must be list of PyMel Shot objects')

	shots = p.sequenceManager(listShots=True) or []

	if not frame and sequenceTime:
		frame = p.sequenceManager(q=True, currentTime=True)
	elif not frame and not sequenceTime:
		frame = p.currentTime(q=True)

	handles = (0, getHandles())[include_handles]

	result = []
	if sequenceTime:
		for shot in shots: # shots = p.ls(sl=1)
			#prinxt shot, (shot.startFrame.get(), frame, shot.endFrame.get() >= frame), (shot.startFrame.get() <= frame, shot.endFrame.get() >= frame)
			if shot.sequenceStartFrame.get() <= frame \
			   and shot.sequenceEndFrame.get() >= frame:
				result.append(shot)
	else:
		for shot in shots:
			#prinxt frame, shot.startFrame.get(), shot.endFrame.get(), shot.startFrame.get() <= frame, shot.endFrame.get() >= frame
			if (shot.startFrame.get()-handles) <= frame\
			   and (shot.endFrame.get()+handles) >= frame:
				result.append(shot)

	if name_range and not sequenceTime:
		return [(s, frame, s.startFrame.get(), s.endFrame.get()) for s in result]
	elif name_range and sequenceTime:
		return [(s, frame, s.sequenceStartFrame.get(), s.sequenceEndFrame.get()) for s in result]

#	if pn:
#		result = [s['shot'] for s in result]
	return NodeList(result)

##def getCurrentShots2(**kwargs):
##	kwargs['sequencer

##def getCurrentShot(**kwargs):
##	shot = getCurrentShots(**kwargs)
##	if shot:
##		return shot[0]



def fixNames():
	warnings.warn('Deprecated function: fixNames()')
	print 'DEPRECATED: qshot.programs.maya.commands.fixNames()'
	for n in p.sequenceManager(listShots=True):
		namespace, name = n.split(':')
		camera = p.PyNode(namespace+':camera')
		#prinxt name[7:]
		try:
			n.shotName.set(namespace[7:])
			n.rename(namespace[7:])
			camera.rename('c'+namespace[8:])
			# custom attr realShotName
		except Exception as err:
			print 'error',n, err

"""
newNamespace = namespace[7:]
	p.namespace(set=':')
	if not p.namespace(ex=newNamespace):
		p.namespace(add=newNamespace)
	p.namespace(set=newNamespace)
	for n in p.namepace(

	n.rename(n.replace(':'+splat[-1], ':shot'))

for n in p.ls(sl=1):
	print n
	namespace, name = n.split(':')
	newNamespace = namespace[7:]
	p.namespace(set=':')
	if not p.namespace(ex=newNamespace):
		p.namespace(add=newNamespace)
	p.namespace(set=newNamespace)
	for n in p.namepace(

	n.rename(n.replace(':'+splat[-1], ':shot'))

	p.namespaceInfo('q022_0_s001_0', ls=1)



# ------------------------------------------------------------------------------

shots = p.sequenceManager(listShots=1)

for shot in shots:
	name = shot.split(':')[0].split('_')
	shotName = '%s_%s' % (name[2],name[3])
	#shot.shotName.set('%s.%s_%s.%s' % (name[0],name[1],name[2],name[3]))
	shot.shotName.set(shotName)

	ns = shot.split(':')[0]
	cams = p.ls(ns+':*', type='camera')
	shots = p.ls(ns+':*', type='shot')
	print cams[0], '>', shotName+'_cam'
	cams[0].getParent().rename(shotName+'_cam')
	cams[0].rename(shotName+'_camShape')
	shots[0].rename(shotName+'_shot')

"""

def hasShots(): # deprecate
	warnings.warn('Deprecated function: hasShots()')
	print 'DEPRECATED: qshot.programs.maya.commands.hasShots()'
	shots = p.ls(type='shot')
	return len(shots)>0

def setShot(shotName, timeLineRange=True):
	print "qshot.maya.setShot('%s', %s)" % (shotName, timeLineRange)
	INFO("setShot('%s', %s)" % (shotName, timeLineRange))

	import playlist # avoid circular import
	p.melGlobals.initVar('string', 'gPreferredCameraPanel')
	p.melGlobals.initVar('string', 'qPlaylist_currentShot')
	p.melGlobals['qPlaylist_currentShot'] = shotName

	preferredCameraPanel = p.melGlobals['gPreferredCameraPanel']
	if preferredCameraPanel:
		currentPanelWithFocus = p.getPanel(wf=1)
		p.setFocus(preferredCameraPanel)

	playlist._updateRightAway(shotName)

	shotNode = p.PyNode(shotName)
	seqStart = shotNode.sequenceStartFrame.get()

	# temporarily tun on isolate to hide everything. This makes the switch
	# between shots *feel* faster
	tempIsolateSelectNoneHack(True)

	# Set sequencer currentTime
	p.sequenceManager(currentTime = p.currentTime(seqStart))

	# Set timeLine range and currentTime
	setTimelineRange(shotName)

	tempIsolateSelectNoneHack(False)

	if preferredCameraPanel:
		p.setFocus(currentPanelWithFocus)

	loadShotAudio(shotNode)


def loadShotAudio(shotNode):
	"""
	Load the wav file that is connected to the current shot node.
	"""
	DEBUG("setShot(shotNode)" % shotNode)
	# The audio load system changed on Elias. To load audio on Pelle2 and
	# Knutsen, there used to be a function named _legacy_setSequenceAudioOffset().
	# This functionality is currently disabled, and will be moved to some kind
	# of project specific hook or similar in the future.

	if not all([('audioPath' in s) for s in getAllShotData()]):
		return

	if not p.mel.exists('setSoundDisplay'):
		p.mel.source('updateSoundMenu')

	audioNode = shotNode.startFrame.listConnections()

	if audioNode:
		p.mel.setSoundDisplay(audioNode[0], 1)
		DEBUG("loadShotAudio('%s') # %s" % (shotNode,audioNode[0]))
	else:
		DEBUG("loadShotAudio('%s') # No audio found" % shotNode)
		return None
	return audioNode[0]


##def _legacy_setSequenceAudioOffset(shotNode):
##	# legacy - needed for Knutsen and Pelle2
##	if not p.mel.exists('setSoundDisplay'):
##		p.mel.source('updateSoundMenu')
##	start = shotNode.sequenceStartFrame.get()
##	end   = shotNode.sequenceEndFrame.get()
##	offset = shotNode.startFrame.get()
##
##	seqAudio = p.sequenceManager(listSequencerAudio=True)
##	if not seqAudio:
##		return None, start, end, offset
##	seqAudio = seqAudio[0]
##	seqAudio.offset.set(offset-start)
##	p.mel.setSoundDisplay(seqAudio, 1)
##	return seqAudio, start, end, offset


def setPreferredCameraPanel(panel=''):
	'''Tells the Sequencer which panel to use for playback. Click the desired panel first.'''
	DEBUG("  _legacy_setSequenceAudioOffset('%s')" % panel)

	panel = panel or p.getPanel(wf=True)
	p.melGlobals.initVar( 'string', 'gPreferredCameraPanel')
	p.melGlobals['gPreferredCameraPanel'] = panel
	print "setPreferredCameraPanel('%s')" % str(panel)


def getHandles():
	'''Returns user preference for handles in Timeline. If handles is 1, for
	example, the Maya timeline will have been set to one frame before til one
	frame after the selected shot.'''
	DEBUG2('  getHandles()')

	return p.optionVar.get('qPlayer_timelineHandleSize', 0)


def setTimelineRange(shotName):
	"""Set timeLine range to given shot"""
	DEBUG("  setTimelineRange('%s')" % shotName)

	start = p.shot(shotName, q=1, startTime=True)
	end = p.shot(shotName, q=1, endTime=True)
	if p.optionVar.get('qPlayer_timelineHandles'):
		length = p.optionVar.get('qPlayer_timelineHandleSize', 2)
		start -= length
		end += length
	p.playbackOptions(min=start, max=end, ast=start, aet=end)
	p.currentTime(start)


##def __setTimelineRange_audioHack(shotName, shotNode, audioHack=False):
##	DEBUG('')
##	loadShotAudio(shotNode)
##	if loadShotAudio(shotNode):
##		start = p.shot(shotName, q=1, startTime=True)-1
##		end = start + 1
##		p.playbackOptions(min=start, max=end, ast=start, aet=end, loop='once')
##		p.play(forward=True)
##	start = p.shot(shotName, q=1, startTime=True)
##	end = p.shot(shotName, q=1, endTime=True)
##	if p.optionVar.get('qPlayer_timelineHandles'):
##		length = p.optionVar.get('qPlayer_timelineHandleSize', 2)
##		start -= length
##		end += length
##	p.playbackOptions(min=start, max=end, ast=start, aet=end, loop='continuous')
##	p.currentTime(start)


def setTimelineHandles(handleLength=None, state=None):
	INFO('setTimelineHandles(handleLength=%s, state=%s)' % (handleLength, state))
	print 'setTimelineHandles(handleLength=%s, state=%s)' % (handleLength, state)

	if handleLength is not None:
		p.optionVar['qPlayer_timelineHandleSize'] = handleLength
		print "p.optionVar['qPlayer_timelineHandleSize'] =", handleLength
	if state is not None:
		p.optionVar['qPlayer_timelineHandles'] = state
		print "p.optionVar['qPlayer_timelineHandles'] =", state

##def goToFrame(whichShot, startEnd):
##	#idx =
##	if whichShot=='current':
##		start, end
##	if whichShot=='previous' and startEnd==1:
##		pass
##	elif whichShot=='current' and startEnd==0:
##		pass
##	elif whichShot=='current' and startEnd==1:
##		pass
##	elif whichShot=='next' and startEnd==1:
##		pass
##
##		string $goTo_1 = `button -l ">|"   -ann "Go to last frame of previous shot" -c "python \"goToFrame('prev_shot_last_frame')\""`;
##		string $goTo_2 = `button -l "|<<"  -ann "Go to first frame of current shot" -c "python \"goToFrame('curr_shot_first_frame')\""`;
##		string $goTo_3 = `button -l ">>|"  -ann "Go to last frame of current shot"  -c "python \"goToFrame('curr_shot_last_frame')\""`;
##		string $goTo_4 = `button -l "|<"   -ann "Go to first frame of next shot"    -c "python \"goToFrame('next_shot_first_frame')\""`;
##

def setGlobalRange(start, end, currentTime=None): # start, end = 100, 200
	INFO("setGlobalRange(%s, %s, %s)" % (start, end, currentTime))

	p.clipEditor('sequenceEditorPanel1SequenceEditor', e=True,  fr=(start, end))
	currentCurrentTime = p.sequenceManager(q=True, currentTime=True)
	# set currentTime to first frame if cirrent currentTime is outside range
	if 	currentCurrentTime < start or currentCurrentTime > end:
		p.sequenceManager(currentTime=start)


def setLocalRange(start, end, currentTime=None): # start, end = 100, 200
	INFO("setGlobalRange(%s, %s, %s)" % (start, end, currentTime))

	p.playbackOptions(min=start, max=end, ast=start, aet=end)
	currentCurrentTime = p.currentTime(q=True)
	# set currentTime to first frame if cirrent currentTime is outside range
	if 	currentCurrentTime < start or currentCurrentTime > end:
		p.currentTime(start)


def findShot(**filters):
	INFO('findShot(**%s)' % filters)
	shots = getShots()
	for s in shots: # s = shots[0]; filters={'startFrame': 5601.0}
		if all([(s[attr] == value) for attr, value in filters.items()]):
			return s
#findShot(startFrame=p.currentTime(q=1))


def getShotIndex(shot=None, **kwargs): # newStyle
	DEBUG('  getShotIndex(%s, **%s)' % (shot, kwargs))
	if not shot:
		shot = findShot(**kwargs)
	if not shot:
		raise ValueError('Cannot find shot')

	#prinxt shot
	#prinxt shot['shot'], type(shot)
	#prinxt [(i, s['shot']) for i,s in enumerate(getShots())]
	index = [i for i,s in enumerate(getShotNodes()) if s == shot]
	#prinxt index
	#prinxt [(i, s['shot']) for i,s in enumerate(getShots())]
	return index and index[0] or None
#getShotIndex(shotName='q016.0_s005.0')


def getPreviousShot(currentShot):
	DEBUG("  getPreviousShot('%s')" % currentShot)
	currentShot = currentShot or getCurrentShot()
	index = getShotIndex(currentShot)
	if index > 0:
		return getShotNodes()[index-1]


def getNextShot(currentShot):
	DEBUG("  getNextShot('%s')" % currentShot)
	currentShot = currentShot or getCurrentShot()
	index = getShotIndex(currentShot)
	shots = getShotNodes()
	if index <= len(shots):
		return shots[index+1]


def goToShot(whichShot, startEnd, blockScriptJobs=False):
	'''Go to first or last frame of current shot, last frame of previous shot,
	or first frame of next. Used by those buttons at the bottom of qPlayList.'''
	# TODO: Merge with setShot?
	INFO("goToShot('%s', startEnd='%s', blockScriptJobs=%s)" % (whichShot, startEnd, blockScriptJobs))

	def go(whichShot, startEnd):
		p.melGlobals.initVar('string', 'qPlaylist_currentShot')
		currentShot = p.melGlobals['qPlaylist_currentShot']

		if not currentShot or not p.objExists(currentShot):
			currentShot = getCurrentShot()
		else:
			currentShot = p.PyNode(currentShot)

		if whichShot=='current':
			shot = currentShot
		elif whichShot=='previous':
			shot = getPreviousShot(currentShot)
		elif whichShot=='next':
			shot = getNextShot(currentShot)
		#elif isinstance(shot, int):
		#	# go to shot by index number
		#	pass

		if shot:
			start, end = shot.startFrame.get(), shot.endFrame.get()
			if startEnd==0:
				p.currentTime(start)
				p.sequenceManager(currentTime = shot.sequenceStartFrame.get())
			else:
				p.currentTime(end)
				p.sequenceManager(currentTime = shot.sequenceEndFrame.get())
		else:
			print 'Could not figure out where to go, sorry'
			print locals()
		return shot

	if blockScriptJobs:
		# dont know if this is used anywhere
		p.melGlobals.initVar('int', 'gBlockScriptJobs')
		p.melGlobals['gBlockScriptJobs'] = 1

	# merge this with setShot
	selected = m.ls(sl=1)
	m.select(cl=True)
	preferredCameraPanel = p.melGlobals['gPreferredCameraPanel']
	currentPanelWithFocus = p.getPanel(wf=1)
	if preferredCameraPanel:
		p.setFocus(preferredCameraPanel)

	tempIsolateSelectNoneHack(True)

	try:
		result = go(whichShot, startEnd)
		print result
	except Exception as err:
		print err.__class__.__name__, err
		result = None
	p.melGlobals['gBlockScriptJobs'] = 0
	tempIsolateSelectNoneHack(False)
	p.setFocus(currentPanelWithFocus)
	return result


def tempIsolateSelectNoneHack(onOff):
	DEBUG('  tempIsolateSelectNoneHack(%s)' % onOff)
	panel = p.getPanel(wf=1)
	if 'modelPanel' not in panel:
		return

	if onOff:
		selected = m.ls(sl=1)
		try:
			p.modelEditor(panel, e=True, viewSelected=True)
		except:
			pass
		if selected:
			m.select(selected)
	else:
		p.modelEditor(panel, e=True, viewSelected=False)


def doShit(cutData): # deprecate
	warnings.warn('Deprecated function: doShit()')
	print 'DEPRECATED: qshot.programs.maya.commands.doShit()'
	print pprint.pformat(cutData)
	if len(p.ls(type='shot')):
		setGlobalRange(cutData['edit_in'], cutData['edit_out'])
		setLocalRange(cutData['cut_in'], cutData['cut_out'])


def disableIsolate():
	'''Disable the unbelievably annoying feature in Maya, whereby isolate select
	is turned on for each camera when imagePlanes are showing.'''
	DEBUG('  disableIsolate()')
	for imPlane in p.ls(type='imagePlane'):
		ns = imPlane.split(':')[0]+':'
		p.disconnectAttr(imPlane+'.message', ns + 'shot.clip')


def enableIsolate():
	'''Enable the unbelievably annoying feature in Maya, whereby isolate select
	is turned on for each camera when imagePlanes are showing.'''
	DEBUG('  enableIsolate()')
	for imPlane in p.ls(type='imagePlane'):
		ns = imPlane.split(':')[0]+':'
		p.disconnectAttr(imPlane+'.message', ns + 'shot.clip')


def getClip(s):
	'''Returns imagePlane connected to given shot'''
	DEBUG2("getClip('%s')" % s)
	return p.PyNode(p.mel.getShotsClip(s))


def getTimelineShot(pymel=True):
	INFO("getClip(%s)" % pymel)
	mayaTime = m.currentTime(q=1)
	seqTime = m.sequenceManager(q=1, currentTime=1)

	shots = m.sequenceManager(listShots=1)
	currentShot = ''
	if not shots:
		return None
	for s in shots: # s = shots[0]
		if m.getAttr(s + '.startFrame') <= mayaTime \
		   and m.getAttr(s + '.endFrame')  >= mayaTime:
			currentShot = s
			break

	if currentShot:
		if pymel:
			return p.PyNode(currentShot)
		return currentShot
	return None


def refresh(*modules):
	INFO('')
	for md in modules:
		try:
			reload(md)
		except Exception:
			pass

		# Call the refresh methods in each module
		try:
			md.refresh()
		except AttributeError:
			pass


##def playblast(selected_only=False, shots=None):
##
##	import playblast as plb
##	reload(plb)
##	#shots = None
##	prinxt 'qcmd.playblast(%s)' % selected_only
##	if not shots and selected_only:
##		shots = [getShotData(s) for s in getSelectedShots()]
##		if not shots:
##			p.confirmDialog(t='Error', m='No shots selected in Camera Sequencer', b='Oops')
##			raise RuntimeError('No shots selected in Camera Sequencer')
##	prinxt 'BLAST THIS', shots
##	plb.doBlast(shots)

def sourceMel(openWindow=False):
	INFO('sourceMel(%s)' % openWindow)
	here = os.path.dirname(__file__).replace('\\','/')
	p.mel.source(here + '/shotPlaylistPanel.mel')
	print 'source "%s"' % (here + '/shotPlaylistPanel.mel')
	#p.mel.source(here + '/sequencer.mel')
	if openWindow:
		p.mel.qPlaylistWindow(1)




### moved
##def setClipTransparency(value=None): # setClipTransparency()
##	'''Sets transparency to some value (default: 0.999). This stops Maya from
##	setting the active panel to isolateSelect when using the SequenceManager.'''
##	INFO('setClipTransparency(%s)' % value)
##	import qshot.programs.maya.sequencer_setup as setup
##	setup.setClipTransparency(value)

def setAspectRatio(value=1.777777777):
	'''Sets the aspect ratio on all shot cameras.

	* ``1.7777`` is the correct setting for 16:9
	* ``1.85`` for 1:1.85 widescreen.
	* Ask your mother about other aspect ratios.'''
	INFO('setAspectRatio(%s)' % value)
	for s in getShotNodes():
		cam = s.currentCamera.get().getShape()
		cam.horizontalFilmAperture.set(cam.verticalFilmAperture.get() * value)



"""
# renumber shots
import qshot.programs.maya.commands as qmc
qmc.getShots()

shots = p.sequenceManager(listShots=True)
for i, s in enumerate(shots):
	print i+1, s.shotName.get(), s.currentCamera.get()
	s = s.rename('q029_5_s%03d_0'%(i+1))
	s.shotName.unlock()
	s.shotName.set('q029.5_s%03d.0'%(i+1))
	s.shotName.lock()
	s.currentCamera.get().rename('s%03d'%(i+1))


	1368

"""
'''
import imp
from pprint import pformat
from qshot.lib.qpath import Path
from qshot.lib.dicts import sdict
import qshot.programs.maya.commands as qcm
shots = getShots()
#prinxt getShotNames()

fileName = str(Path(p.sceneName()).stem)
seqname = fileName.split('_')[0]
cache = Path('n pelle2/edit/publish/maya/%s.py' % seqname)

cached_shots = imp.load_source('shots', cache).SHOTS
cached_shots = sdict(dict([(s['shotName'],s) for s in cached_shots]))
cached_shots.keys()
shots = getShots()
shots = sdict(dict([(s['shotName'],s) for s in shots]))
s.keys()
prints = []
for name, s in shots.items():
	c = cached_shots.get(name)
	prnt = name
	if not c:
		continue
	for k in ('startFrame', 'endFrame', 'sequenceStartFrame', 'sequenceEndFrame'):
		prnt += ' - %s: %i/%i' % (k, c[k], s[k])
		if c[k]!=s[k]:
			print 'MISMATCH', name, k, '%i/%i' % (c[k], s[k])
	prints.append(prnt)
print '\n'.join(prints)

#SHOTS = {}
for s in shots:
	#for k, v in s.items():
	#if isinstance(s, p.PyNode):
	s['clip'] = str(s['clip'])
	s['currentCamera'] = str(s['currentCamera'])
	s['message'] = str(s['message'])
	s['shot'] = str(s['shot'])

	s['scene'] = fileName

	SHOTS[s['shotName']] = s


shots = sorted(SHOTS.values(), key=lambda s: s['shotName'])
print '\n'.join([ (s['shotName']+' '+s.get('scene','') + '(%i, %i)' % (s['startFrame'],s['endFrame'])) for s in shots])
cache = Path('n pelle2/edit/publish/maya/%s.py' % seqname)
cache.write(pformat(shots))
'''
