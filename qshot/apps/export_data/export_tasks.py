# -*- coding: cp1252-*-

# 2018-09-25 - Renamed qshot_dump.py > export_tasks.py
# 2018-09-19 - Exporting Seq and Shot tasks to Excel/Csv
# 2018-09-19 - Include link_type and proectname in filename for Excel/Csv export
# 2018-08-27 - Dump Excel
# 2018-08-26 - Started Qshot dumpoers

import time
import sys
sys.path.append(r'C:\qvisten_pipeline\qshot_testing\qshot-3')

from qshot import Path
from qshot.sql.model import Asset, Shot, Task, TABLES
ASSERTS = 'qshot-dev' in __file__

DEFAULT_SAVEDIR = r'c:\qvisten_pipeline\qshot_dump'
DEFAULT_FILENAME = '%s_%s'

class QshotDumpTasks(object):
	_columns = [
	    # qshot              Pretty             Ms Project
	    ('code',             'Name',           'Name'),
	    ('id',               'Task id',        'qs Task id'),
	    ('link_type',        'Entity type',    'qs Entity type'),
	    ('asset_type',       'Asset type',     'qs Asset type'),
	    ('link_id',          'Entity id',      'qs Entity id'),
	    ('link_name',        'Entity',         'qs Entity'),
	    ('step',             'Step',           'qs Step'),
	    ('status',           'Status',         'qs Status'),
	    ('assignees',        'Assignees',      'ResourceNames'),
	    ('assignee_ids',     'Assignee ids',   'qs User id'),
	    ('bid_days',         'Bid Days',       'qs Bid Days'),
	    ('days_adjust',      'Days Adjust',    'qs Days Adjust'),
	    ('worked',           'Days Worked',    'qs Days Worked'),
	    ('remaining',        'Days Remaining', 'qs Days Remaining')]

	def __init__(self, link_type, projectname, limit=None, entity_ids=None):
		self.link_type, self.projectname, self.limit, self.entity_ids \
		    = (link_type, projectname, limit, entity_ids)
		if self.link_type=='Asset':
			self.columns = self._columns
		else:
			self.columns = self._columns[:]
			self.columns.pop(self.columns.index(('asset_type', 'Asset type', 'qs Asset type')))

		self.rows = None
		self._writers = {}

	def fetch(self, **filters):
		records, tasks = [], []
		link_type = self.link_type

		table = TABLES[link_type]
		query = table.query(joinedload=['tasks'], precommit=True)\
					 .filter(table.projectname==self.projectname)
		if self.limit:
			query = query.limit(self.limit)
		if filters:
			query = query.filter(**filters)
		if self.entity_ids:
			query = query.filter(table.id.in_(self.entity_ids))

		##import qshot.sql.helpers as sqh; sqh.print_query(query)
		records = query.all()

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

		if ASSERTS and not self.limit: # just chekin'
			tasks2 = [rec for rec in records
				      for t in rec.tasks if not t.retired]

			tasks3 = []
			for rec in records:
				tasks3.extend([t for t in rec.tasks if not t.retired])
			if not len(tasks) == len(tasks2) == len(tasks3):
				raise Exception('%i %s %s' % (len(tasks), len(tasks2), len(tasks3)))

		self.table, self.query, self.records, self.tasks = (table, query, records, tasks)
		return self

	def extract_data(self, **filters):
		self.fetch(**filters)
		rows = []
		column_names = [x[0] for x in self.columns]

		for t in sorted(self.tasks, key=lambda t: t.code.lower()):#[:22]:
			if t.status=='omt' or t.step in ('mockup','sculpt'):
				continue

			data = {}
			for c in ['id', 'step', 'status', 'code', 'bid_days', 'days_adjust',
			          'worked', 'remaining']:
				v = t[c]
				if v is None:
					if c in ('bid_days','days_adjust','worked','remaining',):
						v = 0
					else:
						v = ''
				elif c in ('bid_days','days_adjust','worked','remaining',):
					v = str(v).replace('.',',')
				data[c] = v

			if t.users:
				data['assignees'] = (t.users[0].ms_project_name or t.users[0].shortname)
				data['assignee_ids'] = t.users[0].id
			else:
				data['assignees'] = ''
				data['assignee_ids'] = ''

			if self.link_type=='Asset':
				data['asset_type'] = t.asset.type  # shots not implemented here yet
			else:
				data['asset_type'] = ''

			data['link_id'] = t.ENTITY_ID  # shots not implemented here yet
			data['link_name'] = t.ENTITY.code
			data['link_type'] = t.link_type
			rows.append(data)
		self.rows = rows
		return self

	def table(self):
		if 'table' not in self._writers:
			rows = self.rows or self.extract_data().rows
			w = TableWriter(self.columns, rows)
			self._writers['table'] = w
		else:
			w = self._writers['table']
		isinstance(w, TableWriter)
		return w

	def csv(self, msproject=False):
		if 'csv' not in self._writers:
			rows = self.rows or self.extract_data().rows
			w = CsvWriter(self.projectname, self.link_type,
			              self.columns, rows, msproject=msproject)
			self._writers['csv'] = w
		else:
			w = self._writers['csv']
		isinstance(w, CsvWriter)
		return w

	def excel(self, path=''):
		if 'excel' not in self._writers:
			rows = self.rows or self.extract_data().rows
			w = ExcelWriter(self.projectname, self.link_type, self.columns, rows)
			self._writers['table'] = w
		else:
			w = self._writers['table']
		isinstance(w, ExcelWriter)
		return w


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
		print data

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

	def __init__(self, *args, **kwargs):
		super(ExcelWriter, self).__init__(*args, **kwargs)
		self.workbook = None

	def _build(self, filepath):
		try:
			import xlsxwriter
		except:
			sys.path.append(r'S:\pipeline\external\python\site-packages')
			import xlsxwriter

		self.workbook = wb = xlsxwriter.Workbook(filepath)
		self.worksheet = worksheet = wb.add_worksheet()

		bold = wb.add_format({'bold': True})
		hidden_column = wb.add_format({'color': '#C0C0C0'})#, 'hidden': True, 'locked': True})
		header_format = wb.add_format({'bold': True, 'bg_color': '#C0C0C0', 'color': 'green'})

		column_names  = [x[0] for x in self.columns]
		column_labels = [x[1] for x in self.columns]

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
		print self.workbook

	def save(self, folderpath='',  filename='', append_date=False):
		self.filepath = self._filepath(folderpath, filename, append_date)
		self.filepath.parent.mkdir()
		self._build(self.filepath)
		return self.filepath

class TableWriter(Writer):
	ext = 'txt'
	def _build(self):
		from qshot.lib.prettytable import PrettyTable
		column_names = [x[1] for x in self.columns]

		t = PrettyTable(column_names)
		t.sortby = "code"
		t.float_format = "1.1f"
		for c in column_names:
			t.align[c]='r' if c in ('bid_days','days_adjust','worked','remaining','assignee_ids') else 'l'

		for row in self.rows:
			row = [row[c] for c in column_names]
			t.add_row(row)
		self.data = t
		return self.data

class CsvWriter(Writer):
	ext = 'csv'
	separator = ';'

	def __init__(self, *args, **kwargs):
		self.msproject = kwargs.pop('msproject', False)
		super(CsvWriter, self).__init__(*args, **kwargs)

	def _build(self):
		column_names = [x[0] for x in self.columns]
		column_labels = ([x[2] for x in self.columns]
		                 if self.msproject else [x[0] for x in self.columns])

		self.raw_data = [column_labels]
		for row in self.rows:
			csvrow = [row[c] for c in column_names]
			self.raw_data.append(csvrow)
		lines = [map(unicode, row) for row in self.raw_data]
		self.data = '\n'.join([self.separator.join(line) for line in lines])
		return self.data


if __name__=="__main__":
	dump = QshotDumpTasks('Asset', 'knutsen2', limit=11110)
	##table = dump.table()
	###table.print_()
	##fp_table = table.save()

	csv = dump.excel()
	csv.print_()
	fp_csv = csv.save(append_date=True)

	excel = dump.excel()
	excel.print_()
	fp_excel = excel.save(append_date=True)
