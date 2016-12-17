
# ------------------------------------------------------------------------------
if __name__=='__main__':
	import os,sys,imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------

import _qshot_core
import qshot
if __name__=='__main__':
	def _show_splashscreen():
		x,y,z, qapp = _qshot_core._init_qt()
		del(x,y,z)
		_splashscreen  = _qshot_core._show_splashscreen('schedule.jpg')
		return qapp, _splashscreen
	qapp, _splashscreen = _show_splashscreen()

if 'schedule' in __file__:
	import msproject_sync as ms_sync
	import msproject_sync_app as ms_app
	import msproject_sync_gui as ms_gui
	import msproject_sync_config as appconfig

class Test_MsSyncApp(ms_app.MsSyncApp):
	def build_gui(self):
		self.window = Test_ChangeList(self._parent_widget, self)
		self.window._closed.connect(self.shutdown)
		self.window.signal_command.connect(self.execute_command)

	def load(self, entity_type, project, lazy=True):
		import msproject_sync
		self.tasklist = Test_TaskList('Asset', 'elias', MEGA=self, lazy=True)
		self.tasklist.connect()

		#if 'qshot-dev' in __file__:
		self.tasklist.main()
		self.tasklist.diff()
		changes = [x for x in self.tasklist.changes]
		"""
		data = [x.__dict__ for x in changes]
		for x in data:
			del(x['qs_task'], x['ms_task'])
			"""
		return changes


class Test_TaskList(ms_sync.MsToQshot):
	def __init__(self, *args, **kwargs):
		super(Test_TaskList, self).__init__(*args, **kwargs)

	def connect(self):
		self._app, self._ms_project_file = None, None

	def get_ms_tasks(self, filtered=True, skip_inactive=None):
		data = appconfig._read_cache('ms_tasks')
		if data is False:
			print 'No cache found. Run the app the normal way to generate one first'
			raise RuntimeError('No cache found')
		return data

class Test_ChangeList(ms_gui.ChangeList):
	showMessages = False



##class Test_MsProject(object):
##	def SelectAll(self):
##		pass
##	@property
##	def ActiveSelection(self):
##		class Tits:
##			Tasks = CHANGES
##		return Tits


CHANGES = [qshot.sdict(**{'atttribute': u'anchor_rusty Priority > priority',
                           'comment': '',
                           'direction': 'to_ms',
                           'entity_type': 'MsSyncEntry',
                           'ms_key': 'Priority',
                           'ms_task_id': 66180,
                           'ms_task_name': u'anchor_rusty',
                           'ms_value': 0L,
                           'ms_value_old': 500,
                           'qs_key': 'priority',
                           'qs_value': 0L,
                           'qshot_task_id': 66180L,
                           'qshot_task_name': u'anchor_rusty_look',
                           'step': u'look'}),
            qshot.sdict(**{'atttribute': u'anchor_rusty RemainingWork > remaining',
                           'comment': '',
                           'direction': 'to_ms',
                           'entity_type': 'MsSyncEntry',
                           'ms_key': 'RemainingWork',
                           'ms_task_id': 65831,
                           'ms_task_name': u'anchor_rusty',
                           'ms_value': 0.0,
                           'ms_value_old': 22.0,
                           'qs_key': 'remaining',
                           'qs_value': 0.0,
                           'qshot_task_id': 65831L,
                           'qshot_task_name': u'anchor_rusty_model',
                           'step': u'model'}),
            qshot.sdict(**{'atttribute': u'anchor_rusty Work > bid/adjust',
                           'comment': '',
                           'direction': 'to_ms',
                           'entity_type': 'MsSyncEntry',
                           'ms_key': 'Work',
                           'ms_task_id': 65831,
                           'ms_task_name': u'anchor_rusty',
                           'ms_value': 0,
                           'ms_value_old': 22.0,
                           'qs_key': 'bid/adjust',
                           'qs_value': 0,
                           'qshot_task_id': 65831L,
                           'qshot_task_name': u'anchor_rusty_model',
                           'step': u'model'}),
            qshot.sdict(**{'atttribute': u'anchor_rusty Priority > priority',
                           'comment': '',
                           'direction': 'to_ms',
                           'entity_type': 'MsSyncEntry',
                           'ms_key': 'Priority',
                           'ms_task_id': 65831,
                           'ms_task_name': u'anchor_rusty',
                           'ms_value': 0L,
                           'ms_value_old': 500,
                           'qs_key': 'priority',
                           'qs_value': 0L,
                           'qshot_task_id': 65831L,
                           'qshot_task_name': u'anchor_rusty_model',
                           'step': u'model'}),
            qshot.sdict(**{'atttribute': u'anchor_rusty Priority > priority',
                           'comment': '',
                           'direction': 'to_ms',
                           'entity_type': 'MsSyncEntry',
                           'ms_key': 'Priority',
                           'ms_task_id': 66210,
                           'ms_task_name': u'anchor_rusty',
                           'ms_value': 0L,
                           'ms_value_old': 500,
                           'qs_key': 'priority',
                           'qs_value': 0L,
                           'qshot_task_id': 66210L,
                           'qshot_task_name': u'anchor_rusty_texture',
                           'step': u'texture'}),
            qshot.sdict(**{'atttribute': u'anchor_shiny Priority > priority',
                           'comment': '',
                           'direction': 'to_ms',
                           'entity_type': 'MsSyncEntry',
                           'ms_key': 'Priority',
                           'ms_task_id': 66181,
                           'ms_task_name': u'anchor_shiny',
                           'ms_value': 0L,
                           'ms_value_old': 500,
                           'qs_key': 'priority',
                           'qs_value': 0L,
                           'qshot_task_id': 66181L,
                           'qshot_task_name': u'anchor_shiny_look',
                           'step': u'look'}),
            qshot.sdict(**{'atttribute': u'anchor_shiny RemainingWork > remaining',
                           'comment': '',
                           'direction': 'to_ms',
                           'entity_type': 'MsSyncEntry',
                           'ms_key': 'RemainingWork',
                           'ms_task_id': 65830,
                           'ms_task_name': u'anchor_shiny',
                           'ms_value': -0.79,
                           'ms_value_old': 0.0,
                           'qs_key': 'remaining',
                           'qs_value': -0.79,
                           'qshot_task_id': 65830L,
                           'qshot_task_name': u'anchor_shiny_model',
                           'step': u'model'}),
            qshot.sdict(**{'atttribute': u'anchor_shiny Work > bid/adjust',
                           'comment': '',
                           'direction': 'to_ms',
                           'entity_type': 'MsSyncEntry',
                           'ms_key': 'Work',
                           'ms_task_id': 65830,
                           'ms_task_name': u'anchor_shiny',
                           'ms_value': 0.133333,
                           'ms_value_old': 0.92,
                           'qs_key': 'bid/adjust',
                           'qs_value': 0.133333,
                           'qshot_task_id': 65830L,
                           'qshot_task_name': u'anchor_shiny_model',
                           'step': u'model'}),
            qshot.sdict(**{'atttribute': u'anchor_shiny Priority > priority',
                           'comment': '',
                           'direction': 'to_ms',
                           'entity_type': 'MsSyncEntry',
                           'ms_key': 'Priority',
                           'ms_task_id': 65830,
                           'ms_task_name': u'anchor_shiny',
                           'ms_value': 0L,
                           'ms_value_old': 500,
                           'qs_key': 'priority',
                           'qs_value': 0L,
                           'qshot_task_id': 65830L,
                           'qshot_task_name': u'anchor_shiny_model',
                           'step': u'model'}),
            qshot.sdict(**{'atttribute': u'anchor_shiny Priority > priority',
                           'comment': '',
                           'direction': 'to_ms',
                           'entity_type': 'MsSyncEntry',
                           'ms_key': 'Priority',
                           'ms_task_id': 66211,
                           'ms_task_name': u'anchor_shiny',
                           'ms_value': 0L,
                           'ms_value_old': 500,
                           'qs_key': 'priority',
                           'qs_value': 0L,
                           'qshot_task_id': 66211L,
                           'qshot_task_name': u'anchor_shiny_texture',
                           'step': u'texture'})]

if __name__=='__main__':
	ms_app
	app = Test_MsSyncApp()
	app.show()
	if _splashscreen:
		_splashscreen.hide()
		_splashscreen.deleteLater()
	app.exec_()