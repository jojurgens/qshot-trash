# -*- coding: cp1252-*-
# Note: We used to have an exporter by Benjamin which used Google API.
# Last seen here in commit 1ca247221698d91f4e3dbf83e657440e19147cd9
import time
import sys, os.path as opd

if __name__=='__main__':
	import os, sys, imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)


import qshot
from qshot.qsix import unicode, raw_input # AFTER setting sys.path!
from qshot import api, constants as c
import qshot.sql.helpers as sqh
from qshot.sql.schema import SCHEMA
import qshot.gui.readers.task as taskread
import qshot.gui.readers.taskwork as taskwork
from qshot.apps.export_data.export_tasks import config
from qshot.apps.export_data.export_tasks import writers
from qshot.sql.model import Task, TABLES

# -----------------------------------------------------------------------------
# Setup logging
from qshot import loggers
loggers.QSHOT_LOGGER.setLevel(loggers.NAG2)
MAIN_LOGGER = loggers.getLogger(__name__)
LOG = loggers.getLogger(__name__)

# Enable logging over TCP socket. To see the funky Qt logging gui, run logview
##loggers.addSocketHandler(loggers.QSHOT_LOGGER)
# -----------------------------------------------------------------------------

_PRINT_QUERIES = False # 'dev' in __file__.lower()

class TaskExporter(object):
	"""
	We have a bunch of writer classes - ``ExcelWriter``, ``TableWriter``,
	``CsvWriter``, ``OmniPlanWriter`` with corresponding methods on
	``TaskExporter`` - ``excel()``, ``csv()``, etc. The writers will use task
	data extracted by ``TaskExporter`` to write a file in the desired format.

	The main work is done by ``TaskExporter.extract_data()``.

	Args:
		link_type (link_type): *Asset, Seq* or *Shot*.
		projectname (str): The project's code.
		entity_id (list): Optional list of entities (assets, seqs or shots) to etract data for.
			The default is to use all entities of given ``link_type`` on given project
		decimal_point (str): '.' or ','
	"""
	_writer_classes = {} # Important! The writer classes must be added a the end of this script!
	"""List of available writers - Excel, OmniPlan, etc"""

	# The following list provides mapping between database column names,
	# gui friendly names and the specific names currently used in OmniPlan.
	# When exporting to Google Sheets/Excel, the `Pretty` names should probably be fine
	_columns = [ # entity
        # link_type qshot                Pretty              # OmniPlan        Ms Project
        ('all',     'link_id'          , 'Entity id'      ,  'entity id'     , 'qs Entity id'       ),
        ('all',     'link_type'        , 'Entity type'    ,  'entity type'   , 'qs Entity type'     ),
        ('Asset',   'asset_type'       , 'Asset type'     ,  'asset type'    , 'qs Asset type'      ),
        ('all',     'link_name'        , 'Entity'         ,  'entity'        , 'qs Entity'          ),
        ('all',     'id'               , 'Task id'        ,  'task id'       , 'qs Task id'         ),
        ('all',     'code'             , 'Task Name'      ,  'task name'     , 'Name'               ),
        ('all',     'step'             , 'Step'           ,  'step'          , 'qs Step'            ),
        ('all',     'status'           , 'Status'         ,  'status'        , 'qs Status'          ),
        ('all',     'assignee'         , 'Assignees'      ,  'username'      , 'ResourceNames'      ),
        ('all',     'assignee_id'      , 'Assignee ids'   ,  'user_id'       , 'qs User id'         ),
        ('all',     'bid_days'         , 'Bid Days'       ,  'bid_days'      , 'qs Bid Days'        ),
	    ('all',     'days_adjust'      , 'Days Adjust'    ,  'days_adjust'   , 'qs Days Adjust'     ),
        ('all',     c.TASK_WORKED      , 'Days Worked'    ,  'worked'        , 'qs Days Worked'     ),
        ('all',     c.TASK_REMAIN      , 'Days Remaining' ,  'remaining'     , 'qs Days Remaining'  ),

        ('Shot',     'seq id'          , 'seq id'         ,  'seq id'        ,  ''),
		('Shot',     'seq status'      , 'seq status'     ,  'seq status'    ,  ''),
		('Shot',     'seq title'       , 'seq title'      ,  'seq title'     ,  ''),
		('Shot',     'type'            , 'type'           ,  'type'          ,  ''),
		('Shot',     'seq frames'      , 'seq frames'     ,  'seq frames'    ,  ''),
		('Shot',     'seq seconds'     , 'seq seconds'    ,  'seq seconds'   ,  ''),
		('Shot',     'shot count'      , 'shot count'     ,  'shot count'    ,  ''),
		('Shot',     'seq location'    , 'seq location'   ,  'seq location'  ,  ''),
		('Shot',     'time of day'     , 'time of day'    ,  'time of day'   ,  ''),

        ('Sequence', 'seq id'          , 'seq id'         ,  'seq id'        ,  ''),
		('Sequence', 'seq status'      , 'seq status'     ,  'seq status'    ,  ''),
		('Sequence', 'seq title'       , 'seq title'      ,  'seq title'     ,  ''),
		('Sequence', 'type'            , 'type'           ,  'type'          ,  ''),
		('Sequence', 'seq frames'      , 'seq frames'     ,  'seq frames'    ,  ''),
		('Sequence', 'seq seconds'     , 'seq seconds'    ,  'seq seconds'   ,  ''),
		('Sequence', 'shot count'      , 'shot count'     ,  'shot count'    ,  ''),
		('Sequence', 'seq location'    , 'seq location'   ,  'seq location'  ,  ''),
		('Sequence', 'time of day'     , 'time of day'    ,  'time of day'   ,  ''),
        ('all',      'projectname'     , 'Project'        ,  'project'       ,  ''),
		]
	_columns = [dict(zip(('link_type', 'qshot', 'pretty', 'omniplan', 'msproject'), x))
                for x in _columns]

	def __init__(self, link_type, projectname, entity_ids=None, decimal_point='.'):
		self.link_type, self.projectname, self.entity_ids \
            = (link_type.capitalize(), projectname, entity_ids)
		self.rows = None
		self._query, self.tasks, self.entities = None, None, {}
		self._writers = {}
		self._decimal_point = decimal_point
		from qshot import Path
		self.project = api.ProjectCache.get(projectname)

	def fetch(self, limit=None, offset=None, **filters):

		# Start a new database connection, just to be on the safe side. When this
		# is run standalone, there is no point in doing so, but when TaskExporter is used
		# by a long running process - like QApi or Qshot gui - this can be quite
		# important. The HK database breaks connections after half an hour, so the
		# current session may be stale. Also, replacing the sssions, we ensure that there is no outdated data in memory that has been changed by someone else after it was fetched by the cirrent session.
		sqh.replace_sessions(caller='export_tasks')

		entities, tasks = [], []
		link_type = self.link_type

		# Construct the SqlAlchemy query. `Task.query` is a helper method that does
		# the same as calling `Task.session.query(Task)`. It takes several
		# arguments - order_by, limit, offset, joinedload, etc. For more advanced
		# operations, use the methods available on the `sqlalchemy.orm.Query`
		# object that is returned.
		# (https://docs.sqlalchemy.org/en/latest/orm/query.html#the-query-object)
		#
		# By default, retired records are excluded, but we may neeed them as well in
		# case we want to get rid of entries in Google/Excel for tasks that have
		# been retired in Qshot

		table = TABLES[link_type]
		joinload = ['tasks', 'sequence'] if link_type=='Shot' else ['tasks']
		query = table.query(joinedload=joinload)\
                     .filter(table.project_id==self.project.id)
		if filters:
			# Add filters to the query. Make sure you cast the query to a new
			# object (or replace the existing query instance) - the original one
			# remains unchanged
			query = query.filter(**filters)
		if limit:
			query = query.limit(limit)
		##if self.entity_ids:
		##	query = query.filter(table.id.in_(self.entity_ids))

		##if config.IGNORE_STEPS:
		## config.IGNORE_STEPS = ('mockup', 'sculpt', 'editorial', 'animatic')
		##	# We have a few task steps that the production managers arent't
		##	# interested in. Should probably make a config for that somewhere
		##	query.filter(Task.step.notin_(config.IGNORE_STEPS))

		##if self.entity_ids:
		##	column = getattr(Task, self.link_type+'_id')
		##	query = query.filter(table.id.in_(self.entity_ids))
		if self.entity_ids:
			raise NotImplementedError('entity_ids')

		if _PRINT_QUERIES:
			sqh.print_query(query)
		tm = time.time()
		entities = query.all()

		if len(entities)>1000:
			print('\nFetched %i %ss in %1f seconds\n'
				  % (len(entities), link_type.lower(), time.time()-tm, ))

		# Fetch tasks, since we need to eagerload users. Maybe that can be done
		# when eagerloading tasks on Shot/Asset?
		# Node.children.property.strategy.join_depth or something like that
		taskquery = Task.query(joinedload=['users', link_type.lower()], precommit=False)\
                        .filter(Task.link_type==link_type,
                                Task.project_id==self.project.id)\
                        .order_by(Task.code)
		## Task.sequence_id.in_([4710, 4711, 4805])

		tm = time.time()
		tasks = taskquery.all()

		if _PRINT_QUERIES:
			print('-'*100)
			sqh.print_query(taskquery)
			print('Fetched %i tasks in %1f seconds\n'
				  % (len(tasks), time.time()-tm, ))
		elif len(tasks)>1000:
			print('\nFetched %i tasks in %1f seconds\n'
				  % (len(tasks), time.time()-tm, ))

		for t in tasks:
			t.ENTITY = getattr(t, self.link_type.lower())
			t.ENTITY_ID = getattr(t, self.link_type.lower()+'_id')

		if config.ASSERTS and not limit: # just chekin'
			tasks2 = [entity for entity in entities
                      for t in entity.tasks if not t.retired]

			tasks3 = []
			for entity in entities:
				tasks3.extend([t for t in entity.tasks if not t.retired])
			if not len(tasks) == len(tasks2) == len(tasks3):
				raise Exception('%i %s %s' % (len(tasks), len(tasks2), len(tasks3)))

		##if link_type=='Asset':
		# Qclock ugliness
		tasksworks, _ = taskwork.get_taskworks(link_type, tasks)
		for t in tasks:
			tw_for_this_task = tasksworks.get(t.id)
			merged = taskwork._merge_qore_triptex_hours(t, tw_for_this_task,
														delete_none_asset_entries=link_type=='Asset')
			t.__dict__.update(merged)
		##else:
		##	for t in tasks:
		##		t.__dict__[c.TASK_WORKED] = ''
		##		t.__dict__[c.TASK_REMAIN] = ''
		self.query, self.tasks = (query, tasks)
		return (query, entities, tasks)


	def __fetch_api(self, **kwargs):
		"""
		Pretty much the same as ``fetch()``, but uses Qshot's api rather than
		SqlAlchemy. ``limit`` and ``offset`` arguments not supported.
		"""
		raise NotImplementedError('This only works in api-refactor branch')
		LOG.debug('')
		from qshot.api import find
		filters = [['projectname', 'is', self.projectname],
		           ['link_type', 'is', self.link_type]]

		for k, v in kwargs.items():
			filters.append([k, 'is', v])

		if self.entity_ids:
			filters.append(['asset_id', 'is_not', self.entity_ids])

		if config.IGNORE_STEPS:
			filters.append(['step', 'is_not', config.IGNORE_STEPS])

		tasks = find('Task', filters, include_retired=True)

		# `joinedload` argument not implemented yet, but this achieves the same:
		tasks.users # type: ignore
		tasks.assets # type: ignore
		return tasks

	def extract_data(self, tasks=None, **filters):
		LOG.debug('')
		if tasks is None:
			if not self.tasks:
				self.fetch(**filters)
			tasks = self.tasks

		rows = []
		schema = SCHEMA['Task']

		for t in sorted(tasks, key=lambda t: t.code.lower()):
			entry = TaskEntry(self.link_type, t, self._decimal_point)
			if not entry._ignore:
				rows.append(entry)
		self.rows = rows
		return self

	def _get_writer(self, writertype, refresh, **kwargs):
		if not self.rows or refresh:
			self.extract_data().rows

		if writertype not in self._writers or refresh:
			writer_class = self._writer_classes[writertype]
			w = writer_class(self.projectname, self.link_type,
                             self._columns, self.rows, **kwargs)
			self._writers[writertype] = w
		return self._writers[writertype]

	def table(self, refresh=False):
		writer = self._get_writer('table', refresh)
		return writer

	def csv(self, refresh=False): #msproject=False):
		rows = self.rows or self.extract_data().rows
		writer = self._get_writer('csv', refresh) # type: writers.CsvWriter
		return writer

	def omniplan(self, refresh=False):
		writer = self._get_writer('omniplan', refresh) # type: writers.OmniPlanWriter
		return writer

	def excel(self, refresh=False):
		writer = self._get_writer('excel', refresh) # type: writers.ExcelWriter
		return writer


class TaskEntry(qshot.sdict):
	"""
	Represents one row/one task. Data is formatted like this:

	  {'assignee': u'Bobby',
	  'assignee_id': 898,
	  'bid_days': 18.5625,
	  'code': u'q001.0_s001.0_anim',
	  'days_adjust': 0,
	  'id': 162029,
	  'link_id': 42918,
	  'link_name': u'q001.0_s001.0',
	  'link_type': u'Shot',
	  'remaining': 2.5925,
	  'seq frames': 1782,
	  'seq id': 3524,
	  'seq location': None,
	  'seq seconds': u'74',
	  'seq status': u'ip',
	  'seq title': u'q001.0 - Forest Mouse chase',
	  'shot count': 15,
	  'status': u'fin',
	  'step': u'anim',
	  'time of day': None,
	  'type': u'production',
	  'worked': 15.97}

	"""
	def __init__(self, link_type, task, decimal_point):
		self._task = task
		self._link_type = link_type
		self._ignore = False
		self._decimal_point = decimal_point
		self.main()

	def __repr__(self):
		return ("<TaskEntry (%s) at %s>"
				% (self._task['code'], str(hex(id(self)).upper().replace('X', 'x'))[0:-1]))

	def main(self):
		t = self._task
		schema = SCHEMA['Task']
		if t.status=='omt' or t.step in config.IGNORE_STEPS:
			# Not quite sure how to handle omitted tasks. An omitted task is
			# not meant to be worked on, and by default, the production
			# managers prefer to leave them out of any Google/Excel sheets -
			# so if the task doesn't exist in the sheet, don't create it.
			# However, there are lots of cases where the task does exist in
			# the sheet with a different status, as it has just been set to
			# Omit in Qshot. In those cases the task needs to be changed in
			# the sheet as well, so we do need to include them
			self._ignore = True
			return

		data = self.__dict__
		for col in [c.TASK_WORKED, c.TASK_REMAIN, 'id', 'step', 'status', 'code',
					'bid_days', 'days_adjust']:
			v = t[col]
			if v is None:
				# Set default values on columns that are NULL in the database.
				# Perhaps we should set int/float columns to empty strings
				# in the sheet to '' as well - empty columns are easier on
				# the eye than lots and lots of cells with value 10
				if schema[col]['type'] in ('Integer', 'Float'):
					v = 0
				else:
					v = ''

			elif col in (c.TASK_WORKED, c.TASK_REMAIN) or schema[col]['type']=='Float':
				# Eehhrrm, MsProject at least needs floats to have ',' as
				# decimal points when parsing a csv. Probably Excel as
				# well - no idea about how this works with Google apis.
				# Leave a comment in this spot when you've figured it out!
				#
				# Benjamin says: Google requires ".", but we do it in export_gspread.
				# Refactor required for a sane fix (putting formatting into the writers)
				if self._decimal_point == ',':
					v = str(v).replace('.',',')
			data[col] = v

		if t.link_type=='Sequence':
			# Some bug with users on seq tasks For example, bukkene q056.0_anim has
			# usernames string 'Maar P, Morten', which is correct but task.users is
			# [<User(login='David.Beer', id=913)>] I dont have time to fuigure out
			# at which point this goes wrong, so we\ll just trust the usernames
			# string, since that is what's diosplayed in Qshot gui
			if t.users:
				if t.usernames == t.users[0].shortname:
					data['assignee'] = t.users[0].shortname
					data['assignee_id'] = t.users[0].id
				else:
					print('user/usernames mismatch: %s / %s on %s' % (t.users[0].shortname, t.usernames, t))
					data['assignee'] = t.usernames.replace(',', ';')
					data['assignee_id'] = ''
			else:
				if t.usernames:
					print("user not set, using usernames '%s' on %s" % (t.usernames, t))
				data['assignee'] = t.usernames.replace(',', ';')
				data['assignee_id'] = ''
		elif t.users:
			# There's quite a bunch of ways that names are stored in the
			# database. `shortname` is what the users see in Qshot, but
			# usually the most correct one is `ms_project_name`, which matches
			# the full user name in Active Directory. I don't really remember,
			# so feel free to ask
			#
			# While Task.users <-> User.tasks is an m2m relationship, we only
			# support one user assigned to each task on shots and assets,
			# so using the first member of the list is completely safe here
			data['assignee'] = t.users[0].shortname # t.users[0].ms_project_name or
			data['assignee_id'] = t.users[0].id
		else:
			data['assignee'] = ''
			data['assignee_id'] = ''

		if self._link_type=='Asset':
			data['asset_type'] = t.asset.type  # shots not implemented here yet
		else:
			if self._link_type == 'Sequence':
				seq = t.sequence
			else:
				if not t.shot.sequence:
					print (t.shot)
					return
				seq = t.shot.sequence

			data['seq id']      = seq.id
			data['seq status']  = seq.status
			data['seq title']   = '%s - %s' % (seq.code, seq.title)
			data['type']        = seq.sequence_type
			data['seq frames']  = seq.cut_duration
			data['seq seconds'] = seq.seconds
			data['shot count']  = seq.shot_count
			data['seq location']= unicode(seq.location).replace(', ', ' ')
			data['time of day'] = seq.time_of_day

		data['link_id'] = t.ENTITY_ID  # shots not implemented here yet
		data['link_name'] = t.ENTITY.code
		data['link_type'] = t.link_type
		data['projectname'] = t.projectname


# Register writers
for w in (writers.ExcelWriter, writers.TableWriter, writers.CsvWriter, writers.OmniPlanWriter):
	TaskExporter._writer_classes[w.type] = w

def run(save_format, entity_type, projectname, targetdir=config.DEFAULT_SAVEDIR,
		entity_ids=None, show_file=False, append_date=False, project_subfolder=False):
	# Init the exporter, but don't fetch any data.
	exporter = TaskExporter(entity_type, projectname, entity_ids=entity_ids)

	# Fetch all tasks
	exporter.extract_data()
	if not exporter.tasks:
		print('No tasks found for %ss on %s. Skip writing file' % (entity_type.lower(), projectname))
		return exporter, None, ''

	# The writers are separate classes - ExcelWriter, TableWriter, CsvWriter, OmniPlanWriter, etc
	# We will call the corresponding method on `TaskExporter` method for the writers we want to run
	if save_format=='all':
		writer_methods = [getattr(exporter, name)
						  for name in TaskExporter._writer_classes.keys()
						  if name!='table']
	else:
		writer_methods = [getattr(exporter, save_format)]

	for writerfunc in writer_methods:
		print('\n\n{0}\n{1}\n{0}'.format('*'*300, writerfunc.__name__))
		writer = writerfunc() # eg TaskExporter.omniplan()
		print('')
		if writer is not exporter.table:
			writer.print_table(20)
		fp = writer.save(folderpath = targetdir,
						 append_date = append_date,
						 project_subfolder = project_subfolder,
						 projectname = projectname)
		print(fp)

	if show_file:
		from qshot import Path
		Path.selectfile(fp)

	return exporter, writer, fp

"""
from .export_tasks import *

def _test_omniplan_writer__assets():
	# dirty unittest hack - just assert that the text is what we expect
	exporter, writer, filepath = run('omniplan', 'Asset', 'reven',
									 config.DEFAULT_SAVEDIR+'/unittests', show_file=1)

def _test_omniplan_writer__shot():
	# dirty unittest hack - just assert that the text is what we expect
	exporter, writer, filepath = run('omniplan', 'Shot', 'reven',
									 config.DEFAULT_SAVEDIR+'/unittests', show_file=1)
	import csv
	with open(filepath, 'rt') as f:
		reader = csv.reader(f)#, dialect='tabarooni')
		raw_rows = [row for row in reader]
	headers = raw_rows[0]
	rows = [dict(zip(headers, [x for x in row])) for row in raw_rows[1:] if row]
	nisse_rows = [row for row in rows if row['entity']=='nisse']
	assert nisse_rows == [
		{'username': '', 'task id': '171899', 'asset type': 'Char', 'entity id': '9542', 'days_adjust': '0', 'bid_days': '0', 'entity': 'nisse', 'step': 'assfx', 'status': 'fin', 'entity type': 'Asset', 'worked': '0', 'task name': 'nisse_assfx', 'remaining': '0'},
		{'username': '', 'task id': '155547', 'asset type': 'Char', 'entity id': '9542', 'days_adjust': '0', 'bid_days': '0', 'entity': 'nisse', 'step': 'design', 'status': 'fin', 'entity type': 'Asset', 'worked': '0', 'task name': 'nisse_design', 'remaining': '0'},
		{'username': 'Henrik', 'task id': '161571', 'asset type': 'Char', 'entity id': '9542', 'days_adjust': '0', 'bid_days': '0', 'entity': 'nisse', 'step': 'groom', 'status': 'fin', 'entity type': 'Asset', 'worked': '0', 'task name': 'nisse_groom', 'remaining': '0'},
		{'username': 'Julian', 'task id': '155563', 'asset type': 'Char', 'entity id': '9542', 'days_adjust': '0', 'bid_days': '0', 'entity': 'nisse', 'step': 'look', 'status': 'fin', 'entity type': 'Asset', 'worked': '5.87', 'task name': 'nisse_look', 'remaining': '-5.87'},
		{'username': 'Julian', 'task id': '155555', 'asset type': 'Char', 'entity id': '9542', 'days_adjust': '0', 'bid_days': '0', 'entity': 'nisse', 'step': 'model', 'status': 'fin', 'entity type': 'Asset', 'worked': '7.0', 'task name': 'nisse_model', 'remaining': '-7.0'},
		{'username': 'Frode',  'task id': '152716', 'asset type': 'Char', 'entity id': '9542', 'days_adjust': '0', 'bid_days': '0', 'entity': 'nisse', 'step': 'rig', 'status': 'fin', 'entity type': 'Asset', 'worked': '4.61', 'task name': 'nisse_rig', 'remaining': '-4.61'},
		{'username': '',       'task id': '155571', 'asset type': 'Char', 'entity id': '9542', 'days_adjust': '0', 'bid_days': '0', 'entity': 'nisse', 'step': 'shapes', 'status': 'fin', 'entity type': 'Asset', 'worked': '4.8', 'task name': 'nisse_shapes', 'remaining': '-4.8'}]
"""

def _argparse():
	def str_to_list(value):
		if value:
			if value.endswith(','):
				value = value[:-1]
			if all([x.isdigit() for x in value]):
				return int(value)
		return value

	import argparse
	parser = argparse.ArgumentParser()
	parser.add_argument('-project', nargs='*', type=str_to_list)
	parser.add_argument('-format', type=str, default='omniplan')
	parser.add_argument('-entity_type', nargs='*',
						default=['Asset', 'Sequence'], type=str_to_list)
	parser.add_argument('-output_dir', type=str, default=r'C:\qvisten_pipeline\qshot_dump')
	parser.add_argument('-show', action='store_true')
	parser.add_argument('-all', action='store_true')
	parser.add_argument('-test', action='store_true')
	parser.add_argument('-interactive', action='store_true')
	parser.add_argument('-append_date', action='store_true')
	parser.add_argument('-project_subfolder', action='store_true')
	return parser

if __name__=="__main__":
	print(' '.join(sys.argv))
	args = _argparse().parse_args()
	files = []
	if args.test:
		from qshot.apps.export_data.export_tasks import _tests
		_tests._test_omniplan_writer__shot()
		_tests._test_omniplan_writer__assets()
	elif args.all:
		projects = api.find('Project', status='Active')
		for prj in projects:
			exporter, writer, fp1 = run('omniplan', 'Asset', prj.code,
										args.output_dir, show_file=False)
			exporter, writer, fp2 = run('omniplan', 'Sequence', prj.code,
										args.output_dir, show_file=False)
			files.extend([fp1, fp2])
	else:
		for project in args.project:
			for entity_type in args.entity_type:
				exporter, writer, fp = run(save_format = args.format,
										   entity_type = entity_type,
										   projectname = project,
										   targetdir = args.output_dir,
										   append_date = args.append_date,
										   project_subfolder = args.project_subfolder
										   )
				if fp:
					files.append(fp)
	if args.show:
		opened_dirs = []
		for fp in files:
			if fp.parent not in opened_dirs:
				fp.selectfile()
				opened_dirs.append(fp.parent)
	if args.interactive:
		raw_input('\nDone. You can close this window now.\n')


#  omniplan Asset kardemommeby \\qfile02\pipeline\Schedule\qshot_dump
# -format omniplan -entity_type Asset -project sabeltann2 -output_dir C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\apps\export_data\export_tasks