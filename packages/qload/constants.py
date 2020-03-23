class HOOKS:
	import_file             = 'integrator_import_file'
	reference_pubfile       = 'integrator_reference_pubfile'
	launch_file             = 'integrator_launch_file'
	create_file             = 'integrator_create_file'
	save_as                 = 'integrator_save_as'
	save_snapshot           = 'integrator_save_snapshot'
	remove_reference        = 'integrator_remove_reference'
	load_reference          = 'integrator_load_reference'
	reference_default       = 'integrator_reference_default'
	unload_reference        = 'integrator_unload_reference'
	reference_workfile      = 'integrator_reference_workfile'
	open_file               = 'integrator_open_file'
	publish                 = 'integrator_publish'
	reference_file          = 'integrator_reference_file'
	register_existing_file  = 'register_existing_file'
	register_default_file   = 'register_default_file'
	create_thumbnail        = 'integrator_create_thumbnail'

class BUGFIX:
	pass_context_to_integrator = 'pass_context_to_integrator'
	pass_filepath_to_integrator= 'pass_filepath_to_integrator'


import qshot as _qshot
MAYA, NUKE, RV, PYTHON, FAKE_MAYA = False, False, False, False, False
_FAKE_MAYA = _qshot.DEV
MAYA_VERSION = None

if _qshot.EXECUTABLE == 'maya':
	MAYA = True
	import maya.mel
	MAYA_VERSION = maya.mel.eval('getApplicationVersionAsFloat()')
elif _qshot.EXECUTABLE == 'nuke':
	NUKE = True
elif _qshot.EXECUTABLE == 'rv':
	RV = True
else:
	PYTHON = True
	MAYA_VERSION = 2019
MOCK_MAYA = PYTHON and 'dev' in __file__