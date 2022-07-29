# -*- coding: latin1-*-
# Encosing must be Latin1 because Microsoft
"""
**Project VBA reference:**
https://msdn.microsoft.com/en-us/library/office/ee861523.aspx

**Application**
https://msdn.microsoft.com/en-us/library/office/ff865152.aspx

**Task**:
https://msdn.microsoft.com/en-us/library/office/ff866495.aspx
"""
from __future__ import division
from __future__ import print_function
from qshot.qsix import basestring
from qshot.qsix import long
from qshot.qsix import map2
from qshot.qsix import range2
__all__ = ['TaskSync']

import time
import datetime as dt
import warnings
import pywintypes
import qshot
from qshot import Path, sdict, odict, LoggedInUser

import msproject
import config as appconfig
c = appconfig.CONSTANTS
from config import (SYNC_DURATION, RESET_DURATION, SET_RESOURCENAMES_TWICE, IGNORE_NEGATIVE_REMAINING,
                    HOURS_PER_DAY, ROUND_DIGITS, DOT)
if appconfig.SET_USERNAME:
	LoggedInUser.set_user('MsProject')
import qshot.lib.helpers as h
import qshot.sql.model as m

import qshot.loggers as _loggers
_LOGNAME = _loggers.getLogName(__file__)

t1 = '  '
t1 = t1 * 2
t2 = t1 * 3


class TaskSync(object):
	"""Fetches tasks from MsProject and Qshot and matches them

	 *``matches``: Tasks that exist in both MsProject and Qshot
	 *``ms_retired_tasks``: MsTasks that do have a Qshot id, but no corresponding task found in Qshot. Usually the case when the original Qshot task has been retired.
	 *``orphans_db``: Qshot tasks with no corresponding entry in MsProject

	"""
	_log = _loggers.getLogger(_LOGNAME+'.TaskSync')

	def __init__(self, entity_type, projectname, ms_tasks, qs_tasks, users, **swallow):
		self._log.info('init TaskSync')
		self.entity_type = entity_type
		self.projectname = projectname
		self.ms_tasks = ms_tasks
		self.qs_tasks = qs_tasks
		self.users = users

		self.verbosity = 5
		self.start_time = 0
		self.msproject = None
		self.active_project = None
		self.warnings = []

		#if not lazy:
		(self.matches,
		 self.ms_retired_tasks,
		 self.orphans_db) = self.match_tasks()

	def _printlog(self, level, message):
		msproject._log('', 1, message, self.verbosity, self.start_time, -4)
		return message

	def _add_warning(self, message):
		self.warnings.append(message)
		self._log.warn(message)
		self._printlog(1, message)

	def match_tasks(self):
		self._log.debug('match_tasks')
		self._printlog(2, 'match_tasks')
##		UPDATES = []
		orphans_ms = []
		orphans_db = []
		matches = {}
		tm = time.time()

		for i, (task_id, ms_task) in enumerate(self.ms_tasks.items()):
			"""
##			if self.entity_type=='Shot':
####				raise NotImplementedError('shot')
##				if '(' in ms_task.entity:
##					shotnames = []
####					print id(shotnames)
##					shotnames = _resolve_shot_range(ms_task.entity, None, shotnames)
####					print id(shotnames)
##
##					qs_tasks = []
##					ms_task.SEQUENCE_SHOT_TASKS = []
##
##					for t in self.qs_tasks.values():
##						task_shotname = t.code[:13]
##						if task_shotname in shotnames and t.step==ms_task.step:
##							#print '#', ms_task.entity,  t.code
##							qs_tasks.append(t)
##
##
##					ms_task.SEQUENCE_SHOT_TASKS = sorted(qs_tasks, key=lambda x: x['code'])
##					for qs_task in qs_tasks:
##						qs_task.ms_tasks = ms_task
##						matches[qs_task.code] = (ms_task, qs_task)
##
##				else:
##					# get all shot tasks for current sequence
##					qs_tasks = []
##
##					for t in self.qs_tasks.values():
##						if t.code.startswith(ms_task.entity) and t.step==ms_task.step:
##							qs_tasks.append(t)
##
##					ms_task.SEQUENCE_SHOT_TASKS = sorted(qs_tasks, key=lambda x: x['code'])
##
##					for qs_task in qs_tasks:
##						qs_task.ms_tasks = ms_task
##						matches[qs_task.code] = (ms_task, qs_task)
##			else:"""
			if 1:
				# Get the qshot task corresponding to ms task. Set `ms_task`
				# property on the Qshot task, and `qs_task` on the MsTask.
				# If no matching QsTask found, add the MsTask to `orphans_ms`
				qs_task = self.qs_tasks.get(task_id)

				if qs_task:
					ms_task.qs_task = qs_task
					qs_task.ms_task = ms_task
					matches[task_id] = (ms_task, qs_task)
				else:
					ms_task.qs_task = None
					orphans_ms.append(ms_task)

			if i % 10 == 0:
				self._log.debug('Matched %i of %i Ms tasks' % (i, len(self.ms_tasks)))
				self._printlog(3, 'Matched %i of %i Ms tasks' % (i, len(self.ms_tasks)))

		# Look or QsTasks that have no matching MsTask
		for t in self.qs_tasks.values():
			if not hasattr(t, 'ms_task'):
				orphans_db.append(t)

		# There shouldn't be any ms orphans; they've been filtered out by
		# get_ms_tasks() already
		# Oh no it totally does
		for t in self.ms_tasks.values():
			if not hasattr(t, 'qs_task'):
				orphans_ms.append(t)

		message = 'Found %i matches, %s ms orphans, %i db orphans in %s seconds (MsTasks without Qshot id already excluded)'\
		    % (len(matches), len(orphans_ms), len(orphans_db), round(time.time()-tm, 1))

		self._log.info(message)
		self._printlog(2, message)
		return matches, orphans_ms, orphans_db


	def diff(self, columns=None, error_callback=None):
		debug, info = self._log.debug, self._log.info
		self.changes = []
		if not columns:
			qshot.RAISE_HELL('columns')#columns = appconfig.COLUMNS

		self._log.info('Get ms/qs diff on %i columns' % len(columns))

##		self._different = dict((x,{}) for x in columns)
##		self._same = dict((x,{}) for x in columns)

		if self.entity_type == 'Shot':
			raise NotImplemented('sync shots')
		else:
			break_ = False
			for task_id, (ms_task, qs_task) in self.matches.items():
				info('diff %s' % qs_task.code)
				if break_:
					break
				for column in columns:
					result = self._compare_attr(column['datatype'], ms_task, column['ms_key'],
					                       qs_task, column['qs_key'], error_callback)
			self.changes = sorted(self.changes,
			                      key=lambda x: (x.qs_task.code.lower(), x.qs_key))


	def _compare_attr(self, datatype, task_ms, ms_key, task_qs, qs_key, error_callback):
		debug, info, nag, nag2 = self._log.debug, self._log.info, self._log.nag, self._log.nag2
		nag(t1+'%s/%s sync' % (qs_key, ms_key))
		# get the default columns from Ms that we always want

		task_attrs = {'Name': task_ms.Name, 'UniqueId': task_ms['UniqueId']}
		qs_value = task_qs[qs_key]
		try:
			ms_value = task_ms[ms_key]
		except pywintypes.com_error as err:
			self.warnings.append(
			    ("CONVERSION ERROR: Failed to read '%s' on Ms Task '%s/%s (UniqueId: %s)':\n'%s'" \
			     % (ms_key, task_ms.Name, task_ms.get_step(False), task_ms['UniqueId'], err.excepinfo[2])))
			return

		compare = Compare(datatype, ms_key, qs_key,
	                      task_ms[ms_key], task_qs[qs_key],
	                      self.users,
	                      **{'atttribute':      '%s/%s %s > %s' % (task_attrs['Name'],
		                                                           task_attrs['UniqueId'],
		                                                           ms_key, qs_key),
	                         'entity_type':     'MsSyncEntry',
	                         'ms_task_name':    task_ms.Name,
	                         'ms_task_id':      task_ms.qs_id,
	                         'qshot_task_name': task_qs.code,
	                         'qshot_task_id':   task_qs.id,
	                         'step':            task_qs.step,
	                         'qs_task':         task_qs,
	                         'int1':            task_attrs['UniqueId'],
	                         'ms_task':         task_ms
	                         })
		self.changes.append(compare)

	def sync_to_project(self, changes=None):
		tm = time.time()
		log = self._log
		# Stupid: Since data is passed to this method by the gui, we're
		# actually getting the grid data dicts. We've just added them to
		# the grid data for the time being
		# Oh, and this isn't ALWAYS the case - appearently only when doing
		# Sync Selected.
		changes_all = changes or self.changes
		if all([isinstance(x, dict) for x in changes_all]):
			qshot.RAISE_HELL('git ros or something, not Compare objects')
			changes_all = [x['_compare'] for x in changes_all]

		# Magic MsProject columns need to be synced separately,
		# in a specific order, so weed them out from initial list of
		# columns to sync - and then sync them at the end in the correct
		# order (currently ResourceNames, Duration, Remaining, ResourceNames.
		# We need to sync ResourceNames TWICE, before AND after setting
		# RemainingWork and Duration, to try to stop Project from doing
		# overly fancy magic shit behind the scenes)
		# Fixme: What if we're just syncing specific magic columns by selecting them in gui list
		magic, changes = {}, []
		for chng in changes_all:
			if chng.ms_key in appconfig.MAGIC_COLUMNS:
				magic.setdefault(chng.qs_task.id, {})
				magic[chng.qs_task.id][chng.ms_key] = chng
			else:
				changes.append(chng)

		self._messages = {'change_entries': [],
		                  'message': '',
		                  'errors': [],
		                  'result': None
		                  }

		self._log.critical('CLEAR_LOG')
		log.info('Syncing %s change entries to Project' % len(changes))

		for i, entry in enumerate(changes):
			self._sync_project_cell(entry)
			if (entry.qs_key == 'status' \
			    and entry.qs.qs_value in ('fin','apr')\
			    and entry.ms_task.Active is True):
				#log.debug('set %s - Active: No' % entry.qshot_task_name)
				#entry.ms_task.Active = False
				self._do_set_ms_attr(entry, 'Active', True, False)

		#	log.debug(self._messages['change_entries'][-1])

		# Okay and NOW, let's deal with the magic columns
		magics = {}
		for task_id, changes in magic.items():
			self._sync_magic_columns(changes)

	def _sync_magic_columns(self, changes):
		"""
		GEORG:
		   USERNAME
		   duration
		   remaining
		   USERNAME
		"""
		change1 = list(changes.values())[0]
		ms_task = change1.ms_task
		print('sync %s' % change1.qs_task.code)

		if c.DURATION in changes:
			# Use Qshot's `remaining` value on ms Duration and RemainingWork
			compare_entry = changes[c.DURATION]
			duration_value = compare_entry.qs.qs_value
		elif c.REMAINING_WORK in changes:
			# Use Qshot's `remaining` value on ms Duration and RemainingWork
			compare_entry = changes[c.REMAINING_WORK]
			duration_value = compare_entry.qs.qs_value

		else:
			# Neither Duration or RemainingWork found among values syncing from
			# Qshot. Guess we're just syncing ResourceNames.
			# Store the current value and reset it after user has been synced,
			# to avoid annoying [n%] in name
			compare_entry = None
			if RESET_DURATION:
				duration_value = ms_task[c.DURATION]

		# First sync the user, if it's to be changed
		if c.RESOURCE_NAMES in changes:
			self._sync_project_cell(changes[c.RESOURCE_NAMES])
			# Store the value, for resetting it after setting Duration/RemainingWork
			if changes[c.RESOURCE_NAMES].qs:
				try:
					resource_value = changes[c.RESOURCE_NAMES].qs.ms_value
				except Exception as err:
					print('RESOLVE ERROR on %s - %s' % (changes[c.RESOURCE_NAMES].qs, repr(err)))
					return
			else:
				# ChangeEntry.qs is None, meaning no user is assigned in Qshot
				# Fixme: Whataboaut resolve erors? test it
				resource_value = ''

		elif SET_RESOURCENAMES_TWICE:
			# No changes. Just store the current value in order to reset it afterwards
			resource_value = ms_task[c.RESOURCE_NAMES]

		# Sync Duration/Remaining
		if compare_entry:
			if SYNC_DURATION:
				self._sync_project_cell(compare_entry, c.DURATION)
			self._sync_project_cell(compare_entry, c.REMAINING_WORK)

		elif RESET_DURATION:
			# We've set the user, so even though duration/remaining haven't
			# changed, reset them to previous value, just to be on the safe side.
			# Set the value directly, since we don't want it to be included in the log (stupid?)
			if SYNC_DURATION:
				setattr(ms_task, c.DURATION, duration_value)
			setattr(ms_task, c.REMAINING_WORK, duration_value)

		# Sync the user again
		setattr(ms_task, c.RESOURCE_NAMES, resource_value)

	def _sync_project_cell(self, compare_entry, ms_key=''):
		"""Called by sync_to_project() and  _sync_magic_columns(), """
		log = self._log
		if not ms_key:
			ms_key = compare_entry.ms_key
		_DEBUG = {'qshot_task_id': compare_entry.qshot_task_id,
	              'qs_key': compare_entry.qs_key,
	              'ms_key': ms_key,
	              'qshot_task_name': compare_entry.qshot_task_name} # Rollbar

		##if compare_entry.qs_key=='days_adjust':
		##	change_entries.append("Cannot sync '{qs_key}' ({qshot_task_name})".format(**_DEBUG))
		##	log.nag('Cannot sync {qshot_task_name} - {qs_key}'.format(**_DEBUG))
		##	continue

		if not compare_entry.change:
			log.nag('No change: {qshot_task_name} - {qs_key}'.format(**_DEBUG))
			return False

		#log.debug('sync {qshot_task_name} - {qs_key}'.format(**_DEBUG))

		# Each Compare object holds two resolved values: The current Ms value
		# and the current Qs value. Each is represented by a ResolveValue
		# instance, which holds both the Ms and Qs version of the same value -
		# for example a text string for Ms.ResourceNames and an entity for
		# Qs.user - or minutes for Ms `worked` values, and number of days for
		# equivalent Qs values.

		# When syncing to Ms, we use Compare.resolved_qs.res_value_ms.
		# When syncing to Qs, we use Compare.resolved_ms.res_value_qs.
		old_ms_value = (compare_entry.resolved_ms.res_value_ms
	                    if compare_entry.resolved_ms else '')

		new_ms_value = (compare_entry.resolved_qs.res_value_ms
	                    if compare_entry.resolved_qs else '')

		if isinstance(new_ms_value, float):
			new_ms_value = round(new_ms_value, ROUND_DIGITS)

		if compare_entry.datatype in ('float','floatstr'):
			new_ms_value = floatstr(new_ms_value, ndigits=ROUND_DIGITS)

		if ms_key in (c.DURATION, c.REMAINING_WORK) and new_ms_value < 0:
			if IGNORE_NEGATIVE_REMAINING:
				# Shit fails when Qshot's remaining value is less than 0
				# Just set the value to 0 in MsProject, that should still work.
				# Or at least thats' what Georg says
				log.debug(('sync {qshot_task_name} - {qs_key}: {0} > 0 (forcing zero - real value: {1})'
					       .format(old_ms_value, new_ms_value, **_DEBUG)))
				new_ms_value = 0
			else:
				if ms_key==c.REMAINING_WORK:
					self._log.warn('RemainingWork cant be set to negative values. Will be set to 0')
				else:
					raise ArithmeticError('kwedjiwidiwsudisidu')
		else:
			log.debug((u'sync {qshot_task_name} - {qs_key}: {0} > {1}'
			           .format(old_ms_value, new_ms_value, **_DEBUG)))

		return self._do_set_ms_attr(compare_entry, ms_key, old_ms_value, new_ms_value)

	def _do_set_ms_attr(self, entry, ms_key, old_ms_value, new_ms_value):
		try:
			setattr(entry.ms_task.obj, ms_key, new_ms_value)
		except pywintypes.com_error as err:
			msg=(("\nCONVERSION ERROR: Failed to {action} {ms_key} ({qs_key})"
		          " to '{value}' on {name} (UniqueId {uid})\n" +'"{err}"\n'
		          ).format(action = 'set',
		                   ms_key = ms_key,
			               qs_key = entry.qs_key,
		                   value  = new_ms_value,
		                   name   = entry.qshot_task_name,
		                   uid    = entry.ms_task['UniqueId'],
		                   err    = repr(err)))
			self._messages['change_entries'].append(msg)
			self._log.error(msg)
			return False

		message = (u"set ms value: {0:<20} {1:<20} = {2} (was {3})" \
		           .format(entry.qshot_task_name,
		                   '%s/%s' % (entry.qs_key, ms_key),
		                   new_ms_value, old_ms_value))
		self._messages['change_entries'].append(message)
		self._log.info(message)
		return True


	def sync_to_qshot(self, changes):
		tm = time.time()
		log = self._log

		changes = changes or self.changes
		# Stupid: Since data is passed to this method by the gui, we're actually
		# getting the grid data dicts. We've just added them to the grid data for
		# the time being
		# Oh, and this isn't ALWAYS the case - appearently only when doing
		# Sync Selected. Buggeti Bug
		if all([isinstance(x, dict) for x in changes]):
			changes = [x['_compare'] for x in changes]

		self._messages = {'change_entries': [],
		                  'message': '',
		                  'activity': None,
		                  'updates': {},
		                  'result': None}
		change_entries = self._messages['change_entries']

		self._log.critical('CLEAR_LOG')
		log.info('Syncing %s change entries to Qshot' % len(changes))

		taskchanges = odict()
		UPDATES = self._messages['updates']
		attrs = []
		for entry in changes:
			# `remaining` is set automatically by Qshot when values of
			# bid/adjust/worked change, so no need to sync it TO Qshot. Perhaps assert
			# that the value ends up being the same, though
			if entry.qs_key == 'remaining':
				continue

			if not entry.change:
				continue

			if entry.qs_key=='usernames':
				continue

			UPDATES.setdefault(entry['qshot_task_id'],
			                   {'entity_type': 'Task',
			                    'id': entry['qshot_task_id'],
			                    '__code': entry['qshot_task_name']})
			update_entry = UPDATES[entry['qshot_task_id']]


			# Each Compare object holds two resolved values: The current Ms value and
			# the current Qs value. Each is represented by a ResolveValue instance,
			# which holds both the Ms and Qs version of the same value - for example
			# a text string for Ms.ResourceNames and an entity for Qs.user - or
			# minutes for Ms worked values, and number of days for equivalent Qs
			# values.
			#
			# When syncing to Ms, we use Compare.resolved_qs.res_value_ms.
			# When syncing to Qs, we use Compare.resolved_ms.res_value_qs.
			old_qs_value = (entry.resolved_qs.res_value_qs
			                if entry.resolved_qs else '')
			new_qs_value = (entry.resolved_ms.res_value_qs
			                if entry.resolved_ms else '')

##			# `remaining` is given in minutes in Ms and days in Qs
##			# It's currently set to minutes res_value_qs. Should maybe improve that
##			#
##			# Actually, I dont think we're supposed to sync Remaining to Qs ever,
##			# though it's the same issue with a couple of other Ms columns as well.
##			if entry.qs_key=='remaining' and new_qs_value != 0:
##				new_qs_value = (new_qs_value / 60 / HOURS_PER_DAY)
			if isinstance(new_qs_value, float):
				new_qs_value = round(new_qs_value, ROUND_DIGITS)
			update_entry[entry.qs_key] = new_qs_value

			change_entries.append(
			    u"set qs value: {id}/{name:<30} {ms_qs_key:<25} = {new_qs_value} (was {old_qs_value})" \
			    .format(id = entry['qshot_task_id'],
			            name = entry['qshot_task_name'],
			            ms_qs_key = '%s > %s' % (entry['ms_key'], entry['qs_key']),
			            old_qs_value = old_qs_value,
			            new_qs_value = new_qs_value))
			attrs.append(entry['qs_key'])
			#entry.messages'] = change_entries[-1]

		# Ok, now set the users - must mega fix this Task.user setting mess
		user_changes = [x for x in changes if x.qs_key=='usernames']
		if user_changes:
			qs_task_ids = set([x.qshot_task_id for x in changes]) # Find Qshot tasks and users that will be linked
			qs_user_ids = set([x.resolved_ms.res_value_qs.id for x in changes if x.resolved_ms])
			qs_tasks = dict((x.id, x) for x in m.Task.find(m.Task.id.in_(qs_task_ids)))
			qs_users = dict((x.id, x) for x in m.User.find(m.User.id.in_(qs_user_ids))); del(qs_task_ids, qs_user_ids)
			for change in user_changes:
				task = qs_tasks[change.qshot_task_id]
				if change.resolved_ms is None:
					users = []
				else:
					users = [qs_users[change.resolved_ms.res_value_qs.id]]
				change_entries.append("Change %s from %s to %s (TASK USER HACK)" % (task, task.users, users))
				task.users = users
			task.commit()

		attrs = len(set(attrs))
		self._messages['message'] = ('Synced %i attribute%s/%i values on %i tasks from Ms Project to Qshot'
		                             % (attrs, ('s' if attrs>1 else ''), len(changes), len(UPDATES)))
		log.info(self._messages['message'])


		if UPDATES:
			import qshot.api as api
			result = api.batch_update2(list(UPDATES.values()),
			                           batch_update_activity={'group':'sync_msproject_to_qshot',
			                                                  'projectname': 'kutoppen',
			                                                  'text': self._messages['message'],
			                                                  'project_id': changes[0]['qs_task'].project_id},
			                           commit_for_real = True)

			import pprint
			pprint.pprint(UPDATES)
			self._messages['result'] = result

		else:
			print('No changes')

def floatstr(value, ndigits=1, remove_zero=True, decimal_point=DOT):
	text = str(round(value, ROUND_DIGITS))
	##text = str(round(value, ndigits))
	##if remove_zero and (text.endswith('.0') or text.endswith(',0')):
	##	text = str(int(round(value, ndigits)))
	if decimal_point==',':
		text = text.replace('.',',')
	else:
		text = text.replace(',','.')
	return text

if __name__=='__main__':
	assert floatstr(0.9999) =='1'
	assert floatstr(1.9999) =='2'
	assert floatstr(1.5)    =='1,5'
	assert floatstr(1.5, decimal_point='.')=='1,5'
	assert floatstr(1.1)    =='1,1'
	assert floatstr(1.01)   =='1'

class ResolvedValue(object):
	def __init__(self, datatype, ms_key, qs_key, value):##, original_qs_timevalue=None):
		self.ms_key = ms_key
		self.qs_key = qs_key
		self.datatype = datatype
		##self.original_qs_timevalue = original_qs_timevalue
		# temp calling attrs res_value_ms/qs to make easier to search for in code
		if datatype=='floatstr':
			# Float shown in text field. Perhaps this should be resolved when
			# reading from Project, but anyway...
			if isinstance(value, basestring):
				if value=='':
					value = 0.0
				else:
					value = float(value.strip().replace(',','.'))
			value = round(value, ROUND_DIGITS)

		if qs_key=='usernames':
			self.res_display_qs = value.shortname
			self.res_display_ms = value.ms_project_name
			self.res_value_ms = value.ms_project_name
			self.res_value_qs = value

		elif datatype == 'time':
			self.res_value_ms = self.res_value_qs = value

			hours = value / 60
			days  = hours / HOURS_PER_DAY
			if value==0:
				text = '0'
			else:
				text = ('{d}d ({h}h/{m}m)'.format(d=floatstr(days),
				                                  m=floatstr(value),
				                                  h=floatstr(hours)))
			self.res_display_ms = self.res_display_qs = text
##			if original_qs_timevalue:
##				# Qshot time values are converted from days to minutes
##				valuestr_qs = str(value)
##				if valuestr_qs.endswith('.0'):
##					valuestr_qs = int(value)
##				if str(original_qs_timevalue).endswith('.0'):
##					original_qs_timevalue = int(original_qs_timevalue)
##				self.res_display_qs = '%s min (%s d)'  % (valuestr_qs, original_qs_timevalue)
##			else:
##				self.res_display_qs = 'ANAL'

		elif isinstance(value, (int,long,float) or value is None):
			self.res_display_ms = self.res_display_qs = str(value)
			self.res_value_ms = self.res_value_qs = value

		else:
			self.res_display_ms = self.res_display_qs = \
			    self.res_value_ms = self.res_value_qs = value

		if self.res_display_ms.endswith('.0'):
			self.res_display_ms = self.res_display_ms.replace('.0', '')
		if self.res_display_qs.endswith('.0'):
			self.res_display_qs = self.res_display_ms.replace('.0', '')

		self.res_display_ms = self.res_display_ms

		self.ms = {'key': ms_key,
		           'value': self.res_value_ms,
		           'display': self.res_display_ms}
		self.qs = {'key': qs_key,
		           'value': self.res_value_qs,
		           'display': self.res_display_qs}

	def __repr__(self):
		address = h.address(self)
		if self.qs_key == 'usernames':
			return '<ResolvedValue (user=`%s/%s`) at %s>' % (self.res_display_ms, self.res_display_qs, address)
		else:
			return '<ResolvedValue (%s=`%s`) at %s>' \
			       % (self.qs_key, self.res_display_qs, address)

	@property
	def ms_value(self):
		return self.res_value_ms

	@property
	def qs_value(self):
		return self.res_value_qs

	@property
	def qs_display(self):
		return self.res_display_ms

	@property
	def qs_display(self):
		return self.res_display_qs


RESOLVE_ERROR = object()
class ResolveError(ResolvedValue):
	def __init__(self, datatype, ms_key, qs_key, value):##, original_qs_timevalue=None):
		self.datatype = datatype
		self.ms_key = ms_key
		self.qs_key = qs_key
		self.value = value
		self.res_display_ms = 'RESOLVE ERROR: %s' % value
		self.res_display_qs = 'RESOLVE ERROR: %s' % value


class Compare(object):
	_log = _loggers.getLogger(_LOGNAME+'.Compare')
	def __init__(self, datatype, ms_key, qs_key, ms_value, qs_value, users, **kwargs):
		self.datatype, self.ms_key, self.qs_key, self.ms_value, self.qs_value, self.users = \
		    datatype, ms_key, qs_key, ms_value, qs_value, users
		self.__dict__.update(kwargs)

		# `resolved_ms/qs` *may* be the same as value, or it may be values on
		# either side converted to one common format. For example bid days etc in
		# minutes/hours/days (?), users as qshot entities, etc
		# We use the resolved values to figure out what needs to be changed.

		self.same = False
		self.change = False
		self.error = False
		self.both_sides_none = False
		self._unresolved = {'ms_user':[], 'qs_user': []}

		if datatype=='entity':
			# Only entity we're syncing at the moment is users. Maybe in the future
			# we'll need more, such as project
			result = self._compare_users(ms_key, qs_key, ms_value, qs_value)
		elif datatype=='time':
			result = self._compare_time(ms_key, qs_key, ms_value, qs_value) # not implemented
		else:
			result = self._compare(datatype, ms_key, qs_key, ms_value, qs_value)

		self.resolved_ms = result['resolved_ms']
		self.resolved_qs = result['resolved_qs']

		log = self._log
		if isinstance(self.resolved_ms, ResolveError)\
		   or isinstance(self.resolved_qs, ResolveError):
			self.error = True
			self.messages = 'Resolve error'
			log.warn(t1+'Resolve error on %s/%s' % (qs_key, ms_key))
		elif (self.resolved_ms in (None, '')
		    and self.resolved_qs in (None, '')):
			# TODO: We probably won't allow None on text and number fields.
			# At least not on number
			self.same = True
			self.both_sides_none = True
			self.messages = 'Both sides have no value'
			log.nag2(t2+'Both sides have no value')
		elif (self.resolved_ms in (None, '')
		      or self.resolved_qs in (None, '')):
			self.change = True
			self.messages = 'One side has no value'
			log.nag2(t2+'One side has no value')
		else:
			self.change = self.resolved_ms.res_value_qs != self.resolved_qs.res_value_qs
			self.same = not self.change

			if (IGNORE_NEGATIVE_REMAINING
			    and ms_key in ('Duration', 'RemainingWork')
			    and self.resolved_qs.res_value_qs < 0
			    and self.resolved_ms.res_value_qs == 0):
				log.debug('Ignore duration values below 0')
				self.messages = 'Ignore below 0'
				self.change = False
				self.same = True
			elif self.change:
				self.messages = 'Different values'
				log.debug(u'%sDifferent values on %s %s/%s: %s/%s'
				          % (t1, kwargs['qs_task']['code'], qs_key, ms_key,
				             self.resolved_ms.res_value_qs, self.resolved_qs.res_value_qs))
			else:
				self.messages = 'Same values'
				log.nag2(u'%sSame values (%s)' % (t2, self.resolved_ms.res_value_qs))

	@property
	def ms(self):
		return self.resolved_ms

	@property
	def qs(self):
		return self.resolved_qs

	def __contains__(self, key):
		return key in self.__dict__

	def __getitem__(self, key):
		return self.__dict__[key]

	_marker = object()
	def get(self, key, default=_marker):
		if default:
			return self.__dict__.get(key, default)
		return self.__dict__.get(key)


	def _compare(self, datatype, ms_key, qs_key, ms_value, qs_value):
		log = self._log
		if datatype in ('int', 'floatstr','float'):
			# Numbers can't be empty in MsProject, and we shouldn't allow it in
			# Qshot either - but at the moment, some columns allow NULL
			if qs_value in ('',None):
				qs_value = 0
		resolved_ms = ResolvedValue(datatype, ms_key, qs_key, ms_value)
		resolved_qs = ResolvedValue(datatype, ms_key, qs_key, qs_value)
		return {'resolved_ms': resolved_ms,
		        'resolved_qs': resolved_qs}


	def _compare_time(self, ms_key, qs_key, ms_value, qs_value):
		log = self._log
		if qs_value is None:
			qs_value = qs_value_to_minutes = 0
		else:
			qs_value_to_minutes = qs_value * 7.5 * 60
			# ehhkkk, rounding Remaining
			if qs_key=='remaining':
				qs_value_to_minutes = round(qs_value_to_minutes)
		resolved_ms = ResolvedValue('time', ms_key, qs_key, ms_value)
		resolved_qs = ResolvedValue('time', ms_key, qs_key, qs_value_to_minutes)##, qs_value)
		return {'resolved_ms': resolved_ms,
		        'resolved_qs': resolved_qs}


	def _compare_users(self, ms_key, qs_key, ms_value, qs_value):
		log = self._log

		if ms_value=='False':
			MS_VALUE3 = ''
		self._users_resolved = None

		if ms_value:
			if ms_value.lower().startswith('gregor'):
				# hacketi hopp 2018-08-22
				userentity = self.users['by_shortname'].get('gregor')
			elif ms_value.lower().startswith('bjarmi'):
				# hacketi hopp 2018-08-22
				userentity = self.users['by_shortname'].get('bjarmi')
			else:
				username = ms_value.split('[')[0] # get rid of [n%] in name
				userentity = self.users['by_ms_name'].get(username.lower())
			if userentity:
				resolved_ms = ResolvedValue('entity', ms_key, qs_key, userentity)
				log.nag2(t2+'Resolved ms user: %s > %s' % (ms_value, resolved_ms.res_display_ms))
			else:
				self._unresolved['ms_user'].append(ms_value)
				resolved_ms = ResolveError('entity', ms_key, qs_key, ms_value)
				self._users_resolved = False
				log.debug(t1+'Resolve error - ms user: %s' % ms_value)
		else:
			resolved_ms = None
			log.nag2(t2+'Ms user is None')

		if qs_value:
			userentity = self.users['by_shortname'].get(qs_value.lower())
			if userentity:
				resolved_qs = ResolvedValue('entity', ms_key, qs_key, userentity)
				log.nag2(t2+'Resolved qs user: %s > %s' % (qs_value, resolved_qs.res_display_qs))
			else:
				self._unresolved['qs_user'].append(qs_value)
				resolved_qs = ResolveError('entity', ms_key, qs_key, qs_value)
				log.debug(t1+'Resolve error - qs user: %s' % qs_value)
		else:
			resolved_qs = None
			log.nag2(t2+'Qs user is None')

		return {'resolved_ms': resolved_ms,
		        'resolved_qs': resolved_qs}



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