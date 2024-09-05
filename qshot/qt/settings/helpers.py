import os, sys, time, datetime as dt
import qshot
from qshot import Path
from qshot import loggers
LOG = loggers.getLogger('qshot.SETTINGS')


def settings_path(group, name, python_version=sys.version_info.major):
	# type: (str, str, str) -> Path
	assert isinstance(python_version, int)
	if group=='demos':
		path_tpl = '%userprofile%/_qshot/settings/qshot3-py{python_version}/{group}/{name}.json'
	else:
		path_tpl = '%userprofile%/_qshot/settings/qshot3-py{python_version}/{group}-{name}.json'

	path = Path(
		path_tpl.format(py_version=sys.version_info.major, **locals())
	).expandvars()

	return path

def get_settings_debugdata(app):
	data = {
		'id': qshot.__id__,
		'id2': qshot.__id2__,
		'id_app': app.id_2018,
		'python': sys.version.split(' ')[0],
		'qshot_version': qshot.__version__,
		'saved': str(dt.datetime.now())
	}
	return data

def _remove_stupid_data(data):
	if 'entitylist_selections' in data:
		LOG.warn('Remove entitylist_selections from saved settings')
		data.pop('entitylist_selections')


def write_all():
	from . import qsettings
	from . import json_settings
	tm = time.time()
	for key in qsettings.QSettingsOverride._cache:
		json_settings.JsonSettings(*key)._saveJsonSettings(
		    qsettings.QSettingsOverride._cache[key], called_by='write_all'
		)
	LOG.debug('write_all finished in {:.2f} seconds'.format(time.time()-tm))

def remove_all():
	from . import json_settings
	json_settings.JsonSettings._cleared_settings = True
	filepath = settings_path('foo', 'foo', 3).parent
	for f in filepath.files():
		f.remove()
