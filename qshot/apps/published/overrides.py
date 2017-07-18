

def _override_create_file_manage_actions(self, fnames, **xx):
	import qshot.gui.explorer_widget as mod
	mod._override_create_file_manage_actions # WingIde helper

	funcky_fucker = mod.ex.create_action(self,'Funky Fucker')
	funcky_fucker2 = mod.ex.create_action(self,'CockSucker')

	actions = [funcky_fucker, funcky_fucker2, None]
	return {'actions': actions}

OVERRIDES = {
    '_override_create_file_manage_actions': {
        'execute': 'before',
        'func': _override_create_file_manage_actions
    }
}