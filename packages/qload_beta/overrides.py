from functools import partial

def _override_create_file_manage_actions(self, fnames, **xx):
	if 'qshot-stable' in __file__:
		import qshot.gui.explorer2.explorer_widget as mod
	else:
		import qshot.gui.explorer.explorer_widget as mod

	mod._override_create_file_manage_actions # WingIde helper
	import qshot.qt.spyder.explorer as ex
	widget = self.parent_widget

	emit = widget.signal_subtab_to_parent_2019.emit

	m1 = ex.create_action(self, 'Register File',
	        triggered=lambda *x: emit('register_custom_file', {'files': fnames}))

	m2 = ex.create_action(self,'Do Shat',
	        triggered=lambda *x: emit('Do Shat', {'a': 'yo gabba gabba'}))

	actions = [m1, m2, None]
	return {'actions': actions}
_override_create_file_manage_actions.execute = 'before'


OVERRIDES = {}
for name, x in globals().copy().items():
	if not name.startswith('__') and name not in ('OVERRIDES', 'partial'):
		OVERRIDES[name] = {
			'func': x,
			'execute': getattr(x, 'execute', 'replace')
		}
