from qshot import loggers
import qshot.config
from .. import QtCore, QtGui
from . import python2
from . import qsettings

LOG = loggers.getLogger('qshot.PREFS.qsettings')

def patchQSettings(keys=None, autoSave=False):
	QtCore._QSettings_original = QtCore.QSettings
	QtCore.QSettings = qsettings.QSettingsOverride

	if keys:
		for groupName in keys:
			if groupName not in qsettings.QSettingsOverride._known_groups_names:
				qshot.RAISE_HELL('Unknown group/name: %s/%s' % groupName)

	if autoSave:
		QtGui.QApplication.instance().aboutToQuit.connect(
			lambda: qsettings.QSettingsOverride.saveOnQuit(keys)
		)
		return True

def connectAboutToQuit(app_name, callback=python2.dump_py2_settings):
	loggers.getLogger('qshot.SETTINGS')._log(
	    loggers.DEBUG,
	    'Connect QApplication.aboutToQuit to %s()' % callback.__name__,
	    None
	)
	QtGui.QApplication.instance().aboutToQuit.connect(
        lambda: callback(app_name)
    )