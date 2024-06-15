"""
`QSettingsOverride` overrides `QtCore.QSettings` in order to save Qt
preferences as json instead of default `QSettings` format. The latter uses
pickle and so has limited compatibility between different Python versions.

This is NOT a complete replacement for Qt's QSettings - only the parts
used by Qshot. It provides most of the main methods found on
`QtCore.Qsettings` for accessing and modifying settings, such as
`beginGroup()`, `endGroup()`, `clear()`, `remove()`, `allKeys()`,
`value()`, `setValue()`, `remove()`, etc

In most cases, preferences will initially have been saved using separate
functionality in Python 2 to `%userprofile%\_qshot\settings\qshot-py27`.
The first time Qshot runs under Python 3 and this custom implementation of
QSettings is used, it reads the existing Python 2/PyQ4 preferences from
there. If no such files exist, it will just return a limited set of
default preferences. From then on, files are saved to a Python 3 folder
that is separate from the Python 2 version of Qshot.

On startup, the launcher will call `qshot.qt.settings.patchQSettings()`, which
replaces `QtCore.QSettings` with `QSettingsOverride`. QSettingsOverride
reads all settings from the json files and stores them in a cache.

While running the application, when ever the code accesses standard
methods like `QSettings.value()`, `Qsettings.setValue()`, etc, the
corresponding methods on `QSettingsOverride` will be used instead,
returning or updating the cached values that were initially read from the
json files.

When the application is closed, the`qshot.qt.settings.QSettingsOverride.saveOnQuit`
method is called by the `QApplication.instance().aboutToQuit` signal, at
which point the cached settings values on `QSettingsOverride` are saved to
the json files.

When saving, the settings are saved to `%userprofile%\_qshot\settings\qshot-3.0-py3`.

Currently, settings are saved to several files. This is because Qshot has
used several different groups/names for storing QSettings over the years.
This will be cleaned once the move to Python 3 and the new json-based
preferences system is completely done - but for now, we're keeping
thing as they are to maximize compatibility.
"""
import sys as _sys
from .setup import patchQSettings, connectAboutToQuit
from .python2 import dump_py2_settings
from .helpers import get_settings_debugdata
from .qsettings import QSettingsOverride, getQSettings, allKeysValues
from .json_settings import JsonSettings

_dev = 'dev' in __file__.lower() and 'master' not in __file__

PY2_DUMP_ON_QUIT = _sys.version_info.major==2
PY2_BACKUP_COMMAND = PY2_DUMP_ON_QUIT
OVERRIDE_QSETTINGS = _sys.version_info.major==3
SIMPLIFIED_LOAD = True
ASSERT_ALL_KEYS_VALUES = SIMPLIFIED_LOAD

if 0:
	import qshot.qt, qshot.core.preferences, qshot.gui.main_config, qshot.gui.misc, qshot.gui.manage, qshot.qt.qsettings
	import qload.launch

	# When running in Python 3 and OVERRIDE_QSETTINGS is True, the following
	# launchers will initiate the saving of settings:
	qshot.gui.manage.launch()
	qshot.apps.qclock.__main__.run()
	qload.launch()

	# by calling:
	qshot.qt.settings.patchQSettings()

	# which replaces QtCore.QSettings with
	qshot.qt.settings.qsettings.QSettingsOverride




	qshot.gui.main.QshotWindow.saveWindowSettings # calls app.preferences2018.save_preferences
	qshot.core.preferences.Preferences.save_preferences

	qshot.core.preferences.QtSettings.saveAppPrefs
	qshot.gui.main_config.GuiConfig.get_saved_settings