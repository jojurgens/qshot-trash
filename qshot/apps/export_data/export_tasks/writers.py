# -*- coding: cp1252-*-
# (cp1252 works better with Excel/MsProject)


from qshot import Path

DEFAULT_SAVEDIR = r'c:\qvisten_pipeline\qshot_dump'
DEFAULT_FILENAME = '%s_%s'

class Writer(object):
	ext = None
	def __init__(self, projectname, link_type, columns, rows):
		self.projectname = projectname
		self.link_type = link_type
		self.columns = columns
		self.tasks = rows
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
			import sys
			import _qshot_bootstrap
			sys.path.append(_qshot_bootstrap.EXTERNAL_S)
			import xlsxwriter

		self.workbook = wb = xlsxwriter.Workbook(filepath)
		self.worksheet = worksheet = wb.add_worksheet()

		bold = wb.add_format({'bold': True})
		hidden_column = wb.add_format({'color': '#C0C0C0'})#, 'hidden': True, 'locked': True})
		header_format = wb.add_format({'bold': True, 'bg_color': '#C0C0C0', 'color': 'green'})

		column_names  = [x[0] for x in self.columns]
		column_labels = [x[1] for x in self.columns]

		rows = [column_labels]
		for entry in self.tasks:
			rows.append([entry.get(c, '') for c in column_names])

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
		column_names = [x[0] for x in self.columns]

		t = PrettyTable(column_names)
		t.sortby = "code"
		t.float_format = "1.1f"
		for c in column_names:
			t.align[c]='r' if c in ('bid_days','days_adjust','worked','remaining','assignee_ids') else 'l'

		for row in self.tasks:
			row = [row[c] for c in column_names]
			t.add_row(row)
		self.data = t
		return self.data

class CsvWriter(Writer):
	ext = 'csv'
	separator = ';'

	def __init__(self, *args, **kwargs):
		self.msproject = kwargs.pop('msproject', False)
		self.separator = kwargs.pop('separator', CsvWriter.separator)
		super(CsvWriter, self).__init__(*args, **kwargs)

	def _build(self):
		column_names = [x[0] for x in self.columns]
		column_labels = ([x[2] for x in self.columns]
		                 if self.msproject else [x[0] for x in self.columns])

		self.raw_data = [column_labels]
		for row in self.tasks:
			csvrow = [row[c] for c in column_names]
			self.raw_data.append(csvrow)
		lines = [map(unicode, row) for row in self.raw_data]
		self.data = '\n'.join([self.separator.join(line) for line in lines])
		return self.data

	def write_text(self, text, folderpath='',  filename='', append_date=False):
		self.filepath = self._filepath(folderpath, filename, append_date)
		self.filepath.parent.mkdir()
		self.filepath.write(text)
		return self.filepath