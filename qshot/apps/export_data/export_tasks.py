# -*- coding: cp1252-*-
"""
Old shit code, still used buy gui. Proper version is in
C:\qvisten_pipeline\qshit-dev\qshot\apps\export_data\export_tasks
"""
from __future__ import print_function
import os, sys, time, os.path as opd
if 'qshot-dev' not in __file__:
	sys.path.append(opd.normpath(opd.expandvars(r'$QSHOT_ROOTDIR/qshot3')))

import qshot
from qshot import Path
from qshot.sql.model import Asset, Shot, Task, TABLES
from qshot.sql.schema import SCHEMA
import qshot.sql.helpers as sqh
ASSERTS = False

DEFAULT_SAVEDIR = r'c:\qvisten_pipeline\qshot_dump'
DEFAULT_FILENAME = '%s_%s'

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

	def __init__(self, link_type, projectname, entity_ids=None, decimal_point='.'):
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

	def fetch(self, limit=None, offset=None, **filters):
		#sqh.replace_sessions()
		entities, tasks = [], []
		link_type = self.link_type

		table = TABLES[link_type]
		query = table.query(joinedload=['tasks'], precommit=True)\
                     .filter(table.projectname==self.projectname)
		if limit:
			query = query.limit(limit)
		if filters:
			query = query.filter(**filters)
		if self.entity_ids:
			query = query.filter(table.id.in_(self.entity_ids))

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

		if ASSERTS and not limit: # just chekin'
			tasks2 = [entity for entity in entities
                      for t in entity.tasks if not t.retired]

			tasks3 = []
			for entity in entities:
				tasks3.extend([t for t in entity.tasks if not t.retired])
			if not len(tasks) == len(tasks2) == len(tasks3):
				raise Exception('%i %s %s' % (len(tasks), len(tasks2), len(tasks3)))

		if ASSERTS:
			sq_table, sq_query, sq_records, sq_tasks = \
			    self._fetch_sqlalchemy(**filters)

			assert sq_table is table
			assert str(sq_query) == str(query)
			assert len(sq_records) == len(entities)
			assert len(sq_tasks) == len(tasks)

		self.query, self.tasks = (query, tasks)
		self.entities[link_type] = entities
		return self

	def _fetch_sqlalchemy(self, limit=None, offset=None, **filters):
		#sqh.replace_sessions()
		entities, tasks = [], []
		link_type = self.link_type

		table = TABLES[link_type]
		query = table.query(joinedload=['tasks'], precommit=True)\
                     .filter(table.projectname==self.projectname)
		if filters:
			# Add filters to the query. Make sure you cast the result to a new
			# object (or replace the existing query instance) - the original one
			# remains unchanged
			query = query.filter(**filters)
		if limit:
			query = query.limit(limit)

		##if IGNORE_STEPS:
		## IGNORE_STEPS = ('mockup', 'sculpt', 'editorial', 'animatic')
		##	# We have a few task steps that the production managers arent't
		##	# interested in. Should probably make a config for that somewhere
		##	query.filter(Task.step.notin_(IGNORE_STEPS))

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

		if ASSERTS and not limit: # just chekin'
			tasks2 = [entity for entity in entities
                      for t in entity.tasks if not t.retired]

			tasks3 = []
			for entity in entities:
				tasks3.extend([t for t in entity.tasks if not t.retired])
			if not len(tasks) == len(tasks2) == len(tasks3):
				raise Exception('%i %s %s' % (len(tasks), len(tasks2), len(tasks3)))

		return (table, query, entities, tasks)
		#return self

	def _fetch_api(self, **kwargs):
		"""
		Pretty much the same as ``fetch()``, but uses Qshot's api rather than
		SqlAlchemy. ``limit`` and ``offset`` arguments not supported.
		"""
		raise NotImplementedError('This only works in entity-refactor branch')
		LOG.debug('')
		from qshot.api import find
		filters = [['projectname', 'is', self.projectname],
		           ['link_type', 'is', self.link_type]]

		for k, v in kwargs.items():
			filters.append([k, 'is', v])

		if self.entity_ids:
			filters.append(['asset_id', 'is_not', self.entity_ids])

		if IGNORE_STEPS:
			filters.append(['step', 'is_not', IGNORE_STEPS])

		tasks = find('Task', filters, include_retired=True)

		# `joinedload` argument not implemented yet, but this achieves the same:
		tasks.users
		tasks.assets
		return tasks

	def extract_data(self, tasks=None, **filters):
		if tasks is None:
			if not self.tasks:
				self.fetch(**filters)
			tasks = self.tasks

		self.fetch(**filters)
		rows = []
		column_names = [x['qshot'] for x in self._columns]
		schema = SCHEMA['Task']

		for t in sorted(tasks, key=lambda t: t.code.lower()):#[:22]:
			if t.status=='omt' or t.step in ('mockup','sculpt'):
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
					if col in ('bid_days','days_adjust','worked','remaining',):
						v = 0
					else:
						v = ''

					if schema[col]['type'] in ('Integer', 'Float'):
						assert v == 0
					else:
						assert v == ''

				elif col in ('bid_days','days_adjust','worked','remaining',):
					# Eehhrrm, MsProject at least needs floats to have ',' as
					# decimal points when parsing a csv. Probably Excel as
					# well - no idea about how this works with Google apis.
					# Leave a comment in this spot when you've figured it out!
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
				LKGLIGKHGKHGLHGKHGKHGKHGKHG(KKJKJKJKJKJKKJK='(*(*(*(*(*')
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
		isinstance(writer, TableWriter)
		return writer

	def csv(self, refresh=False): #msproject=False):
		rows = self.rows or self.extract_data().rows
		writer = self._get_writer('csv', refresh)
		isinstance(writer, CsvWriter)
		return writer

	def omniplan(self, refresh=False):
		writer = self._get_writer('omniplan', refresh)
		isinstance(writer, OmniPlanWriter)
		return writer

	def excel(self, refresh=False):
		writer = self._get_writer('excel', refresh)
		isinstance(writer, ExcelWriter)
		return writer


class Writer(object):
	ext = None
	def __init__(self, projectname, link_type, columns, rows):
		self.projectname = projectname
		self.link_type = link_type
		self.columns = columns
		self.rows = rows
		self.data = None

	def _build(self):
		raise RuntimeError('build method must be implemented in subclass')

	def print_(self):
		data = self.data or self._build()
		print(data)

	def _build_table(self):
		from qshot.lib.prettytable import PrettyTable
		column_names = [x['qshot'] for x in self.columns]

		t = PrettyTable(column_names)
		t.sortby = "code"
		t.float_format = "1.1f"
		for c in column_names:
			t.align[c]='r' if c in ('bid_days','days_adjust','worked','remaining','assignee_id') else 'l'

		for row in self.rows:
			row = [row[c] for c in column_names]
			t.add_row(row)
		return t

	def print_table(self):
		print(self._build_table())

	def _filepath(self, folderpath, filename='qshot_dump', append_date=False):
		if not filename:
			filename = DEFAULT_FILENAME % (self.projectname, self.link_type)
		if not folderpath:
			folderpath = DEFAULT_SAVEDIR

		filepath = Path(folderpath, filename+'.'+self.ext)
		if append_date:
			filepath = filepath.append_date(now=True)
		return filepath

	def save(self, folderpath='', filename='', append_date=False):
		data = self.data or self._build()
		self.filepath = self._filepath(folderpath, filename, append_date)
		self.filepath.write(unicode(data))
		return self.filepath


class ExcelWriter(Writer):
	ext = 'xlsx'
	type = 'excel'

	def __init__(self, *args, **kwargs):
		super(ExcelWriter, self).__init__(*args, **kwargs)
		self.workbook = None

	def _build(self, filepath):
		try:
			import xlsxwriter
		except:
			import _qshot_bootstrap
			sys.path.append(_qshot_bootstrap.EXTERNAL_S)
			import xlsxwriter

		self.workbook = wb = xlsxwriter.Workbook(filepath)
		self.worksheet = worksheet = wb.add_worksheet()

		bold = wb.add_format({'bold': True})
		hidden_column = wb.add_format({'color': '#C0C0C0'})#, 'hidden': True, 'locked': True})
		header_format = wb.add_format({'bold': True, 'bg_color': '#C0C0C0', 'color': 'green'})

		column_names  = [x['qshot'] for x in self.columns]
		column_labels = [x['pretty'] for x in self.columns]

		rows = [column_labels]
		for entry in self.rows:
			rows.append([entry[c] for c in column_names])

		# Trying to hide columns
		for i, label in enumerate(column_labels):
			if label.lower() in ('id', 'task id', 'entity type',
                                 'assignee ids','entity id'):

				worksheet.set_column(i, None, None, {'hidden': i})
		wb.add_format({'bold': 0})

		# Start from the first cell. Rows and columns are zero indexed.
		startrow = 0
		col = 0

		for rownum, rowdata in enumerate(rows):
			for i, value in enumerate(rowdata):
				if value in ('""', None):
					value = ''
				if rownum==0:
					format = header_format
				elif column_labels[i]=='Name':
					format = bold
				elif column_labels[i].lower() in ('id', 'task id', 'entity type',
                                                  'assignee ids','entity id'):
					format = hidden_column
				else:
					format = None
				worksheet.write(startrow+rownum, i, value, format)

		# Freeze pane on the top row and left column.
		worksheet.freeze_panes(1, 1)

		# Set width of first column
		worksheet.set_column(0, 0, 30)

		wb.close()
		return wb

	def print_(self):
		print(self.workbook)

	def save(self, folderpath='',  filename='', append_date=False):
		self.filepath = self._filepath(folderpath, filename, append_date)
		self.filepath.parent.mkdir()
		self._build(self.filepath)
		return self.filepath

class TableWriter(Writer):
	ext = 'txt'
	type = 'table'

	def _build(self):
		table = self._build_table()
		self.data = table
		return table

class CsvWriter(Writer):
	ext = 'csv'
	separator = ';'
	type = 'csv'

	def __init__(self, *args, **kwargs):
		self.msproject = kwargs.pop('msproject', False)
		super(CsvWriter, self).__init__(*args, **kwargs)

	def _build(self):
		column_names = [x['qshot'] for x in self.columns]
		column_labels = ([x['msproject'] for x in self.columns]
                         if self.msproject else [x['pretty'] for x in self.columns])

		self.raw_data = [column_labels]
		for row in self.rows:
			csvrow = [row[c] for c in column_names]
			self.raw_data.append(csvrow)
		lines = [map(unicode, row) for row in self.raw_data]
		self.data = '\n'.join([self.separator.join(line) for line in lines])
		return self.data


class OmniPlanWriter(CsvWriter):
	ext = 'csv'
	separator = ';'
	type = 'omniplan'

	_omniplan_columns = {
        'Asset': ('entity id',
                  'entity type',
                  'asset type',
                  'entity',
                  'task id',
                  'task name',
                  'step',
                  'username',
                  'status',
                  'bid_days',
                  'worked',
                  'days_adjust',
                  'remaining'),
        'Sequence': ('task id', 'task name', 'step', 'username', 'status',
                     'bid_days', 'worked', 'days_adjust', 'remaining',
                     'seq code', 'seq id', 'seq status', 'seq title', 'priority',
                     'type', 'seq frames', 'seq seconds', 'shot count', 'location',
                     'time of day', 'char', 'projectName', 'tags')}

	def _build(self):
		column_labels  = self._omniplan_columns['Asset']
		column_configs = dict((col['omniplan'], col) for col in self.columns)
		column_codes  = [column_configs[ombi_name]['qshot'] for ombi_name in column_labels]
		##for i, c in enumerate(column_labels):
		##    print('%s\t%s' % (c, column_codes[i]))
		self.raw_data = [column_labels]
		for row in self.rows:
			csvrow = [row[c] for c in column_codes]
			self.raw_data.append(csvrow)
		lines = [map(unicode, row) for row in self.raw_data]
		self.data = '\n'.join([self.separator.join(line) for line in lines])
		return self.data

	def _filepath(self, folderpath, filename='qshot_dump', append_date=False):
		fp = super(OmniPlanWriter, self)._filepath(folderpath, filename, append_date)
		fp = fp.parent / 'omniplan-' + fp.name
		return fp


# Register writers
for w in (ExcelWriter, TableWriter, CsvWriter, OmniPlanWriter):
	TaskExporter._writer_classes[w.type] = w


if __name__=="__main__":
	dump = TaskExporter('Asset', 'kutoppen2')

	for writerfunc in (dump.omniplan, dump.csv, dump.table, dump.excel):
		print('\n\n{0}\n{1}\n{0}'.format('*'*300, writerfunc.__name__))
		writer = writerfunc()
		writer.print_()
		print('')
		if writer is not dump.table:
			writer.print_table()
		fp = writer.save(append_date=True)
		print(fp)