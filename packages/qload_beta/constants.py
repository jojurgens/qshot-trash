IMPORT_FILE             = 'import_file'
REFERENCE_PUBFILE       = 'integrator_reference_pubfile'
LAUNCH_FILE             = 'integrator_launch_file'
CREATE_FILE             = 'create_file'
SAVE_AS                 = 'save_as'
SAVE_SNAPSHOT           = 'save_snapshot'
REMOVE_REFERENCE        = 'remove_reference'
LOAD_REFERENCE          = 'load_reference'
REFERENCE_DEFAULT       = 'reference_default'
UNLOAD_REFERENCE        = 'unload_reference'
REFERENCE_WORKFILE      = 'reference_workfile'
OPEN_FILE               = 'open_file'
REFERENCE_FILE          = 'reference_file'
REGISTER_EXISTING_FILE  = 'register_existing_file'
REGISTER_DEFAULT_FILE   = 'register_default_file'
CREATE_THUMBNAIL        = 'create_thumbnail'
CREATE_VARIATION        = 'create_variation'


class BUGFIX:
	pass_context_to_integrator = 'pass_context_to_integrator'
	pass_filepath_to_integrator= 'pass_filepath_to_integrator'


import qshot as _qshot
MAYA, NUKE, RV, PYTHON, FAKE_MAYA = False, False, False, False, False

if _qshot.EXECUTABLE == 'maya':
	MAYA = True
elif _qshot.EXECUTABLE == 'nuke':
	NUKE = True
elif _qshot.EXECUTABLE == 'rv':
	RV = True
else:
	PYTHON = True
MOCK_MAYA = PYTHON and 'dev' in __file__.lower()
MAYAPY = _qshot.EXECUTABLE=='mayapy'

class QTEMPLATES_KEYS:
	_asset_defaults           = '_asset_defaults'
	_seq_defaults             = '_seq_defaults'
	_shot_defaults            = '_shot_defaults'
	_version_defaults         = '_version_defaults'
	asset_root_name           = 'asset_root_name'
	assetdir                  = 'assetdir'
	asset_configdir           = 'asset_configdir'
	asset_stepdir             = 'asset_stepdir'
	asset_pubdir              = 'asset_pubdir'
	asset_pubdir_src          = 'asset_pubdir_src'
	asset_pubfile             = 'asset_pubfile'
	asset_workdir             = 'asset_workdir'
	asset_workdir_snapshots   = 'asset_workdir_snapshots'
	asset_workfile            = 'asset_workfile'
	asset_output              = 'asset_output'
	default_assetdirs         = 'default_assetdirs'
	default_assetfiles        = 'default_assetfiles'


from copy import deepcopy as _deepcopy
_DEFAULT_THUMBNAIL = {'thumbnail_date': '2016-04-26 17:12:24',
                      'thumbnail_fit': '16:9',
                      'thumbnail_origin': 'bofaa_boffa.png',
                      'thumbnail_path': _qshot.STORAGE + '/animando/misc/placeholders/maya_default_thumbnail_16.9.jpg',
                      'thumbnail_sizes': [(320, 180)],
                      'thumbnail_source': _qshot.STORAGE + '/animando/misc/placeholders/maya_default_thumbnail_1680.png',
                      'thumbnail_source_date': '2016-04-26 17:12:19',
                      'thumbnail_source_dimensions': (1679, 944),
                      'thumbnail_source_filesize': 126.8}
_DEFAULT_THUMBNAIL['thumbnail'] ={
    _k.replace('thumbnail_',''): _v
	for _k, _v  in _DEFAULT_THUMBNAIL.items()
}
_DEFAULT_THUMBNAIL['filmstrip'] = {}
MISSING_FILES_THUMBNAIL = _deepcopy(_DEFAULT_THUMBNAIL)
MISSING_FILES_THUMBNAIL['thumbnail'].update(
    {'imageHeight': 135,
     'path': _qshot.STORAGE + '/animando/misc/placeholders/x.png',
     'sizes': [64, 128, 240, 320, 512, 720]})