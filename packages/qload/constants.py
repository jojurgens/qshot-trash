# action/command/hook/integrator/whatev names:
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
PUBLISH                 = 'integrator_publish'
REFERENCE_FILE          = 'reference_file'
REGISTER_EXISTING_FILE  = 'register_existing_file'
REGISTER_DEFAULT_FILE   = 'register_default_file'
CREATE_THUMBNAIL        = 'integrator_create_thumbnail'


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