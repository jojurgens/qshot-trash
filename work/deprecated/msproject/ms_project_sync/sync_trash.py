from __future__ import print_function
from __future__ import division
from qshot.qsix import basestring
from qshot.qsix import unicode
from qshot.qsix import map2
from qshot.qsix import range2

# ------------------------------------------------------------------------------

##import qshot.sql.events
##qshot.sql.events.NO_EVENTS = False

##def query_callback(statement_str, statement, parameters, result):
##	statement_str

##import qshot.sql.session
##qshot.sql.session.ECHO = True
##QUERIES = qshot.sql.session.QUERIES
##qshot.sql.session.QUERY_CALLBACK = query_callback

# ------------------------------------------------------------------------------
##TEXT_FIELDS = {
##    'QshotName': 'Text26'
##}

#def _get_users():




# Note to self about avoiding unicode errors. Not an issue here, as long as we use latin1
##from HTMLParser import HTMLParser
##parser = HTMLParser()
##name = unicode.encode(entry['qshot_task_name'], errors='xmlcharrefreplace')
##name = parser.unescape(name)
#name = unicode.encode(entry['qshot_task_name'], errors='replace')

class TaskList(object):
	def main(self):

		# match up with task records
		self.matches, self.orphans_ms, self.orphans_db = self.match_tasks()
		self
##		# not in use yet
##		self.orphans_db_by_step = {}
##		self.orphans_ms_by_step = {}
##		self.orphans_db_xomt = dict((t.code, t) for t in self.orphans_db.values() if t.status!='omt')
##		self.orphans_db_xomt_usr = dict(((t.code,t.usernames), t) for t in self.orphans_db.values() if t.status!='omt')
##		for code, task in self.orphans_db.items():
##			self.orphans_db_by_step.setdefault(task.step, [])
##			if task.status!='omt':# or task.asset.type==1:
##				self.orphans_db_by_step[task.step].append(task.code)
##		for code, task in self.orphans_ms.items():
##			self.orphans_ms_by_step.setdefault(task.step, [])
##			self.orphans_ms_by_step[task.step].append(code)

	# @appconfig.cache - caching is disabled - we need to fetch ALL required columns from ms for that to work
	def get_ms_tasks(self, filtered=True, skip_inactive=appconfig.SKIP_INACTIVE):
		tm = time.time()
		self.log(1, 'Find Ms tasks')
		#if appconfig.USE_CACHE:
		#	data = appconfig._read_cache('ms_tasks')
		#	if data is not False:
		#		return data

	def get_ms_tasks(self, filtered=True, skip_inactive=appconfig.SKIP_INACTIVE):
		message = 'Found %i Ms tasks in %s seconds' % (len(ms_tasks), round(time.time()-tm, 1))
		self.log(1, message)
##		self.get_all_fuckers(ms_tasks)
		return ms_tasks

##	def get_all_fuckers(self, tasks):
##		for t in tasks.values():
##			name = t.obj.Name + '_' + t.obj.Text4
##			for c in COLUMNS:
##				print name, c, ' - ', getattr(t.obj, c)

class MsToQshot(TaskList):


	def savepoint(self):
		def _do_save():
			pickleable = []
			for change in self.changes:
				entry = change.copy().__dict__
				del(entry['comment'])
				entry['qs_task'] = entry['qs_task'].id
				#if not getattr(entry['ms_task'], '_PICKLED'):
				#	entry['ms_task'] = entry['ms_task'].get('Guid')
				entry['ms_task'] = entry['ms_task'].qs_id
				pickleable.append(entry)

			import pprint
			if not getattr(self.changes[0]['ms_task'], '_PICKLED', None):
				fullname = Path(self.active_project.FullName)
				modified = fullname.modified().format('%Y-%m-%d_%H.%M.%S')
				savepoint = Path(fullname.parent, 'savepoints',
					             fullname.stem + '_' + modified + '.py')
			else:
				savepoint = Path(Path(__file__).parent, 'savepoints/piss.py').append_date(now=True)

			savepoint.write('import datetime\n\nTASKS = '+pprint.pformat(pickleable))
			print(savepoint)
			self._log.info('Wrote savepoint to %s' % savepoint)

		if 'qshot-dev' in __file__:
			_do_save()
		else:
			try:
				_do_save()
			except:
				warnings.warn('Savepoint error: %s' % repr(err))
		#	print 'SAVEPOINT ERROR', err


	_log = _loggers.register_logger(_LOGNAME+'.MsToQshot')
	def diff(self, columns=None, error_callback=None):
		# ...
		if 1:
			if 1:
				for direction, datatype, qs_key, ms_key, x, xx in SYNC_COLUMNS:
					if datatype != 'int':
						continue
					result = self._do_attr(datatype, ms_task, ms_key,
					                       qs_task, qs_key, error_callback)
##					if not result:
##						break_ = True
##						break

				### set duration
				##start = dt.datetime.strptime(ms_task['Start'], DATE_FORMAT)
				##end   = dt.datetime.strptime(ms_task['End'], DATE_FORMAT)
				##duration =  (end - start).seconds / 60.0 / 60.0
				##prinxt ms_task['Title'], ms_task['Effort'], duration
				##
				##if duration != qs_task.duration:
				##	self.changes.append({'qs_task': qs_task,
				##                    'omni_ms_task': ms_task,
				##                    'direction': 'ms>db',
				##                    'ms_task_name': ms_task['Title'],
				##                    'ms_key': 'Effort',
				##                    'qs_key': 'duration',
				##                    'old_value': qs_task.duration,
				##                    'new_value': duration
				##                    })
			self.changes = sorted(self.changes,
			                      key=lambda x: (x.qs_task.code.lower(), x.qs_key))
##		for i, change in enumerate(self.changes):
##			change['i'] = i

##		# some extra debug stuff
##		for c in self.changes:
##			c['messages'] = 'JJHJJHJHJHJHJHJ'
####			('' if (c['qs_value'] == c['ms_value']
####			                              or c['qs_key']=='usernames')
####			                       else 'FUCK')

		if appconfig.USE_CACHE \
		   and not any([hasattr(x, '_PICKLED') for x in self.ms_tasks.values()]):
			appconfig._save_cache('ms_tasks', self.ms_tasks)
##		for c in self.changes:
##			print c['ms_task'].code, c['qs_task'].code


	def _do_attr(self, datatype, task_ms, ms_key, task_qs, qs_key, error_callback):
		def do_it():
			#t1 = '   '
			#t2 = '%s%s%s: ' % (t1, t1, qs_key)
			debug, info, nag, nag2 = self._log.debug, self._log.info, self._log.nag, self._log.nag2
			nag(t1+'%s/%s sync' % (qs_key,ms_key))
			direction = 'to_ms'
			STRIP_IF_OTHER_SIDE_EMPTY = True

			if qs_key == 'users':
				raise Exception("qs_key == 'users'")

			if qs_key=='bid/adjust':
				bid = task_qs.bid_days or 0
				adj = task_qs.days_adjust or 0
				QS_VALUE = bid + adj
				#nag(t2+'qs bid/adjust = qs.bid + qs.adj (%i+%i=%i)' % (bid, adj, QS_VALUE))
				nag2(t2+'qs bid/adjust: %i+%i=%i' % (bid, adj, QS_VALUE))
			else:
				QS_VALUE = task_qs[qs_key]#

			#if ms_key=='Work':
			#	ms_value = task_ms.work_days
			#else:
			ms_value     = task_ms[ms_key]
			ms_value_old = ms_value
			MS_VALUE3 = ms_value

			##if ms_value == '':
			##	ms_value = None

##			if ms_value in (0, '') and QS_VALUE==None:
##				##self._same[qs_key][task_qs.code] = (ms_value, QS_VALUE)
##				nag(t2+'qs==ms, skip')
##				return

##			if (ms_value in ('', None) and QS_VALUE in ('', None):
##			    nag('qs/ms=None, skip')
##			    return
##			elif QS_VALUE == ms_value
##			   or (ms_value in ('', None) and QS_VALUE in ('', None)\
##			   or (ms_value==None and QS_VALUE==''):
##				nag('qs==ms')
##				self._same[qs_key][task_qs.code] = (ms_value, QS_VALUE)
##				return

			if QS_VALUE in (None, '') and appconfig.SKIP_IF_QS_EMPTY:
				nag(t2+'skip empty qs')
				return
			if ms_value in (None, '') and appconfig.SKIP_IF_MS_EMPTY:
				nag(t2+'skip empty ms')
				return


			if qs_key=='id':
				# we dont need to sync task id, do we?
				return


			change =  {'atttribute':      '%s %s > %s' % (task_ms.Name,ms_key,qs_key),
				       'entity_type':     'MsSyncEntry',
				       'ms_task_name':    task_ms.Name,
				       'ms_task_id':      task_ms.qs_id,
				       'qshot_task_name': task_qs.code,
				       'qshot_task_id':   task_qs.id,
				       'direction':       direction,
				       'step':            task_qs.step,
				       'qs_task':         task_qs,
				       'ms_task':         task_ms,
				       'ms_key':          ms_key,
				       'qs_key':          qs_key,
				       'comment':         ''}


			##if qs_key=='prority' and QS_VALUE == 0 and appconfig.SKIP_EMPTY:
			##	return
##
##			if QS_VALUE == ms_value\
##			   or (ms_value=='' and QS_VALUE==None)\
##			   or (ms_value==None and QS_VALUE==''):
##				nag('qs==ms')
##				self._same[qs_key][task_qs.code] = (ms_value, QS_VALUE)
##				return



			# compare dates regardless of timezone haaaaack
			if isinstance(QS_VALUE, dt.datetime) or isinstance(ms_value, dt.datetime):
				if isinstance(QS_VALUE, dt.datetime):
					QS_VALUE = QS_VALUE.strftime('%Y-%m-%d %H:%M:%S')

				if isinstance(ms_value, dt.datetime):
					ms_value = ms_value.strftime('%Y-%m-%d %H:%M:%S')



##			elif qs_key == 'usernames':
##				if ms_value=='False':
##					ms_value = ''
##				user = self._sync_users(direction, ms_value, task_qs, QS_VALUE)
##				if isinstance(user, int):
##					return
##				else:
##					ms_value = user
##			else:
##				ms_value = QS_VALUE


			elif qs_key == 'usernames':
				if ms_value=='False':
					MS_VALUE3 = ''
				change['users_resolved'] = True
				if ms_value:
					userentity = self._users['by_ms_name'].get(ms_value.lower())
					if userentity:
						MS_VALUE3 = userentity
						change['MS_VALUE3_display'] = '<%s>' % userentity.ms_project_name
						nag2(t2+'ms user: %s' % change['MS_VALUE3_display'])
					else:
						self._unresolved['ms_user'].append(ms_value)
						MS_VALUE3 = u'<error resolving %s>' % ms_value
						change['MS_VALUE3_display'] = MS_VALUE3
						change['users_resolved'] = False
						debug(t1+'Resolve error - ms user: %s' % ms_value)

				else:
					nag(t2+'ms user: None')
					change['MS_VALUE3_display'] = ''

				if QS_VALUE:
					userentity = self._users['by_shortname'].get(QS_VALUE.lower())
					if userentity:
						QS_VALUE = userentity
						change['qs_value_display'] = '<%s>' % userentity.shortname
						nag2(t2+'qs user: %s' % change['qs_value_display'])
					else:
						self._unresolved['qs_user'].append(QS_VALUE)
						QS_VALUE = u'<resolve error: %s>' % QS_VALUE
						change['qs_value_display'] = '<%s>' % QS_VALUE
						change['users_resolved'] = False
						debug(t1+'Resolve error - qs user: %s' % QS_VALUE)

				else:
					nag(t2+'qs user: None')
					change['qs_value_display'] = ''

				if  not change['users_resolved']:
					nag(t2+"unresolved users, skipping")
				elif ms_value != QS_VALUE:
					debug(t1+"qs/ms users are different: '%s'/'%s'" % (change['MS_VALUE3_display'],
					                                                 change['qs_value_display']))
				else:
					nag(t2+"qs/ms users are same")

				#user = self._sync_users(direction, ms_value, task_qs, QS_VALUE)


	##		# hackadoodledey
	##		if ms_value==u'Morten Øverlie':
	##			raise Exception('Morten Overlie')
	##		if ms_value==u'Øyvind Tangseth':
	##			raise Exception('Oyvind Tangseth')

			if qs_key == 'usernames':
				if MS_VALUE3 == QS_VALUE:
					pass
				else:
					MS_VALUE3
			else:
				if MS_VALUE3 == QS_VALUE:
					self._same[qs_key][task_qs.code] = (ms_value, QS_VALUE)
					return
				else:
					OIKK = ms_value, ms_value_old


			if ms_key in ('ActualWork', 'RemainingWork', 'Work')\
			   and ms_value_old == self.days_to_minutes(ms_value):
				self._same[qs_key][task_qs.code] = (ms_value, QS_VALUE)
				return


			if isinstance(ms_value, float) and isinstance(QS_VALUE, float)\
			   and round(ms_value, 2) == round(QS_VALUE, 2):
				self._same[qs_key][task_qs.code] = (ms_value, QS_VALUE)
				return


			self._different[qs_key][task_qs.code] = (MS_VALUE3, QS_VALUE)


##			change =  {'atttribute':      '%s %s > %s' % (task_ms.Name,ms_key,qs_key),
##				       'entity_type':     'MsSyncEntry',
##				       'ms_task_name':    task_ms.Name,
##				       'ms_task_id':      task_ms.qs_id,
##				       'qshot_task_name': task_qs.code,
##				       'qshot_task_id':   task_qs.id,
##				       'direction':       direction,
##				       'step':            task_qs.step,
##				       'qs_task':         task_qs,
##				       'ms_task':         task_ms,
##				       'ms_key':          ms_key,
##				       'qs_key':          qs_key,
##				       'QS_VALUE':        QS_VALUE,
##				       'ms_value':        ms_value,
##				       'MS_VALUE3':       MS_VALUE3,
##				       'ms_value_old':    ms_value_old,
##				       'comment':         ''}


			change.update({
			    'qs_value':        QS_VALUE,
			    'ms_value':        ms_value,
			    'MS_VALUE3':       MS_VALUE3,
			    'ms_value_old':    ms_value_old
			})


			if ms_key in ('ActualWork', 'RemainingWork', 'Work'):
				change['MS_VALUE3'] = round(ms_value_old // 60 // 7.5, 2)



			change = _ChangeEntry(**change)
			self.changes.append(change)



		if qshot.USERNAME=='jo':
			do_it()
		else:
			try:
				do_it()
			except Exception as err:
				message = "Something went wrong while parsing attribute %s/%s on task '%s' (%s):\n\n%s"\
					% (ms_key, qs_key, task_qs['code'], task_qs['id'], repr(err))
				print(message)
				if error_callback:
					error_callback(message, err)
					return False
				else:
					raise err
		return True


	def _sync_users(self, direction, ms_value, qs_task, qs_value):
		if 1:#if direction=='to_ms':
			if ',' in ms_value:
				print("ERROR: Multiple users not supported ('%s' on task '%s')" % (ms_value, qs_task.code))
				return 1

			if not qs_value and appconfig.SKIP_IF_QS_EMPTY:
				return 2
				#if appconfig.SKIP_IF_QS_EMPTY and ms_value != '':
				#	# Should never make it here
				#	return ''
				#else:
				#	return 2
			else:
				db_user = self._users['by_shortname'].get(qs_value.lower())

				if db_user:
					if ms_value == db_user.ms_project_name:
						return 3
					else:
						return db_user.ms_project_name
				else:
					print ("Found no match for Qshot user '{usernames}' on task '{code}' {id}" \
					       .format(**qs_task.__dict__))
					return 4


	def sync_to_project(self, columns=None, changes=None):
		tm = time.time()
		import qshot.api as api
		changes = changes or self.changes
		print(r"""
  .-.     .-.     .-.     .-.     .-.     .-.     .-.     .-.     .-.     .-.
Sched\ulingIs\FunForE\veryone\HeppHep\pHurray\QshotTo\Project\MagicSy\ncing!!\
'     `-'     `-'     `-'     `-'     `-'     `-'     `-'     `-'     `-'     `
""")

		self._messages = {'change_entries': [],
		                  'message': '',
		                  #'activity': None,
		                  #'updates': UPDATES,
		                  'result': None
		                  }
		change_entries = self._messages['change_entries']

		columns = columns or [x[1] for x in appconfig.SYNC_COLUMNS] # default: ['days_adjust', 'worked', 'remaining', 'bid/adjust', 'status', 'priority', 'usernames']
		taskchanges = odict()
		TASKS = []
		self.savepoint() # Save  a pickle of current ms tasks
		daterstr = dt.datetime.now().strftime('%Y-%m-%d %H.%M.%S')

		changes_by_task = dict((x[1], []) for x in appconfig.SYNC_COLUMNS)
		changes_by_task['all'] = []
##		for entry in changes:
##			#if entry['qs_key'] not in columns:
##			#	continue
####			entry2 = entry.copy()
####			if entry2['ms_key'] in ('ActualWork', 'RemainingWork', 'Work'):
####				entry2['ms_value_old'] = round(entry2['ms_value_old'] / 60 / 7.5, 2)
####				#if entry2['ms_value'] is not None:
####				#	entry2['ms_value'] = round(entry2['ms_value'] / 60 / 7.5, 2)
####				#entry['ms_value_old'] = self.days_to_minutes(entry['ms_value_old'])
##			changes_by_task['all'].append(
##		        u'{qshot_task_name} - {qs_key}/{ms_key}: {ms_value_old} > {ms_value}'.format(**entry))


	def sync_to_qshot(self, changes):
		tm = time.time()
##			changes_by_task[entry['qs_key']].append(changes_by_task['all'][-1])
##
##		self._print_changes(changes_by_task)

# enough unit testing now. do more later
##		self._MS_CHANGES = {} # used by unittest
##		def setattr(ms_task, key, value):
##			qs_id = ms_task.qshot_task_id
##			self._MS_CHANGES.setdefault(qs_id, {'_ms_task': ms_task})
##			self._MS_CHANGES[qs_id][key] = value
##			setattr(ms_task.obj, key, value)


		count_changes = {'tasks':{}}
		for i, entry in enumerate(changes):
			ms_task, ms_key, ms_value = entry['ms_task'], entry['ms_key'], entry['ms_value']
			#if ms_key=='Work':
			#	ms_value = entry['qs_task'].bid_days + entry['qs_task'].days_adjust
			#	ms_task.obj.Text10 = 'work:'+str(ms_value)
			#if ms_key=='RemainingWork':
			#	ms_task.obj.Text11 = 'remaining:'+str(ms_value)
			#if ms_key == 'ResourceNames':
			#	qs_value
			if ms_key in ('ActualWork', 'RemainingWork', 'Work'):
				ms_value = self.days_to_minutes(ms_value)
				ms_value_old = self.days_to_minutes(entry['ms_value_old'])
			else:
				ms_value_old = entry['ms_value_old']

			change_entries.append(u"set ms value: {0:<30} {1:<25} = {2} (was {3})" \
			                      .format('%s/%s' % (entry['qshot_task_id'], entry['qshot_task_name']),
			                              '%s/%s' % (entry['qs_key'], ms_key),
			                              ms_value or 'None', ms_value_old or 'None'))
			count_changes.setdefault(ms_key, 0)
			count_changes[ms_key] += 1
			count_changes['tasks'][entry['qshot_task_id']] = None
			entry['messages'] = change_entries[-1]
			try:
				print(change_entries[-1])
			except:
				pass
			setattr(ms_task.obj, ms_key, ms_value)

		self._messages['count_tasks'] = len(count_changes.pop('tasks'))
		self._messages['count_attrs'] = len(count_changes.keys())
		self._messages['count_values'] = sum(count_changes.values())
		self._messages['message'] = ('Synced {count_attrs} attributes/{count_values}'
		                             ' values on {count_tasks} tasks from Qshot to Ms Project')\
		                             .format(**self._messages)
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


	def _print_changes(self, changes_by_task):
		for direction, qs_key, ms_key, x, xx in appconfig.SYNC_COLUMNS:
			if changes_by_task[qs_key]:
				print('\n', '-' * 80)
				print('{qs_key} / {ms_key}'.format(qs_key=qs_key, ms_key=ms_key))
				print('\n'.join(changes_by_task[qs_key]))

		print('\n', '=' * 80)
		print('\nALL CHANGES:')
		for entry in changes_by_task['all']:
			print('\n'.join(changes_by_task['all']))
		print('\n', '=' * 80)



	def _print_changes(self, changes_by_task):
		for direction, qs_key, ms_key, x, xx in appconfig.SYNC_COLUMNS:
			if changes_by_task[qs_key]:
				print('\n', '-' * 80)
				print('{qs_key} / {ms_key}'.format(qs_key=qs_key, ms_key=ms_key))
				print('\n'.join(changes_by_task[qs_key]))
		if qs_value:
			userentity = self._users['by_shortname'].get(qs_value.lower())
			if userentity:
				resolved_qs = ResolvedValue(ms_key, qs_key, userentity)
				#qs_value = userentity
				#change['qs_value_display'] = '<%s>' % userentity.shortname
				#log.nag(t2+'qs user: %s' % change['qs_value_display'])
			else:
				self._unresolved['qs_user'].append(qs_value)
				resolved_qs = RESOLVE_ERROR
				#self._unresolved['qs_user'].append(qs_value)
				#qs_value = u'<resolve error: %s>' % qs_value
				#change['qs_value_display'] = '<%s>' % qs_value
				#self._users_resolved = False
				#log.debug(t1+'Resolve error - qs user: %s' % qs_value)

		else:
			#log.nag(t2+'qs user: None')
			#change['qs_value_display'] = ''
			resolved_qs = None
		return {'resolved_ms': resolved_ms,
		        'resolved_qs': resolved_qs}



##		if  not change['users_resolved']:
##			log.nag(t2+"unresolved users, skipping")
##
##
##		elif ms_value != qs_value:
##			log.debug(t1+"qs/ms users are different: '%s'/'%s'" % (change['MS_VALUE3_display'],
##	                                                         change['qs_value_display']))
##		else:
##			log.nag(t2+"qs/ms users are same")

##		api.batch_update2(UPDATES,
##	                  batch_update_activity={'group':'knerten4_takes_ALE_import',
##	                                         'projectname': 'knerten4',
##	                                         'text': 'Import data from ALE (2016-11-04)',
##	                                         'project_id': takedb.project_id},
##	                  commit_for_real = True)
##
####		if self.entity_type=='Shot':
####			# not sue waht all tat assset saving stuff is good for
####			return
##
##		for entry in self.changes:
##			taskchanges.setdefault(entry['qshot_task_name'], [])
##			taskchanges[entry['qshot_task_name']].append(entry)
##
##		for task in taskchanges.values():
##			changeset = {}
##			for entry in task:
##				key = entry['qs_key']
##				value = entry['new_value']
##				if key=='users':
##					key = 'artist'
##					if not value:
##						value = []
##					else:
##						value = value
##
##				changeset[key] = value
##			TASKS.append((entry['qs_task'], changeset))
##		for task, changes in TASKS:
##			api.task.update(task,  user_records=self.db_users.values(), commit=False, **changes)
##
##		Task.commit()
##		return 'Updated %i values on %i tasks' \
##		       % (len(self.changes), len(taskchanges))



class ResolvedValue(object):
	"""
	* `ms_key` - The column used in Project (internal name, such as Text1, Text2 etc)
	* `qs_key` - The corresponding column in Qshot
	* #`value` - Qshot compatible value
	* #`ms_value` - The same value in MsProject's format - eg User.ms_project_name
	* #`display` - The value as it will be shown in the gui
	"""

	def __eq__(self, other):
		if isinstance(other, self.__class__):
			return self.value == other.value
		else:
			return self.value == other

class _ChangeEntry(sdict):
	def __init__(self, *args, **kwargs):
		super(_ChangeEntry, self).__init__(*args, **kwargs)
		for k in ('qs_value', 'ms_value', 'ms_value_old', 'MS_VALUE3'):
			if k+'_display' in self:
				continue
			v = self[k]
			if v is None:
				self[k+'_display'] = ''
			elif isinstance(v, basestring):
				self[k+'_display'] = v
			else:
				self[k+'_display'] = str(v)
		self._MS = self.ms_key, self.ms_value_old
		self._QSHOT = self.qs_key, self.qs_value
		repr(self)

	def __repr__(self):
		try:
			drit = str('<_ChangeEntry (%s - ms/qs: %s/%s) at %s>' \
			           % (self.qs_key, self.ms_value_old, self.qs_value, h.address(self)))
			return drit
		except UnicodeEncodeError:
			fuck = ('<_ChangeEntry (%s - ms/qs: %s/%s) at %s>' \
			        % (self.qs_key,
			           unicode.encode(unicode(self.ms_value_old), errors='replace'),
			           unicode.encode(unicode(self.qs_value), errors='replace'),
			           h.address(self)))
			warnings.warn('Goddamn Python unicode incompetence on _ChangeEntry')
			return fuck


def _resolve_shot_range(text, seqname=None, shotnames=None):
	seqname = seqname or text.split('(')[0]
	if '(' in text:
		shotstring = text.split('(')[1].split(')')[0].strip()
	else:
		shotstring = text
	if ',' in shotstring:
		chunks = shotstring.split(',')
		for x in chunks:
			shotnames = _resolve_shot_range(x, seqname, shotnames)
	elif '-' in shotstring:
		first, last = map2(int, shotstring.split('-'))
		names = ['%s_s%03d.0' % (seqname, i) for i in range2(first, last+1)]
		shotnames.extend(names)
	else:
		try:
			shotnames.append('%s_s%03d.0' % (seqname, int(shotstring)))
		except ValueError:
			x, y = shotstring.split('.')
			shotnames.append('%s_s%03d.%s' % (seqname, int(x), y))
	return shotnames

##from qshot.sql.model import Task
##tasks = Task.find(Task.projectname=='knutsen')
##for t in tasks:
##	if t.estimate_str != t.duration_str and t.status not in ('wtg','rdy'):
##		print t.code, t.status, t.estimate_str, '>', t.duration_str
##
##Task.commit()
##{'date_format': None,
## 'entity_type': u'Asset',
## 'lazy': True,
## 'projectname': u'elias',
## 'self': <ms_sync.MsToQshot object at 0x059AA4F0>,
## 'start_time': None,
## 'verbosity': 1}

if __name__=='__main__':
	#tasks = MsToQshot('Asset', 'aukrust_maaneferd')
	start_time = time.time()
	msproject._log(2, 'Start', 3, start_time)
	tasks = MsToQshot('Asset', 'elias',
	                  verbosity=appconfig.VERBOSITY,
	                  start_time=start_time)

##	# need to actually get data from MsProject in order to pickle shit
##	for t in tasks.ms_tasks.values():
##		data = (t.Active, t.Name, t.Start, t.Finish, t.ResourceNames,
##		       t.entity, t.step, t.task)
##	from qshot import Path
##	pickle = Path(r'c:\qvisten_pipeline\qshot-dev\qshot\apps\schedule\ms_sync.pcl')
##	pickle.write(tasks.ms_tasks, pickle=True)
##	tits = pickle.read(pickle=True)
	tasks.diff()
	tasks
	if 1:
		tasks.sync_to_project()