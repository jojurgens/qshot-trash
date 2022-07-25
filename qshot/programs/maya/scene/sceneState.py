"""
Functions for getting various information about a Maya scene, including loaded
references, visible layers, and more.

Use the SceneState class to store the information, then call its restore method
to restore those settings at a later point.

This is mainly used to set up visibility, reference loading etc, before playblasting;
and to restore the original settings once the blast has finished.
"""
from __future__ import print_function

import sys
from qshot.qsix import basestring
if 'maya' in sys.executable:
	import pymel.all as p
else:
	import qshot.programs.maya._fake_pymel.pymel.all as p

import pprint

def safeSetAttr(*args, **kwargs):
	try:
		p.setAttr(*args, **kwargs)
	except Exception as err:
		print('Failed to set attribute:', args, kwargs)
		print(err.__class__.__name__, err)


def setLayersHigh(exclude_wildcards=None):
	exclude_wildcards = exclude_wildcards or ('low*', '*low', '*_low_*',
	                                          '*:low*', '*chop*')
	from fnmatch import fnmatch
	layers = p.ls(type='displayLayer')
	for layer in layers:
		if layer.v.isLocked() or layer.name()=='defaultLayer':
			continue
		#print layer
		try:
			if exclude_wildcards and any([fnmatch(layer, pat) \
			                              for pat in exclude_wildcards]):
				layer.v.set(False)
			else:
				layer.v.set(1)
		except Exception as err:
			print(err.__class__.__name__, err)


def turnOffCameraDisplay(allow=None, setFilmFit=True):
	#print DECREPATED
	allow = allow or []
	if isinstance(allow, basestring):
		allow = [allow]
	allow.extend(('displayFilmGate', 'displaySafeAction',
	              'displayResolution', 'displayGateMask'))

	for cam in getShotCameras():
		for attr in SceneState.cameraAttrs:
			if attr not in allow:
				safeSetAttr('%s.%s' % (cam, attr), 0)
		setupCamera(cam, setFilmFit)


def getShotCameras():
	shots = p.sequenceManager(listShots=True)
	if shots:
		return [cam.currentCamera.get() \
		        for cam in p.sequenceManager(listShots=True)]
	return []


def setupCameras():
	for cam in getShotCameras():
		setupCamera(cam)


def setupCamera(cam, setFilmFit=True):
	'''Turns on safeAction, resolution and gate mask for all shot cameras.
	Sets overScan to 1.'''
	cam = p.PyNode(cam)
	if p.nodeType(cam)=='transform':
		cam = cam.getShape()

	for at in ('displaySafeAction', 'displayResolution', 'displayGateMask'):
		# unlock() and lock works on references, setAttr l=0 l=1 does not
		cam.attr(at).unlock()
#		p.setAttr(cam+'.'+at, l=0)
		p.setAttr(cam+'.'+at, 1)
		#p.setAttr(cam+'.'+at, l=1)
		#cam.attr(at).lock()

	if setFilmFit:
		# `setFilmFit` is a temporary 2019 hack to avoid problems on Knerten 5 -
		# don't set filmFit & overscan while blasting. Problem is I can't
		# remember why this is done, and don't want to risk breaking anything by
		# disabling it on Sabeltann
		cam.attr('filmFit').unlock()
		cam.attr('overscan').unlock()
		p.setAttr(cam + '.filmFit', 3) # overscan
		p.setAttr(cam + '.overscan', 1)

# morten says dont lock
##	cam.attr('filmFit').lock()
##	cam.attr('overscan').lock()

##	ratio = (p.getAttr(cam + '.horizontalFilmAperture') /
##	         p.getAttr(cam + '.verticalFilmAperture'))

##	if (ratio < 1.7 or ratio > 1.78):
##		# lock Fit Resolution Gate
##		#p.setAttr(cam + '.filmFit', l=1)
##		cam.attr('filmFit').lock()
##		print "Camera '%s' has wrong aspect ratio: %s" % (cam, str(ratio)[:4])
##	else:
##	cam.attr('filmFit').lock()
##	cam.attr('filmFit').lock()
	#p.setAttr(cam + '.filmFit', l=0)

	p.mel.eval('setAttr "%s.displayGateMaskColor" -type double3 0 0 0' % cam)
	p.setAttr(cam +'.displayGateMaskOpacity', 1)


displayTypes = [
	    'nurbsCurves', 'nurbsSurfaces', 'polymeshes', 'subdivSurfaces', 'planes',
	    'lights', 'cameras', 'joints', 'ikHandles', 'deformers', 'dynamics',
	    'fluids', 'hairSystems', 'follicles', 'nCloths', 'nParticles', 'nRigids',
	    'dynamicConstraints', 'locators', 'dimensions', 'pivots', 'handles',
	    'textures', 'strokes', 'motionTrails',  'cv', 'hulls', 'grid']


def getDisplayTypes():
	'''Returns dict of display state (ie nurbs, poly, joints, etc) in
	visible modelPanels'''
	displaySettings = {}
	for panel in getVisibleModelPanels():
		panelSettings = {}
		for displayType in displayTypes:
			panelSettings[displayType] = p.mel.eval('modelEditor -q -%s %s' \
			                                        % (displayType, panel))
		displaySettings[str(panel)] = panelSettings
	return displaySettings


def getVisibleModelPanels():
	return [panel for panel in p.mel.getVisiblePanels() \
	        if panel.startswith('modelPanel')]


def hideDisplayTypes(showPoly=True, showNurbs=False, displaySettings=None):
	displaySettings = displaySettings or getDisplayTypes()
	for panel in displaySettings.keys():
		for displayType in displayTypes:
			if showPoly and displayType=='polymeshes':
				continue
			p.mel.eval('modelEditor -e -%s 0 %s' % (displayType, panel))


def getViewport20settings():
	values = {}
	for attr in p.listAttr('hardwareRenderingGlobals'):
		values[attr] = p.getAttr('hardwareRenderingGlobals.'+attr)

	return values





class SceneState(object):
	__shared_state__ = {}
	cameraAttrs = ('displayFilmGate displayResolution displayGateMask '
	               'displayFieldChart displaySafeAction displaySafeTitle '
	               'displayFilmPivot displayFilmOrigin').split(' ')

	displayTypes = [
	    'nurbsCurves', 'nurbsSurfaces', 'polymeshes', 'subdivSurfaces', 'planes',
	    'lights', 'cameras', 'joints', 'ikHandles', 'deformers', 'dynamics',
	    'fluids', 'hairSystems', 'follicles', 'nCloths', 'nParticles', 'nRigids',
	    'dynamicConstraints', 'locators', 'dimensions', 'pivots', 'handles',
	    'textures', 'strokes', 'motionTrails',  'cv', 'hulls', 'grid']

	def __init__(self):
		self.__dict__ = self.__shared_state__


	def get(self):
		self.getViewportRenderers()
		self.getCameraDisplay()
		self.getDisplayTypes()
		self.getLayerVisibility()
		self.getReferenceLoaded()
		self.getViewport20settings()
		return self

	def restore(self, cameras=True, layers=True, references=True, renderer=True,
	            viewport20=True):
		if cameras:
			self.restoreCameraDisplay()
		if layers:
			self.restoreLayerVisibility()
		if references:
			self.restoreReferenceLoaded()
		if renderer:
			self.restoreViewportRenderers()
		if viewport20:
			self.restoreViewport20settings()

	def prnt(self):
		print('\nCAMERA DISPLAY\n', pprint.pformat(self.cameraSettings))
		print('\nLAYER VISIBILITY\n',pprint.pformat(self.layerSettings))
		print('\nREFERENCE LOADED\n',pprint.pformat(self.referenceLoaded))


	def getDisplayTypes(self):
		self.displaySettings = getDisplayTypes()
		return self.displaySettings

	def hideDisplayTypes(self, showPoly=True, showNurbs=False):
		hideDisplayTypes(showPoly, showNurbs, self.displaySettings)


	def getViewportRenderers(self):
		self.viewportRenderers = {}
		for panel in getVisibleModelPanels():
			self.viewportRenderers[str(panel)] = p.modelEditor(panel, q=True, rnm=True)

	def restoreViewportRenderers(self):
		for panel, renderer in self.viewportRenderers.items():
			p.mel.setRendererInModelPanel(renderer, panel)


	def getViewport20settings(self):
		self.viewport20settings = getViewport20settings()
		return self.viewport20settings

	def restoreViewport20settings(self):
		for k, v in self.viewport20settings.items():
			try:
				p.setAttr('hardwareRenderingGlobals.'+k, v)
			except:
				pass

	def getCameraDisplay(self):
		self.cameraSettings = {}
		for cam in getShotCameras():
			if cam is None:
				raise Exception('ERROR: Some shots have no camera assigned')

			camSettings = self.cameraSettings[cam.name()] = {}
			for attr in self.cameraAttrs:
				camSettings[attr] = p.getAttr('%s.%s' % (cam, attr))

	def restoreCameraDisplay(self, setFilmFit=True):
		for cam, data in self.cameraSettings.items():
			if p.objExists(cam):
				for attr, value in data.items():
					if attr in ('displayFilmGate', 'displaySafeAction',
					            'displayResolution', 'displayGateMask'):
						continue
					safeSetAttr('%s.%s' % (cam, attr), value)
			setupCamera(cam, setFilmFit)


	def getLayerVisibility(self):
		self.layerSettings = {}
		for lay in p.ls(type='displayLayer'):
			self.layerSettings[lay.name()] = lay.visibility.get()

	def restoreLayerVisibility(self):
		return
		for lay, value in self.layerSettings.items():
			if p.objExists(lay) and not p.getAttr(lay+'.v', lock=True):
				safeSetAttr(lay+'.v', value)


	def getReferenceLoaded(self):
		self.referenceLoaded = {}
		for refNode in p.ls(type='reference'):
			try:
				fileRef = p.FileReference(p.referenceQuery(refNode, filename=True))
			except:
				# For example, RuntimeError: Reference node 'sharedReferenceNode' is not associated with a reference file.
				continue
			if fileRef:
				self.referenceLoaded[refNode.name()] = fileRef.isLoaded()

	def restoreReferenceLoaded(self):
		for refNode, loaded in self.referenceLoaded.items():
			if not p.objExists(refNode):
				continue
			if refNode.endswith('sharedReferenceNode'):
				continue

			try:
				refFile = p.FileReference(p.referenceQuery(refNode, filename=True))
			except Exception as err:
				print(err.__class__.__name__, err)
				continue

			print(refNode, loaded, refFile.isLoaded())
			if not loaded and refFile.isLoaded():
				refFile.unload()
			elif loaded and not refFile.isLoaded():
				refFile.load()



if __name__=='__main__':
	self = SceneState()

	self.getDisplayTypes()
	self.hideDisplayTypes()

	state.get()

	ref.isLoaded()
	help(p.loadReference)
	dir(ref)






