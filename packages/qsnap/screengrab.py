import qshot
import qshot.thumbnail
import qshot.loggers2 as loggers
LOG = loggers.getLogger(__name__)

def maya_screengrab(step='', **kwargs):
	# If this is an animation scene, we may be able to figure out which camera
	# to use for snapshot
	#try:
	LOG.nag('imports')
	import qshot.programs.maya.commands as qcm
	import qshot.programs.maya.capture as capture
	import pymel.all as p
	LOG.nag('imports done')
	camera = ''
	shots = qcm.getCurrentShots()
	LOG.nag('%i shots' % len(shots))
	if shots:
		camera = shots[0].currentCamera
		if camera:
			camera = camera.get().name()
			LOG.nag('camera: %s' % camera)

	if not step:
		sceneName = p.sceneName().lower()
		if 'asset' in sceneName:
			if 'model' in sceneName:#hack (of course)
				step = 'model'
			elif 'rig' in sceneName:#hack (of course)
				step = 'rig'
			LOG.nag('step: %s' % step)

	LOG.nag('Start capture (%s)' % capture)
	snop = capture.snap(camera = camera,
	                    compression = 'jpg',
	                    off_screen = True,
	                    width = 999,
	                    height = 999,
	                    camera_options = None,
	                    display_options  =  {'displayGradient': True,
	                                         'background': (0.36,0.36,0.36)},
	                    viewport_options = {'wireframeOnShaded': step=='model',
	                                        'headsUpDisplay': False,
	                                        'imagePlane': step=='look',
	                                        'nurbsSurfaces': True,
	                                        'nurbsCurves': step=='rig',
	                                        'locators': step=='rig',
	                                        'ikHandles': False,
	                                        'joints': step=='rig'},
	                    viewport2_options = None,
	                    **kwargs)
	LOG.debug('Capture done (%s)' % snop)
	return snop

def desktop_screengrab(*x, **xx):
	from qshot.qt import QtGui
	screenGrab = QtGui.QPixmap.grabWindow(QtGui.QApplication.desktop().winId())
	tempfile = qshot.Path().tempdir() / 'qshot_screengrab.png'
	screenGrab.save(tempfile)
	return tempfile


##def screengrab(host_software='', current_file='',
##                use_default_thumbnail=True, **kwargs):
def screengrab(**kwargs):
	if qshot.EXECUTABLE=='maya':
		return maya_screengrab(**kwargs)

##	elif qshot.Path(current_file).ext2 in ('ma','mb') and use_default_software:
##		return qshot.thumbnail.DEFAULT_THUMBNAILS['maya_file']

	else:
		return desktop_screengrab()