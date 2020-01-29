# -*- coding: cp1252-*-
"""
Old shit code, still used buy gui. Proper version is in
C:\qvisten_pipeline\qshit-dev\qshot\apps\export_data\export_tasks
"""
from __future__ import print_function
import sys, os.path as opd

if __name__=='__main__':
	import os, sys, imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)

from qshot.sql.model import Task, TABLES
from qshot.sql.schema import SCHEMA
import config
import writers

# -----------------------------------------------------------------------------
# Setup logging
import qshot.loggers2 as loggers
loggers.QSHOT_LOGGER.setLevel(loggers.NAG2)
_LOGNAME = loggers.getLogName(__file__)
MAIN_LOGGER = loggers.getLogger(loggers.getLogName(__file__))
LOG = loggers.getLogger(_LOGNAME)

# Enable logging over TCP socket. To see the funky Qt logging gui, run
# qshot\external\logview\MAIN.pyw
loggers.addSocketHandler(loggers.QSHOT_LOGGER)
# -----------------------------------------------------------------------------


# qshot columns	entity id	entity type	asset type	entity	task id	task name	step	username	status	bid_days	worked	days_adjust	remaining
#qshot columns	task id	task name	step	username	status	bid_days	worked	days_adjust	remaining	seq code	seq id	seq status	seq title	priority	type	seq frames	seq seconds	shot count	location	time of day	char	projectName	tags

class TaskExporter(object):
	_writer_classes = {} # Important! The writer classes must be added a the end of this script!

	# The following list provides mapping between database column names,
	# gui friendly names and the specific names currently used in Microsoft Project.
	# When exporting to Google Sheets/Excel, the `Pretty` names should probably be fine
	_columns = [
        # tasktype  qshot              Pretty                # OmniPlan        Ms Project
        ('all',     'link_id'          , 'Entity id'      ,  'entity id'     , 'qs Entity id'       ),
        ('all',     'link_type'        , 'Entity type'    ,  'entity type'   , 'qs Entity type'     ),
        ('ass',     'asset_type'       , 'Asset type'     ,  'asset type'    , 'qs Asset type'      ),
        ('all',     'link_name'        , 'Entity'         ,  'entity'        , 'qs Entity'          ),
        ('all',     'id'               , 'Task id'        ,  'task id'       , 'qs Task id'         ),
        ('all',     'code'             , 'Task Name'      ,  'task name'     , 'Name'               ),
        ('all',     'step'             , 'Step'           ,  'step'          , 'qs Step'            ),
        ('all',     'status'           , 'Status'         ,  'status'        , 'qs Status'          ),
        ('all',     'assignee'         , 'Assignees'      ,  'username'      , 'ResourceNames'      ),
        ('all',     'assignee_id'      , 'Assignee ids'   ,  'user_id'       , 'qs User id'         ),
        ('all',     'bid_days'         , 'Bid Days'       ,  'bid_days'      , 'qs Bid Days'        ),
        ('all',     'days_adjust'      , 'Days Adjust'    ,  'days_adjust'   , 'qs Days Adjust'     ),
        ('all',     'worked'           , 'Days Worked'    ,  'worked'        , 'qs Days Worked'     ),
        ('all',     'remaining'        , 'Days Remaining' ,  'remaining'     , 'qs Days Remaining'  ), ]

		#('seq',     'sequence.code',                'seq code'),
		#('seq',     'sequence.id',                  'seq id'),
		#('seq',     'sequence.status',              'seq status'),
		#('seq',     'sequence.code-title',          'seq title'),
		#('seq',     'sequence.priority',            'priority'),
		#('seq',     'sequence.sequence_type',       'type'),
		#('seq',     'sequence.cut_duration',        'seq frames'),
		#('seq',     'sequence.seconds',             'seq seconds'),
		#('seq',     'sequence.shotcount',           'shot count'),
		#('seq',     'sequence.location',            'location'),
		#('seq',     'sequence.time_of_day',         'time of day'),
		#('seq',     'sequence.char',                'char'),
		#('seq',     'sequence.projectname',         'projectName'),
		#('seq',     'sequence.tags',                'tags'),

	_columns = [dict(zip(('tasktype', 'qshot', 'pretty', 'omniplan', 'msproject'), x))
                for x in _columns]

	def __init__(self, link_type, projectname, entity_ids=None, decimal_point='.', use_sqalchemy=True):
		self.link_type, self.projectname, self.entity_ids \
            = (link_type, projectname, entity_ids)
		#if self.link_type=='Asset':
		#	self.columns = self._columns
		#else:
		#	self.columns = self._columns[:]
		#	self.columns.pop(self.columns.index(('asset_type', 'Asset type', 'qs Asset type')))

		self.rows = None
		self._query, self.tasks, self.entities = None, None, {}
		self._writers = {}
		self._decimal_point = decimal_point
		self._use_sqalchemy = use_sqalchemy

	def fetch(self, limit=None, offset=None, **filters):
		if self._use_sqalchemy:
			query, entities, tasks = self._fetch_sqlalchemy(limit, offset, **filters)
		else:
			# self._fetch_api not supported yet, so just use SqlAlchemy
			raise NotImplementedError('api fetching')
			##self.tasks = self._fetch_api(**filters)

		self.query, self.tasks = (query, tasks)
		self.entities['Asset'] = entities
		return self.tasks

	def _fetch_sqlalchemy(self, limit=None, offset=None, **filters):
		# Construct the SqlAlchemy query. `Task.query` is a helper method that
		# does the same as calling `Task.session.query(Task)`. It takes several
		# arguments - order_by, limit, offset, joinedload, etc. For more advanced
		# operations, use the methods available on the `sqlalchemy.orm.Query` object
		# that is returned. (https://docs.sqlalchemy.org/en/latest/orm/query.html#the-query-object)
		#
		# By default, retired records are excluded, but we may neeed them as well in
		# case we want to get rid of entries in Google/Excel for tasks that have
		# been retired in Qshot

		#sqh.replace_sessions()
		entities, tasks = [], []
		link_type = self.link_type

		table = TABLES[link_type]
		query = table.query(joinedload=['tasks'], precommit=True)\
                     .filter(table.projectname==self.projectname)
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
		##	# Note the difference between `filter_by()` above, which takes normal
		##	# keyword arguments, and `filter()` here, which takes SqlAlchemy
		##	# expressions as positional arguments. We need to use the latter when
		##	# we want to construct more complex causes, such as `foo IN [1, 2, 3]`
		##	column = getattr(Task, self.link_type+'_id')
		##	query = query.filter(table.id.in_(self.entity_ids))

		##import qshot.sql.helpers as sqh; sqh.print_query(query)
		entities = query.all()

		# Fetch tasks, since we need to eagerload users. Maybe that can be done
		# when eagerloading tasks on Shot/Asset?
		# Node.children.property.strategy.join_depth or something like that
		taskquery = Task.query(joinedload=['users', link_type.lower()], precommit=False)\
                        .filter(Task.link_type==link_type,
                                Task.projectname==self.projectname)
		tasks = taskquery.all()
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

		return (query, entities, tasks)
		#return self

	def _fetch_api(self, **kwargs):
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
		tasks.users
		tasks.assets
		return tasks

	def extract_data(self, tasks=None, **filters):
		LOG.debug('')
		if tasks is None:
			if not self.tasks:
				self.fetch(**filters)
			tasks = self.tasks

		self.fetch(**filters)
		rows = []
		column_names = [x['qshot'] for x in self._columns]
		schema = SCHEMA['Task']

		for t in sorted(tasks, key=lambda t: t.code.lower()):#[:22]:
			if t.status=='omt' or t.step in config.IGNORE_STEPS:
				# Not quite sure how to handle omitted tasks. An omitted task is
				# not meant to be worked on, and by default, the production
				# managers prefer to leave them out of any Google/Excel sheets -
				# so if the task doesn't exist in the sheet, don't create it.
				# However, there are lots of cases where the task does exist in
				# the sheet with a different status, as it has just been set to
				# Omit in Qshot. In those cases the task needs to be changed in
				# the sheet as well, so we do need to include them
				continue

			data = {}
			for col in ['id', 'step', 'status', 'code', 'bid_days', 'days_adjust',
                      'worked', 'remaining']:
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

					##if schema[col]['type'] in ('Integer', 'Float'):
					##	assert v == 0
					##else:
					##	assert v == ''

				elif schema[col]['type']=='Float':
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

			if t.users:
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

			if self.link_type=='Asset':
				data['asset_type'] = t.asset.type  # shots not implemented here yet
			else:
				# shots/sequences not implemented here yet
				LKGLIGKHGKHGLHGKHGKHGKHGKHG(__KKJKJKJKJKJKKJK='(*(*(*(*(*')
				data['asset_type'] = 's'

			data['link_id'] = t.ENTITY_ID  # shots not implemented here yet
			data['link_name'] = t.ENTITY.code
			data['link_type'] = t.link_type
			rows.append(data)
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
		isinstance(writer, writers.TableWriter)
		return writer

	def csv(self, refresh=False): #msproject=False):
		rows = self.rows or self.extract_data().rows
		writer = self._get_writer('csv', refresh)
		isinstance(writer, writers.CsvWriter)
		return writer

	def omniplan(self, refresh=False):
		writer = self._get_writer('omniplan', refresh)
		isinstance(writer, writers.OmniPlanWriter)
		return writer

	def excel(self, refresh=False):
		writer = self._get_writer('excel', refresh)
		isinstance(writer, writers.ExcelWriter)
		return writer


# Register writers
for w in (writers.ExcelWriter, writers.TableWriter, writers.CsvWriter, writers.OmniPlanWriter):
	TaskExporter._writer_classes[w.type] = w


if __name__=="__main__":
	save_format, entity_type, projectname, targetdir = sys.argv[1:]
	dump = TaskExporter(entity_type, projectname)
	if save_format=='all':
		writer_methods = [getattr(dump, name)
						  for name in TaskExporter._writer_classes.keys()
						  if name!='table']
	else:
		writer_methods = getattr(dump, save_format),

	for writerfunc in writer_methods:
		print('\n\n{0}\n{1}\n{0}'.format('*'*300, writerfunc.__name__))
		writer = writerfunc()
		writer.print_()
		print('')
		if writer is not dump.table:
			writer.print_table()
		fp = writer.save(targetdir)
		print(fp)
	os.startfile(targetdir)
