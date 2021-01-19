from __future__ import print_function
import sys
from qshot import Path
import config


class Writer(object):
	ext = None
	def __init__(self, projectname, link_type, columns, rows):
		self.projectname = projectname
		self.link_type = link_type
		self.columns = columns
		#self.column_names = [x['qshot'] for x in columns
		#					 if x['link_type'] in (self.link_type, 'all')]
		self.rows = rows
		self.data = None

	def _build(self):
		raise RuntimeError('build method must be implemented in subclass')

	def print_(self):
		data = self.data or self._build()
		print(data)

	def _build_table(self):
		from qshot.lib.prettytable import PrettyTable
		column_names = [x['qshot'] for x in self.columns
						if x['link_type'] in (self.link_type, 'all')
						and x['qshot']]

		t = PrettyTable(column_names)
		t.sortby = "code"
		t.float_format = "1.1f"
		for c in column_names:
			t.align[c]='r' if c in ('bid_days','days_adjust','worked','remaining','assignee_id') else 'l'

		for row in self.rows:
			row = [row[c] for c in column_names if row['link_type'] in (self.link_type, 'all')]
			t.add_row(row)
		return t

	def print_table(self):
		print(self._build_table())

	def _filepath(self, folderpath, filename='qshot_dump', append_date=False):
		if not filename:
			filename = config.DEFAULT_FILENAME % (self.projectname, self.link_type)
		if not folderpath:
			folderpath = config.DEFAULT_SAVEDIR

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
		self._msproject = kwargs.pop('msproject', False)
		super(CsvWriter, self).__init__(*args, **kwargs)

	def _build(self):
		column_names = [x['qshot'] for x in self.columns]
		column_labels = ([x['msproject'] for x in self.columns]
                         if self._msproject else [x['pretty'] for x in self.columns])

		self.raw_data = [column_labels]
		for row in self.rows:
			csvrow = [row[c] for c in column_names]
			self.raw_data.append(csvrow)
		lines = [map(unicode, row) for row in self.raw_data]
		self.data = '\n'.join([self.separator.join(line) for line in lines])
		return self.data


class OmniPlanWriter(CsvWriter):
	ext = 'csv'
	separator = ','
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
	_omniplan_columns['Shot'] = [x for x in _omniplan_columns['Sequence']
								 if x not in ('seq code', 'priority', 'location',
											  'char', 'projectName', 'tags')]

	def _build(self):
		column_labels  = self._omniplan_columns[self.link_type]
		column_configs = dict((col['omniplan'], col) for col in self.columns)
		column_codes  = [column_configs[omni_name]['qshot']
						 for omni_name in column_labels]
		#column_codes  = [omni_name for omni_name in column_labels if omni_name not in column_configs]
		##for i, c in enumerate(column_labels):
		##	print('%s\t%s' % (c, column_codes[i]))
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
