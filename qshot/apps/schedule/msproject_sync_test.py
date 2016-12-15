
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
	import msproject_sync_config as appconfig

class Test_MsSyncApp(ms_app.MsSyncApp):
	def build_gui(self):
		self.window = Test_ChangeList(self._parent_widget, self)
		self.window._closed.connect(self.shutdown)
		self.window.signal_command.connect(self.execute_command)

	def load(self, entity_type, project, lazy=True):
		self.tasklist = Test_TaskList('Asset', 'elias', MEGA=self, lazy=True)
		#self.connect()
		self.tasklist.main()
		return self.tasklist


class Test_TaskList(ms_sync.TaskList):
	def __init__(self, *args, **kwargs):
		super(Test_TaskList, self).__init__(*args, **kwargs)
		self.changes = CHANGES

	def connect(self):
		self._app, self._ms_project_file = None, None

	def get_ms_tasks(self, filtered=True, skip_inactive=None):
		self.ms_tasks = dict((t.ms_task_id, t) for t in CHANGES) # eh?
		return self.ms_tasks

	def sync_to_project(self, columns=None, filteredRowsHack=None):
		tm = time.time()
		import qshot.api as api
		print r"""
  .-.     .-.     .-.     .-.     .-.     .-.     .-.     .-.     .-.     .-.
Sched\ulingIs\FunForE\veryone\HeppHep\pHurray\QshotTo\Project\MagicSy\ncing  \
'     `-'     `-'     `-'     `-'     `-'     `-'     `-'     `-'     `-'     `
"""
		columns = columns or [x[1] for x in appconfig.SYNC_COLUMNS]
		taskchanges = odict()
		TASKS = []
		self.savepoint()
		daterstr = dt.datetime.now().strftime('%Y-%m-%d %H.%M.%S')

		changes_by_task = dict((x[1], []) for x in appconfig.SYNC_COLUMNS)
		changes_by_task['all'] = []
		for entry in filteredRowsHack:
			#if entry['qs_key'] not in columns:
			#	continue
##			entry2 = entry.copy()
##			if entry2['ms_key'] in ('ActualWork', 'RemainingWork', 'Work'):
##				entry2['ms_value_old'] = round(entry2['ms_value_old'] / 60 / 7.5, 2)
##				#if entry2['ms_value'] is not None:
##				#	entry2['ms_value'] = round(entry2['ms_value'] / 60 / 7.5, 2)
##				#entry['ms_value_old'] = self.days_to_minutes(entry['ms_value_old'])
			changes_by_task['all'].append(
		        '{qshot_task_name} - {qs_key}: {ms_value_old} > {ms_value}'.format(**entry))
			changes_by_task[entry['qs_key']].append(changes_by_task['all'][-1])

		self._print_changes(changes_by_task)

		for i, entry in enumerate(filteredRowsHack):
			ms_task, ms_key, ms_value = entry['ms_task'], entry['ms_key'], entry['ms_value']
			if ms_key=='Work':
##				ms_value = entry['qs_task'].bid_days + entry['qs_task'].days_adjust
				ms_task.obj.Text10 = 'work:'+str(ms_value)
			if ms_key=='RemainingWork':
				ms_task.obj.Text11 = 'remaining:'+str(ms_value)
##			if ms_key == 'ResourceNames':
##				qs_value
			if ms_key in ('ActualWork', 'RemainingWork', 'Work'):
				ms_value = self.days_to_minutes(ms_value)
			setattr(ms_task.obj, ms_key, ms_value)

		return changes_by_task

			#pikk = ms_task.obj.ActualWork
			#ms_task.obj.__setattr__('ActualWork', 3600)
			#getattr(ms_task, entry[ms_key], qs_value)
##			#for entry in task:
##			if entry['ms_key'] == 'Act':
##				ms_task.Work = entry['qs_value']
##				ms_task.obj.Text11 = daterstr
##				ms_task.obj.Text10 = text
##
##			if i%10 == 0:
##				self.log(3, 'Matched %i of %i properties' % (i+1, len(self.changes)))
##
####				key = entry['qs_key']
####				value = entry['new_value']
####				if key=='users':
####					key = 'artist'
####					if not value:
####						value = []
####					else:
####						value = value
####
####				changeset[key] = value
####			TASKS.append((entry['qs_task'], changeset))
####		for task, changes in TASKS:
####			api.task.update(task,  user_records=self.db_users.values(), commit=False, **changes)
####
####		Task.commit()
####		return 'Updated %i values on %i tasks' \
####		       % (len(self.changes), len(taskchanges))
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
	app = Test_MsSyncApp()
	app.show()
	if _splashscreen:
		_splashscreen.hide()
		_splashscreen.deleteLater()
	app.exec_()