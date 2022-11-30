# -*- coding: utf-8 -*-
from __future__ import print_function, absolute_import, unicode_literals
from qshot.qsix import basestring

import os, sys
import json
from pprint import pformat
import datetime as dt
import decimal
import subprocess
from qshot.qsix import map2
from qshot.qsix import range2

if __name__ == '__main__':
	_here = os.path.dirname(__file__)
	if _here == '': _here = os.getcwd()
	import imp as _imp; _x = os.path.dirname(_here)
	while os.path.basename(_x) != 'qshot': _x = os.path.dirname(_x)
	_imp.load_module('startup', *_imp.find_module('startup', [_x])).startup() # type: ignore
	del _here, _x, _imp

import qshot
from qshot import api, loggers
from qshot.lib import qdebug
from qshot.sql.model import TaskWork
from qshot.apps.fmsync.filemaker import execute_fm_query, connect_fm
from qshot.apps.qclock_old.sync_hours_helpers\
     import _log1, _log2, _log3, _log_error, _log_warn

if qshot._FEED:
	from qshot.sql.model import Feed as FEEDTABLE
else:
	from qshot.sql.model import Activity as FEEDTABLE

DRY_RUN = False

# SQL query strings
SELECT_QS_HOURS = """
SELECT TaskWork.code, TaskWork.name, TaskWork.date, TaskWork.id,
    TaskWork.task_id, Task.id as id_task, TaskWork.step, Task.step as step_task,
    TaskWork.hours, TaskWork.comment,
	TaskWork.user_id, User.shortname AS 'User.shortname', User.fm AS 'User.fm',
	TaskWork.project_id, Project.code AS 'Project.code', Project.fm AS 'Project.fm',
	Task.id AS 'Task.id', Task.code AS 'Task.code', Task.step AS 'Task.step',
	Asset.id AS 'Asset.id', Asset.code AS 'Asset.code', Asset.type AS 'Asset.type',
	Sequence.id AS 'Sequence.id', Sequence.code AS 'Sequence.code'
FROM TaskWork
	LEFT OUTER JOIN Project  ON TaskWork.project_id = Project.id
	LEFT OUTER JOIN `User`   ON TaskWork.user_id = `User`.id
	LEFT OUTER JOIN Task     ON TaskWork.task_id = Task.id
	LEFT OUTER JOIN Sequence ON Sequence.id = Task.sequence_id
	LEFT OUTER JOIN Asset    ON Asset.id = Task.asset_id
WHERE TaskWork.retired = FALSE{date_clause}{user_clause}
	ORDER BY TaskWork.code DESC""".strip()

# FixMe: this overlaps with get_activities(), doesn't it?
SELECT_FM_ACTIVITY = """
SELECT id, project_id, Name, label, qs_entity_type,
       qs_step, qs_asset_type, ended_task, Number
  FROM qa_activities
WHERE project_id={fm_project_id}
  AND qs_step = '{step}'{assettype_clause}""".strip()

SELECT_FM_HOURS = """
SELECT * from qa_hours
WHERE project_id={project[id]}
  AND `sheet_activity_id`={activity[id]}
  AND sheet_year={year} AND sheet_month={month}
  AND `sheet_employee_id`={fm_user_id}""".strip()

FM_HOURS_UPDATE = u"UPDATE `qa_hours` SET {columns}  WHERE `id` = {fm_hours_id}"

class ShitShakerSync(object):
	"""This is called from QClock gui when user presses Submit button"""
	def __init__(self, user_id=None, date=None):
		self._user_id, self._date = user_id, date

		# Get all TaskWork rows for given user/date, as a dict keyed by
		# project_id, user_id, step, date.
		self.qs_hours = get_taskworks(user_id, date)

		self.syncers = []
		for key in sorted(self.qs_hours.keys()):
			# Translate multiple hour entries referring to a project/(assettype)/step/user/day
			# in QShot, to a day entry in the corresponding Filemaker row.
			ho = SyncRow(self.qs_hours[key])
			self.syncers.append(ho)
		if self.syncers:
			self._id = (self.syncers[0]._qs_username, date)
		else:
			self._id = (user_id, date)

	def __repr__(self):
		return "<%s (%s, %s) at %s>" % (self.__class__.__name__,
									  self._id[0], self._id[1],
									  hex(int(id(self))))

	def validate(self):
		pass

	def report(self, detailed=False, return_data=False):
		"""Print a pretty text table showing a preview of what will be synced"""
		from qshot.lib.prettytable import PrettyTable
		if detailed:
			headers = ['project', 'user', 'activity', 'step', 'asstype', 'date',
					   'hours', 'status', 'errors', 'id']
		else:
			headers = ['project', 'activity', 'step', 'hours', 'status', 'errors']

		table = PrettyTable(headers)
		for k in headers:
			table.align[k] = 'l'
		table.align['hours'] = 'r'
		data = []
		for ho in self.syncers:
			fm = ho.fm
			isinstance(ho, SyncRow)

			rowdict = {
				'status': ho.status(),
				'project': ('%s (%i)' % (fm.project['name'], fm.project['id'])
							if fm.project else 'error'),
				'user': ('%s (%i)' % (fm.user['nickname'], fm.user['id'])
						 if fm.user else 'error'),
				'activity': '',
				'step': '%s (qshot)' % ho.step,
				'asstype': ho._asset_types or '',
				'hours': ho.hours,
				'date': ho.date,
				'errors': '\n'.join(ho.errors + ho.fm.errors),
				'id': fm.hours_row['id'] if fm.hours_row else '',
				'hello': '202kwjhs0'
			}

			if fm.activity:
				rowdict.update({
					'activity_id': fm.activity['id'],
					'activity': '%s (%i)' % (fm.activity['Name'],
											 fm.activity['id']),
					'step': fm.activity['qs_step'],
					#'asstype': fm.activity['type']
				})

			rowvalues = [rowdict[k] for k in headers]
			table.add_row(rowvalues)
			data.append(rowdict)
		if return_data:
			return data
		return table

	def dirty(self):
		not_ok = []
		for ho in self.syncers:
			status = ho.status()
			if status not in ('update comment', 'nochange'):
				not_ok.append(ho)
		return not_ok

	def sync(self):
		report_text = self.report(detailed=True)
		for row in self.syncers:
			print('\nSYNC %s' % row)
			print(pformat(row.diff()))
			msg = row.sync()
			print(msg)

		for row in self.syncers:
			if not row.errors:
				diff = row.diff()
				if diff['hours']['change']:
					save_activity(row, report_text)

class SyncRow(object):
	"""
	Translate multiple hour entries referring to a project/(assettype)/step/user/day
	in QShot, to a day entry in the corresponding Filemaker row.

	Note that we separate task hours on assets into char, model, set - with
	any unknown asset types added to prop. For sequences, it's just one entry
	per step.
	"""
	def __init__(self, taskworks, lazy=False):
		# `taskworks` is list of ALL TaskWork rows for this user/date,
		# grouped by project_id, user_id, step, date"""
		self.taskworks = taskworks # type: TaskWorkGroup
		self.errors = []

		# All TaskWork entries passed should have the same value for the following
		self.step            = self._get_value_from_all('Task.step')
		self.date            = self._get_value_from_all('date')
		self._asset_types    = self._get_value_from_all('Asset.type')
		self._entity_type    = self._get_value_from_all('entity_type')
		key = 'Asset.code' if self._entity_type=='Asset' else 'Sequence.code'
		self._entity_name = ','.join(
				sorted(set([tw[key] for tw in self.taskworks])))

		self._fm_project_id  = self._get_value_from_all('Project.fm')
		self._fm_user_id     = self._get_value_from_all('User.fm')
		self._qs_projectcode = self._get_value_from_all('Project.code')
		self._qs_username    = self._get_value_from_all('User.shortname')

		self.comments = []

		try:
			self._id = str(
				'{_qs_projectcode}/{_qs_username}/{step}/{_entity_name}/{date}'
				.format(**self.__dict__))
		except:
			self._id = str(
				'{_qs_projectcode}/{_qs_username}/{step}/{date}'
				.format(**self.__dict__))

		_log1(self.__repr__())

		self.fm = FilemakerData(fm_project_id = self._fm_project_id,
								fm_user_id = self._fm_user_id,
								asset_types = self._asset_types,
								comments = [[self.comments]],
								step = self.step,
								date = self.date)

		self._all_hours = [x['hours'] or 0 for x in self.taskworks]
		self.hours = sum(self._all_hours)

		for tw in taskworks:
			tw['hours'] = tw['hours'] or 0
			if tw['comment']:
				self.comments.append('{code}: {hours:.1f}h - {comment}'.format(**tw))
			else:
				self.comments.append('{code}: {hours:.1f}h'.format(**tw))

	def __getitem__(self, key):
		return self.__dict__[key]

	def __repr__(self):
		return "<%s %s at %s>" % (self.__class__.__name__, self._id, hex(int(id(self))))

	def _get_value_from_all(self, key):
		"""Assert that certain columns have the same value in each TaskHour entry"""
		# Do NOT use this for Asset.code, Sequence.code
		values = set([tw[key] for tw in self.taskworks])
		if len(values) > 1:
			raise Exception('Found more than one value for key %s in %i entries'
							% (key, len(self.taskworks)))
		if self.taskworks._get_value_from_all(key) != list(values)[0]:
			qshot.RAISE_HELL('mismatch')
		return list(values)[0]

	def sync(self):
		"""
		Check status (set by self.status()) to see if this actually needs
		syncing and has no errors, then update the qa_hours table
		"""
		status = self.status()
		if status == 'nochange':
			msg = 'No changes on %s' % self
			_log2(msg) # also gotta check comment!
			self.update_qshot('synced')
			return msg

		elif self.fm.errors:
			self.errors.append('Unable to sync QShot entry to FM: %s' % self)
			_log_warn(self.errors[-1])
			self.update_qshot('error')
			return self.errors[-1]

		elif status=='error':
			self.errors.append(status)
			_log_warn(self.errors[-1])
			self.update_qshot(status)
			return self.errors[-1]


		if not self.fm.hours_row:
			# Found no matching hours entry in qa_hours table. Create the row
			self.fm.insert_hour_row()
			self.update_qshot('insert')

		diff = self.diff()
		upd_hours, upd_comment  = diff['hours']['change'], diff['comment']['change']
		if upd_hours or upd_comment:
			if upd_hours and upd_comment:
				# Update comment & hours
				assert self.hours == diff['hours']['qs']
				assert '\n'.join(self.comments) == diff['comment']['qs']
				msg = ('Change hours from {hours[fm]} to {hours[qs]}; update comment'
					   .format(**self.diff()))
				_log1(msg)
				self.fm.update_row(self.hours,
								   (diff['comment']['qs'] or '').replace("'", r"\'"))

			elif upd_hours:
				# Update hours only
				assert self.hours == diff['hours']['qs']
				msg = ('Change hours from {hours[fm]} to {hours[qs]}'.format(**diff))
				_log1(msg)
				self.fm.update_row(self.hours) # do it!

			elif upd_comment:
				# Update comment only
				assert '\n'.join(self.comments) == diff['comment']['qs']
				msg = 'Update comment'
				_log1(msg)
				comment = diff['comment']['qs'].replace("'", r"\'")
				self.fm.update_row(None, comment) # do it!

			self.update_qshot('synced') # set status on taskwork rows
			return msg
		else:
			_log2('No change')
			self.update_qshot('synced')
			return 'No change on %s' % self

	def diff(self):
		day_hour_column = 'sheet_day_%i' % self.date.day
		day_comment_column = 'sheet_day_%i_text' % self.date.day
		fm_hour_row = self.fm.hours_row or {}

		diff = {
			'hours': {
				'qs': self.hours,
				'fm': fm_hour_row.get(day_hour_column)
			},
			'comment': {
				'qs': '\n'.join(self.comments),
				'fm': fm_hour_row.get(day_comment_column),
		}}
		for what in ('hours', 'comment'):
			if diff[what]['qs'] in (None, 0, '') and diff[what]['fm'] in (None, 0, ''):
				diff[what]['change'] = False
			elif diff[what]['fm'] is None:
				diff[what]['change'] = diff[what]['qs'] not in (None, 0, '')
			elif what=='hours':
				diff['hours']['change'] = float(diff['hours']['qs']) != float(diff['hours']['fm'])
			elif what=='comment':
				diff['comment']['change'] = diff['comment']['qs'] != diff['comment']['fm']

		return diff

	def status(self):
		if self.errors or self.fm.errors:
			return 'error'
		elif self.fm.hours_row:
			diff = self.diff()
			if diff['hours']['change'] and diff['comment']['change']:
				return 'update hours+comment'
			elif diff['hours']['change']:
				return 'update hours'
			elif diff['comment']['change']:
				return 'update comment'
			else:
				return 'nochange'
		else:
			return 'insert'

	def update_qshot(self, status):
		taskwork_ids = [x['id'] for x in self.taskworks]
		if len(taskwork_ids) > 1:
			tw_id = 'id IN (%s)' % ', '.join(map2(str, taskwork_ids))
		else:
			tw_id = 'id=%i' % taskwork_ids[0]
		if self.fm.hours_row:
			fm_id = 'fm=%i, ' % self.fm.hours_row['id']
		else:
			fm_id = ''
		statement = ("UPDATE TaskWork SET {fm_id}status='{status}' WHERE {tw_id}"
					 .format(**locals()))
		_log2('Update Qshot: ' + statement)
		api.execute_query(statement)


THROW_UP = False
class FilemakerData(object):
	_cache = {
		'project': {},
		'user': {}
	}
	_log = loggers.getLogger(__name__+'.FilemakerData')
	def __init__(self, fm_project_id, fm_user_id,
				 asset_types, comments, step, date):
		self.fm_project_id = fm_project_id # type: int
		self.fm_user_id = fm_user_id # type: int
		self.asset_types = asset_types # type: list
		self.comments = comments # type: list
		self.step = step # type: str
		self.date = date # type: dt.datetime

		self.errors = []
		self._get_fm_stuff()

	def __getitem__(self, key):
		return self.__dict__[key]

	def _handle_error(self, message):
		self.errors.append(message)
		if THROW_UP:
			raise Exception(message)

	def _get_fm_stuff(self):
		self.hours_row = None # type: dict|None
		self.activity = None # type: dict|None

		self.project = self.get_fm_project() # type: dict
		self.user = self.get_fm_user() # type: dict
		if self.errors:
			return

		self.activity = self.get_fm_activity() # type: dict
		if self.errors:
			return
		self.hours_row = self.get_fm_hours_row() # type: dict

	def get_fm_project(self):
		if not self.fm_project_id:
			self._handle_error('No Filemaker project id specified')
			return {}
		if self.fm_project_id in self._cache['project']:
			project = self._cache['project'][self.fm_project_id]
			self._log.debug('Using cached project {code}/{id}'.format(**project))
			return project

		query = 'SELECT * FROM qa_projects WHERE id=%s' % self.fm_project_id
		project = execute_fm_query(query, query_name='FileMakerData.get_fm_project')
		if project:
			self._cache['project'][project[0]['id']] = project[0]
			return project[0]
		else:
			self._handle_error('Found no FileMaker project with id %s' % self.fm_user_id)
			return {}

	def get_fm_user(self):
		if self.fm_user_id in self._cache['user']:
			user = self._cache['user'][self.fm_user_id]
			self._log.debug('Using cached user {firstname}/{id}'.format(**user))
			return user
		query = 'SELECT * FROM qa_employees_safe WHERE id=%s' % self.fm_user_id
		user = execute_fm_query(query, query_name='FileMakerData.get_fm_user')
		if user:
			self._cache['user'][user[0]['id']] = user[0]
			return user[0]
		else:
			self._handle_error('Found no FileMaker user with id %s' % self.fm_user_id)
			return {}

	def get_fm_activity(self):
		"""
		While Qshot tasks have steps that are just a text string, FM has
		corresponding activites on a per project basis. For assets, these are
		grouped by asset type, so that we have separate activities for char:model,
		char:rig, and so on. So we need to match on just step for sequences -
		and asset type + step for assets.

		For assets, also get asset activities that DO NOT have asset_type
		specified. Usually, QClock will try to find an ativity with matching
		asset type to write to, and fall back to prop for unknown asset types
		(vehicle, setdress, etc). However, we may have a single activity with no
		asset type specified for some steps - for example design.

		FixMe: This overlaps with ``get_activities()``
		"""
		logmsg =  '({project[name]}/{step}/{asset_types})'.format(**self.__dict__)
		if self.asset_types:
			assettype_clause = (" AND (qs_asset_type='%s'"
								" OR qs_asset_type=''"
								" OR qs_asset_type IS NULL)" % self.asset_types)
		else:
			assettype_clause= ''

		query = SELECT_FM_ACTIVITY.format(assettype_clause=assettype_clause, **self.__dict__)
		result = execute_fm_query(query, query_name='FileMakerData.get_fm_activity')

		if not result and self.asset_types:
			if self.asset_types in ('char', 'set', 'prop'):
				self._handle_error('Found no matching Qore activity for type/step %s/%s'
								   % (self.asset_types, self.step))
				_log2(self.errors[-1])
				return
			else:
				raise Exception('Found no matching Qore activity for type/step %s/%s'
								   % (self.asset_types, self.step))

		if len(result) > 1:
			ac_names = ['{label} ({id})'.format(**x) for x in result]
			self._handle_error('Found more than one matching activity: %s'
							   % ', '.join(ac_names))
			_log_error(self.errors[-1])
			return

		if not result:
			self._handle_error('Found no matching activity %s' % logmsg)
			_log_error(self.errors[-1])
			return

		if result[0]['ended_task']:
			self._handle_error('Activity has finished')
			_log_warn(self.errors[-1])
			return result[0]

		_log2(u"Found fm activity '%s' %s" % (result[0]['Name'], logmsg))
		return result[0]
	"""prefix =  '{project[name]}/{step}/{asset_types}:'.format(**self.__dict__)"""

	def get_fm_hours_row(self):
		"""Get the qa_hours row that corresponds to current project/step/user/day"""
		if self.errors:
			self._handle_error('Unable to get fm hours row')
			_log1(self.errors[-1])
			return

		query = SELECT_FM_HOURS.format(year=self.date.year,
									   month=self.date.month,
									   **self.__dict__)
		result = execute_fm_query(query, query_name='FileMakerData.get_fm_hours_row')
		if len(result)>1:
			raise Exception('Duplicate rows error')
		elif result:
			return result[0]

	def insert_hour_row(self):
		params = [
		    ('sheet_year',         self.date.year),
		    ('sheet_month',        self.date.month),
		    ('sheet_activity_id',  self.activity['id']),
			('sheet_employee_id',  self.fm_user_id),
			('activity_number',    self.activity['Number']),
		    ('activity_name',      self.activity['Name']),
		    ('activity_label',     self.activity['label']),
		    ('project_name',       self.project['name']),
		    ('activity_type',      1),
		    ('billable',           1),
		    ('project_id',         self.project['id'])
		    ]

		columns = ['`%s`' % x[0] for x in params]
		values = []
		for col, val in params:
			if isinstance(val, basestring):
				values.append("'%s'" % val)
			elif val is None:
				values.append('NULL')
			else:
				values.append(str(val))

		_log2('Insert fm hour row')

		""" for example...
		INSERT INTO qa_hours
		(`sheet_year`, `sheet_month`, `sheet_activity_id`, `sheet_employee_id`, `activity_name`, `activity_label`, `project_name`, `activity_type`, `billable`, `project_id`)
		VALUES (2022, 5, 200748, 375, 'FX', 'ASSET SIM', 'KuToppen3', 1, 1, 326)
		"""
		statement = ('INSERT INTO qa_hours\n(%s)\nVALUES (%s)'
					 % (', '.join(columns),  ', '.join(values)))
		if DRY_RUN:
			print('DRY RUN: {0}\n{1}\n{0}'.format('-'*100, statement))
			self.hours_row = {'id': 6666666666}
		else:
			execute_fm_query(statement, commit=True,
							 query_name='FileMakerData.insert_hour_row')

		self.hours_row = self.get_fm_hours_row()
		if not DRY_RUN:
			_log1('Inserted row %i' % self.hours_row['id'])

	def update_row(self, hours=None, comment=None):
		if hours is not None and comment is not None:
			columns = (u"`sheet_day_{day}` = {hours},"
					   u"`sheet_day_{day}_text` = '{comment}'")
		elif hours is not None:
			columns = u"`sheet_day_{day}` = {hours}"
		elif comment is not None:
			columns = u"`sheet_day_{day}_text` = '{comment}'"
		else:
			qshot.RAISE_HELL('Nothing to do here')
			return

		columns = columns.format(day=self.date.day, hours=hours, comment=comment)
		statement = FM_HOURS_UPDATE.format(columns=columns,
										   fm_hours_id=self.hours_row['id'])

		if DRY_RUN:
			print('DRY RUN: {0}\n{1}\n'.format('-'*100, statement))
		else:
			execute_fm_query(statement, commit=True,
							 query_name='FileMakerData.update_row')
		try:
			qdebug.stupid_unicode_printer('FileMakerData: %s' % statement)
		except:
			# unicode blablabla
			pass

def _key(tw):
	key = [typ(tw[k]) for typ, k in ((int, 'project_id'),
									 (int, 'user_id'),
									 #(str, 'Asset.type'),
									 (str, 'step'),
									 (str, 'date'))]
	if tw['Asset.id']:
		key.insert(2, str(tw['Asset.type']))
	elif tw['Sequence.id']:
		key.insert(2, 'Sequence')
	else:
		key.insert(2, 'none')
	return tuple(key)


class TaskWorkGroup(object):
	"""List of TaskWork rows, grouped by project_id, user_id, step, date"""
	def __init__(self, rows=None):
		rows = rows or []
		self.rows = rows

	def _get_value_from_all(self, key):
		"""Assert that certain columns have the same value in each TaskHour entry"""
		# Do NOT use this for Asset.code, Sequence.code
		values = set([tw[key] for tw in self])
		if len(values) > 1:
			raise Exception('Found more than value for key %s in %i entries'
							% (key, len(self)))
		return list(values)[0]

	def append(self, row):
		self.rows.append(row)

	def __iter__(self):
		return iter(self.rows)

	def __getitem__(self, key):
		return self.rows[key]

	def __len__(self):
		return len(self.rows)

	def _info_text(self):
		text = 'empty'
		if self.rows:
			tw = self.rows[0]
			text = ('({prj}: {usr}, {step}, {datestr} ({count} rows)'
					.format(prj=tw['Project.code'],
							usr = tw['User.shortname'],
							datestr=self.rows[0]['date'].strftime('%Y-%m-%d'),
							count = len(self),
							**self.rows[0]))
		return text

	def __repr__(self):
		return "<%s %s at %s>" % (self.__class__.__name__,
								  self._info_text(), hex(int(id(self))))


def get_taskworks(user_id=None, date=''):
	"""
	# Get all TaskWork rows for given user/date, as a dict keyed by
	project_id, user_id, step, date. Results look something like this... ::

       {(1007, 946, 'Prop', 'model', '2021-10-22'): [{'Asset.code': u'superLionBible',
                                                      'Asset.id': 11364L,
                                                      'Asset.type': u'Prop',
                                                      'Project.code': u'heltsuper',
                                                      'Project.fm': 191L,
                                                      'Sequence.code': None,
                                                      'Sequence.id': None,
                                                      'Task.code': u'superLionBible_model',
                                                      'Task.id': 236750L,
                                                      'Task.step': u'model',
                                                      'User.fm': 651L,
                                                      'User.shortname': u'Karoline E.',
                                                      'code': u'superLionBible',
                                                      'comment': None,
                                                      'date': datetime.date(2021, 10, 22),
                                                      'entity_type': u'Asset',
                                                      'hours': 2.0,
                                                      'id': 2102L,
                                                      'id_task': 236750L,
                                                      'name': u'heltsuper / superLionBible_model - Karoline E. (2021-10-22) False',
                                                      'project_id': 1007L,
                                                      'step': u'model',
                                                      'step_task': u'model',
                                                      'task_id': 236750L,
                                                      'user_id': 946L},
                                                     {'Asset.code': u'sandwichHedvig',
                                                      'Asset.id': 11366L ...}],
        (1007, 946, 'Vehicle', 'model', '2021-10-22'): [{'Asset.code': u'carSedan' ...},
                                                        {'Asset.code': u'carLeif' ...},
                                                        {'Asset.code': u'carHearse' ...}]}

	"""
	user_clause = ("\n\tAND TaskWork.user_id=%i" % user_id) if user_id else ''
	date_clause = ("\n\tAND TaskWork.date='%s'" % date) if date else ''

	query = SELECT_QS_HOURS.format(**locals())
	taskworks = api.execute_query(SELECT_QS_HOURS.format(**locals()))

	data = {}
	for tw in taskworks:
		if tw['Asset.id']:
			tw['entity_type'] = 'Asset'
		elif tw['Sequence.id']:
			tw['entity_type'] = 'Sequence'
		else:
			tw['entity_type'] = None

		# Set type on other asset types than 'Char', 'Set', 'Prop' to 'Prop'
		tw['Asset.type'] = _combine_asset_types(tw)
		key = _key(tw)
		data.setdefault(key, TaskWorkGroup())
		data[key].append(tw)
	return data

def _combine_asset_types(taskwork_entry):
	"""
	For any asset other than 'char', 'prop' and 'set', replace asset type with 'prop'.
	"""
	if taskwork_entry['entity_type']=='Asset':
		if taskwork_entry['Asset.type'].lower() not in ('char', 'prop', 'set'):
			return 'prop'
		return taskwork_entry['Asset.type'].lower()
	else:
		return ''

def save_activity(syncrow, report_text):
	if syncrow.errors:
		raise Exception('syncrow as errors')
	data = {}
	diff = syncrow.diff()

	if diff['hours']['fm'] is not None:
		diff['hours']['fm'] = float(diff['hours']['fm'])
	ac = syncrow.fm.activity
	hr = syncrow.fm.hours_row
	data = {
		'timelogs': [x['id'] for x in syncrow.taskworks],
		'fm_activity': {
			'id': ac['id'],
			'label': ac['label'],
			'qs': ('{qs_entity_type}/{qs_asset_type}/{qs_step}'
				   .format(**ac)),
			},
		'fm_hours_row': {
			'id': hr['id'],
			'hours': dict((d, float(hr['sheet_day_%i' % d]))
						   for d in range2(1, 32)
						   if hr['sheet_day_%i' % d])
			},
		'diff': diff
		}

	taskwork_ids = [x['id'] for x in syncrow.taskworks]
	id_hack = '|%s|' % '|'.join(map(str, taskwork_ids))
	activity = FEEDTABLE(code = id_hack,
						group = 'sync_fm_hours',
						text = report_text,
						entity_id = taskwork_ids[0],
						entity_type = 'TaskWork',
						entity_code = syncrow._id,
						data = data)
	activity.add_to_session()
	activity.commit()
	data['qshot_activity'] = activity.id

	tw_records = TaskWork.find(TaskWork.id.in_(taskwork_ids))
	for tw_record in tw_records:
		tw_record._metadata = json.dumps(data)
	TaskWork.commit()

	return activity


if __name__=="__main__":
	try:
		user_id = qshot.LoggedInUser.id
	except:
		user_id = -1

	import argparse
	parser = argparse.ArgumentParser()
	parser.add_argument('-a', '--all', action='store_true')
	parser.add_argument('-u', '--user',
						default=user_id, type=int)
	parser.add_argument('-d', '--date',
						default=dt.date.today().strftime('%Y-%m-%d'),
						type = lambda d: dt.datetime.strptime(d, '%Y-%m-%d').date())
	parser.add_argument('-p', '--preview', action='store_true')
	args = parser.parse_args()

	connection = connect_fm()
	if args.all:
		raise NotImplemented('batch_sync')
		syncer = batch_sync(args.preview)
	else:
		syncer = ShitShakerSync(args.user, args.date)
		if syncer.qs_hours:
			report = syncer.report()
			qdebug.stupid_unicode_printer(report)
			if not args.preview:
				syncer.sync()
		else:
			print('Nothing to do here')

	connection.close()