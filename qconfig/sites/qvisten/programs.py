import os
from _dependencies.qpath import Path
import qconfig.sites.qvisten.main as main
#import qconfig.script_paths

# ------------------------------------------------------------------------------
# PROGRAM/SCRIPT PATHS
maya_version = '2011'
'''Default Maya version. This should be project specific.'''

maya_root      = os.environ['SYSTEMDRIVE'] + '/Program Files/Autodesk/Maya%s'
maya_exe       = maya_root +'/bin/maya.exe'
mayabatch_exe  = maya_root +'/bin/mayabatch.exe'
mayarender_exe = maya_root +'/bin/mayabatch.exe'

rv_root = qconfig.main.programfiles + '/rv/rv-win32-x86-3.10.10'
rv = rv_root + '/bin/rv.exe'
rvio = rv_root + '/bin/rv.exe'

python_64 = r'c:\Python26_x64\python.exe'

arnold_submit_py = r'S:\scripts\rkScripts\rkScripts\python\qArnold\qArnoldRender.py'


##app_paths = {
##    'mayabatch': maya_root + '/bin/mayabatch.exe',
##    'mayarender': maya_root + '/bin/Render.exe',
##    'rvio': 'S:\\scripts\\rv\\rv-win32-x86-%s\\bin\\rvio.exe',
##    'arnold_submit_py': r'S:\scripts\rkScripts\rkScripts\python\qArnold\qArnoldRender.py',
##    'python_64': r'c:\Python26_x64\python.exe'
##}
##
app_versions = {
    'maya': 2011,
    'rvio': '3.10.10'
}

def get_app(app, **kwargs):
	# TODO: Project overrides? Version overrides!

	if app=='maya':
		raise ValueError('Please specify mayabatch or mayarender for the application path')
	if app not in app_paths:
		raise ValueError('No application path has been defined for ' + app)

	exe = app_paths[app]

	if '%s' in exe:
		version = kwargs.get('app_version',{}).get(app)
		if not version and 'maya' in app: # allow using 'maya' rather than mayabatch/mayarender
			version = kwargs.get('app_version',{}).get('maya')

		if not version:
			version = app_versions.get(app)
		if not version:
			raise ValueError('No application version has been defined for ' + app)
		exe = exe % version
	return Path(exe)