import os, sys, time

# dont catch Exceptions when dev. We catch everything in the release version, to
# ensure that Nuke actually starts.
USERNAME = os.getenv('USERNAME', os.getenv('USER'))
DEV = USERNAME=='jo'
LOG_LEVEL = 0#[0,2][DEV]


try:
	import qshot.loggers as _loggers
	_logname = _loggers.get_logname(__file__)
	DEBUG = _loggers.register_logger(_logname).debug
	DEBUG2 = lambda x: x
except:
	DEBUG = DEBUG2 = lambda x: x

if 'nuke' in sys.executable.lower():
	import nuke
else:
	class DummyNuke(object):
		NUKE_VERSION_MAJOR = 9
		_addOnScriptLoad = []
		_pluginAddPath = []
		env = {'gui': True}
		def addOnScriptLoad(self, x):
			self._addOnScriptLoad.append(x)
		def pluginPath(self):
			return []
		def pluginAddPath(self, x):
			self._pluginAddPath.append(x)
	nuke = DummyNuke() # probably debugging outside Nuke

def log2(level, message):
	if level <= LOG_LEVEL:
		f_code = sys._getframe(1).f_code
		linenum = str(f_code.co_firstlineno).rjust(2)
		print ('[nuke startup] - init_plugons.py %s: %s' % (linenum, message))


#nuke.pluginAddPath('./rvnuke')
nuke.pluginAddPath('./gizmos' )
nuke.pluginAddPath('./ToolSets' )


def timing(func):
	def wrapper(*args, **kw):
		tm = time.time()
		class_functionName = func.func_name
		res = func(*args, **kw)
		DEBUG2('Loaded %s in %s sec' % (func.func_name, round(time.time()-tm, 3)))
		return res
	return wrapper

@timing
def install_video_copilot():
	'''Install the menuItem for Video Copilot, and set OPTICAL_FLARES_PRESET_PATH
	environment variable. This is only done if OPTICAL_FLARES_LICENSE_PATH is
	already set on the machine'''
	DEBUG('Set OpticalFlares plugin path')

	if nuke.env['gui']:
		if nuke.NUKE_VERSION_MAJOR == 7:
			DEBUG2('OpticalFlares for Nuke 7 loading')
			nuke.pluginAddPath('S:/pipeline/plugins/nuke_plugins_7.0/OpticalFlares')
		if nuke.NUKE_VERSION_MAJOR == 8:
			DEBUG2('OpticalFlares for Nuke 8 loading')
			nuke.pluginAddPath('S:/pipeline/plugins/nuke_plugins_8.0/OpticalFlares')
		if nuke.NUKE_VERSION_MAJOR == 9:
			DEBUG2('OpticalFlares for Nuke 9 loading')
			nuke.pluginAddPath('S:/pipeline/plugins/nuke_plugins_9.0/OpticalFlares')
		os.environ['OPTICAL_FLARES_LICENSE_PATH'] = 'S:/pipeline/programfiles/opticalflares_license'

	else:
		if nuke.NUKE_VERSION_MAJOR == 7:
			DEBUG2('OpticalFlares for Nuke 7 RENDER loading')
			nuke.pluginAddPath('S:/pipeline/plugins/nuke_plugins_7.0/OpticalFlares/Render')
		if nuke.NUKE_VERSION_MAJOR == 8:
			DEBUG2('OpticalFlares for Nuke 8 RENDER loading')
			nuke.pluginAddPath('S:/pipeline/plugins/nuke_plugins_8.0/OpticalFlares/Render')
		if nuke.NUKE_VERSION_MAJOR == 9:
			DEBUG2('OpticalFlares for Nuke 9 RENDER loading')
			nuke.pluginAddPath('S:/pipeline/plugins/nuke_plugins_9.0/OpticalFlares/Render')
		os.environ['OPTICAL_FLARES_LICENSE_PATH'] = 'S:/pipeline/programfiles/opticalflares_license/render'

	# enable logging by setting this to true
	os.environ['OPTICAL_FLARES_VERBOSE_CONSOLE'] = 'true'

	# this is the path where we store the presets and texture files
	os.environ['OPTICAL_FLARES_PRESET_PATH'] = 'T:/assetLibrary/nuke/OpticalFlares'

	if not os.getenv('OPTICAL_FLARES_PRESET_PATH'):
		print '\nSetting  VideoCopilot environment variable.\nThis may take a few seconds\n'
		os.system(r'setx  OPTICAL_FLARES_PRESET_PATH T:\assetLibrary\nuke\OpticalFlares')

if DEV:
	install_video_copilot()
else:
	try:
		install_video_copilot()
	except Exception as err:
		print 'Setting OpticalFlares plugin path failed'

@timing
def install_bokeh():
	DEBUG('Installing Bokeh')
	if nuke.NUKE_VERSION_MAJOR == 7:
		DEBUG2('Bokeh for Nuke 7 loading')
		nuke.pluginAddPath('S:/pipeline/plugins/nuke_plugins_7.0/bokeh')
	if nuke.NUKE_VERSION_MAJOR == 8:
		DEBUG2('Bokeh for Nuke 8 loading')
		nuke.pluginAddPath('S:/pipeline/plugins/nuke_plugins_8.0/bokeh')
	if nuke.NUKE_VERSION_MAJOR == 9:
		DEBUG2('Bokeh for Nuke 9 loading')
		nuke.pluginAddPath('S:/pipeline/plugins/nuke_plugins_9.0/bokeh')

	os.environ['peregrinel_LICENSE'] = '5053@qLicense'
	#nuke.load("pgBokeh")

if DEV:
	install_bokeh()
else:
	try:
		install_bokeh()
	except Exception as err:
		print 'Setting Bokeh plugin path failed'

@timing
def install_j_ops():
	DEBUG('Installing J_Ops')
	if USERNAME.startswith('hdfhssauff'):
		print 'NO J-OPS FOR YOU, BITCH'
		return

	if nuke.NUKE_VERSION_MAJOR == 7:
		DEBUG2('J_Ops for Nuke 7 loading')
		nuke.pluginAddPath('S:/pipeline/plugins/nuke_plugins_7.0/J_Ops')
	if nuke.NUKE_VERSION_MAJOR == 8:
		DEBUG2('J_Ops for Nuke 8 loading')
		nuke.pluginAddPath('S:/pipeline/plugins/nuke_plugins_8.0/J_Ops')
	if nuke.NUKE_VERSION_MAJOR == 9:
		DEBUG2('J_Ops for Nuke 9 loading')
		nuke.pluginAddPath('S:/pipeline/plugins/nuke_plugins_9.0/J_Ops')

	for path in nuke.pluginPath():
		if os.path.exists(os.path.normpath(path+"/J_Ops/py")):
			DEBUG2('sys.path.append J_Ops 1')
			sys.path.append(path+"/J_Ops/py")
		if os.path.exists(os.path.normpath(path+"/../J_Ops/py")):
			DEBUG2('sys.path.append J_Ops 2')
			sys.path.append(path+"/py")
		if os.path.exists(os.path.normpath(path+"/../J_Ops/ndk")):
			DEBUG2('sys.path.append J_Ops 3')
			nuke.pluginAddPath(path+"/ndk")
		if os.path.exists(os.path.normpath(path+"/../J_Ops/icons")):
			DEBUG2('sys.path.append J_Ops 4')
			nuke.pluginAddPath(path+"/icons")

if DEV:
	install_j_ops()
else:
	try:
		install_j_ops()
	except Exception as err:
		print 'Setting J_Ops plugin path failed'

##try:
##	nuke.pluginAddPath(r'S:\pipeline\qscripts\qscripts_current\qscripts\apps\nuke\geo_tools')
##except Exception as err:
##	print repr(err)

##print '-'*80
##print 'FINISHED LOADING THE GODDAMN PLUGIN SCRIPT'
##print 'SYS PATH:'
##print '\t' + '\n\t'.join(sys.path)
##print '\n\nENV:'
##for k,v in os.environ.items():
##	print '\t'+k.ljust(30)+v

