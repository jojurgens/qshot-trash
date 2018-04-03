QLOAD_SHOW_SHOTS = False
API_REORGANIZE = False



## Try to load api and stuff without having to import gui config. Causing pain in Py3
#_IMPORT_GUICONFIG = True


WARNINGS   = {'api': False}
EXCEPTIONS = {'api': False}
PRINTING   = {'disabled': True,
              'build_main_gui': False,
              'create_filmstrip': False,
              'create_thumbnails': False,
              'create_thumbnails_detailed': False}

KNUTSEN_FIX_SHOT = ['NEW SHOT','Anim','Comp', 'Slowdown', 'Speedup','Hold', 'Edit','Ignore']
NO_VALUE = -666.12345 # sometimes we want to use None, '' or 0; so test against this
NO_VALUE_WHY = NO_VALUE


SIDEBAR_SHOW_SETTINGS_AS_TOOLTIP = False