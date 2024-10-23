
# Qshot doesn't normally use the Studio package, so each time one
# of these commands are run, we will init a temporary studio
# environment in order to import required modules from their
# default locations.
import sys, six
from studio.environment.temp_env import StudioEnv
from qshot import api2
from qshot.qt import QtWidgets as Qtw
def catch_errors_with_dialog(func):
	def wrapper(*args, **kwargs):
		try:
			return func(*args, **kwargs)
		except:
			parent = kwargs.get('parent')
			if not parent and args and isinstance(args[0], Qtw.QWidget):
				parent = args[0]
			if parent:
				import qshot.lib.qdebug.widgets
				qshot.lib.qdebug.widgets.showTracebackDialog(parent)
			else:
				six.reraise(*sys.exc_info())
	return wrapper

@catch_errors_with_dialog
def write_qshot_metadata(shots, parent=None):
	# type: (list[dict]) -> list[str]
	with StudioEnv('houdini', shots[0]['project']['code']):
		import qsd.builders.metadata.write_qshot_metadata as write # type: ignore
		filepaths = []
		for s in shots:
			shot_outfiles = write.write_data(s['code'])
			filepaths.extend(shot_outfiles)
		return filepaths

@catch_errors_with_dialog
def write_usd_metadata(projectcode, houdini_data, qsd_version='', parent=None):
	# Not in use yet
	with StudioEnv('houdini', projectcode):
		import qsd.builders.metadata.write_usd_metadata as wum # type: ignore
		filepaths = wum.write_data('cfx', houdini_data)
		return filepaths

@catch_errors_with_dialog
def reference_usd_asset(*args, **kwargs):
	try:
		from qsd.tools.maya.reference_usd_asset import reference_usd_asset
	except:
		with StudioEnv('houdini', 'foo'):
			from qsd.tools.maya.reference_usd_asset import reference_usd_asset
	return reference_usd_asset(*args, **kwargs)

@catch_errors_with_dialog
def version_info(parent=None):
	if sys.version_info==2:
		raise EnvironmentError('Python 3 only')
	with StudioEnv('houdini', 'foo'):
		import qsd
		return qsd.version_info()