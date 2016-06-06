import os
from _dependencies.qpath import Path
import qconfig.sites.qvisten.main as main
#import qconfig.script_paths

# ------------------------------------------------------------------------------
# PROGRAM/SCRIPT PATHS
maya_version = '2011'
'''Default Maya version. This should be project specific.'''

maya_root      = os.environ.get('SYSTEMDRIVE') + '/Program Files/Autodesk/Maya%s'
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

def get_app(application, **kwargs):
	# TODO: Project overrides? Version overrides!

	if application=='maya':
		raise ValueError('Please specify mayabatch or mayarender for the application path')
	if application not in app_paths:
		raise ValueError('No application path has been defined for ' + application)

	exe = app_paths[application]

	if '%s' in exe:
		version = kwargs.get('app_version',{}).get(application)
		if not version and 'maya' in application: # allow using 'maya' rather than mayabatch/mayarender
			version = kwargs.get('app_version',{}).get('maya')

		if not version:
			version = app_versions.get(application)
		if not version:
			raise ValueError('No application version has been defined for ' + application)
		exe = exe % version
	return Path(exe)