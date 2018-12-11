import subprocess
import qshot
from qshot import Path
MAYA_EXECUTABLE = r'C:\Program Files\Autodesk\Maya2018\bin\maya.exe' # move to some central config

def _get_maya_bats(dev=False):
	studiodir = r'S:\pipeline\qscripts\studio\studio_1.0-dev\studio'
	import imp
	mayaversions = imp.load_module('qtray_maya_versions',
	                               *imp.find_module('qtray_maya_versions', [studiodir]))
	return dict((x['projectname'],x) for x in mayaversions.MAYA_VERSIONS2
	            if x!='-' and x['env']=='master')


def launch_mayafile(project, filepath, error_callback=None, execute=True):
	"""Launch given Maya file in the correct environment, as defined in
	S:\pipeline\qscripts\studio\studio_1.0\studio\qtray_maya_versions.py"""
	def handle_error(text):
		if error_callback:
			error_callback(text)
		else:
			raise Exception(text)

	batfiles = _get_maya_bats()
	if isinstance(project, basestring):
		projectname = project
	else:
		projectname = project['code']
	entry = batfiles.get(projectname)

	if entry:
		executable = entry['startfile']
	else:
		executable = MAYA_EXECUTABLE

	if not Path(executable).exists():
		return handle_error("Could not find executable '%s'" % executable)
	if not Path(filepath).exists():
		return handle_error("Could not find file '%s'" % filepath)
	if ' ' in filepath:
		return handle_error("File path contains spaces:'%s'" % filepath)

	command = '%s -file %s ' % (executable, filepath)
	if execute:
		subprocess.Popen(command)
	return command

## question = QtGui.QMessageBox.question(self,
##                   'Load Maya File' + ['','2323d'][CONFIG.LOCATE],
## 		        'Maya MB files should never be altered.\nDo you want to reference it into the current scene instead?',
##                 QtGui.QMessageBox.No | QtGui.QMessageBox.Yes,
##                 QtGui.QMessageBox.Yes)
"""
Maya Flags:
-v                       prints the product version and cut number
-batch                   for batch mode
-prompt                  for interactive non-gui mode
-proj [dir]              look for files in the specified project dir
-command [mel command]   runs the specified command on startup
-file [file]             opens the specified file
-script [file]           sources the specified file on startup
-log [file]              copies stdout and stderr messages to the specified file
-hideConsole              hide Console Window
                             (use complete file name)
-recover                 recover the last journal file
                             (use 'Render -help' for more options)
-optimizeRender [file] [outfile]
                         optimize maya file efficient for rendering
                             purposes, and put result in outfile
                             (use 'maya -optimizeRender -help' for more options)
-archive [file]          displays a list of files required to archive the specified scene
-noAutoloadPlugins       do not auto-load any plug-ins.
-3                       enable Python 3000 compatibility warnings
-help                    prints this message
"""

if __name__=='__main__':
	from qshot.qt.QtGui import QMessageBox, QApplication
	app = QApplication([])
	launch_mayafile('kutoppen', r"S:\pipeline\qshot_test_projects\test_project\asset\char\benny\sphere - Copy.mb",
	                error_callback = lambda x: QMessageBox.information(None, 'Error', x.replace('\\','/'), QMessageBox.Ok))
	app.exec_()
