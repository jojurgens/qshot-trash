# -*- coding: cp1252-*-
import time
import sys
sys.path.append(r'C:\qvisten_pipeline\qshot_testing\qshot-3')

from qshot import Path, api
from qshot.sql.model import Asset, Shot, Task, TABLES
ASSERTS = 'qshot-dev' in __file__

DEFAULT_SAVEDIR = r'c:\qvisten_pipeline\qshot_dump'
DEFAULT_FILENAME = '%s_%s'

"""

Id
Code	Gui
Label	Link
Type	Data
Type
Category	Default
Value	Default
Visible
Description	Project
Name
"367"	"kutoppen/Shot/action"	"Action"	"Shot"	"bool"	""	""	"0"	""	""
"369"	"kutoppen/Shot/cam_move"	"Cam Move"	"Shot"	"bool"	""	""	"0"	""	""
"368"	"kutoppen/Shot/char_count"	"Char Count"	"Shot"	"int"	""	""	"0"	""	""
"359"	"kutoppen/Shot/framing"	"Framing"	"Shot"	"str"	""	""	"0"	""	""
"360"	"kutoppen/Shot/framing_cu"	"Fr CU"	"Shot"	"bool"	""	""	"0"	""	""
"361"	"kutoppen/Shot/framing_mid"	"Fr mid"	"Shot"	"bool"	""	""	"0"	""	""
"365"	"kutoppen/Shot/framing_wide"	"Fr Wide"	"Shot"	"bool"	""	""	"0"	""	""
"370"	"kutoppen/Shot/has_dialogue"	"Dialogue"	"Shot"	"bool"	""	""	"0"	""	""
"""

class QshotDumpTasks(object):
	##_columns = [
	##    # qshot              Pretty             Ms Project
	##    ('code',             'Name',           ''),
	##    ('id',               'Id',        ''),
	##    ('seqname',          'Sequence',       ''),
	##    ('action',           'Action',     ''),
	##    ('cam_move',         'Cam Move',      ''),
	##    ('char_count',       'Char Count',         ''),
	##    ('framing',          'Framing',           ''),
	##    ('framing_cu',       'Fr CU',         ''),
	##    ('framing_mid',      'Fr mid',         ''),
	##    ('framing_wide',     'Fr Wide',      ''),
	##    ('has_dialogue',     'Dialogue',   '')]

	_columns = [
	    {'code': 'code',             'name': 'Name',       'datatype': 'str'},
	    {'code': 'id',               'name': 'Id',         'datatype': 'int', 'hidden': True},
	    {'code': 'seqname',          'name': 'Sequence',   'datatype': 'str'},
	    {'code': 'action',           'name': 'Action',     'datatype': 'bool'},
	    {'code': 'cam_move',         'name': 'Cam Move',   'datatype': 'bool'},
	    {'code': 'char_count',       'name': 'Char Count', 'datatype': 'int'},
	    {'code': 'framing',          'name': 'Framing',    'datatype': 'str'},
	    {'code': 'framing_cu',       'name': 'Fr CU',      'datatype': 'bool'},
	    {'code': 'framing_mid',      'name': 'Fr mid',     'datatype': 'bool'},
	    {'code': 'framing_wide',     'name': 'Fr Wide',    'datatype': 'bool'},
	    {'code': 'has_dialogue',     'name': 'Dialogue',   'datatype': 'bool'}]


	def __init__(self, entity_type, projectname, limit=None, entity_ids=None, ):
		self.entity_type, self.projectname, self.limit, self.entity_ids \
		    = (entity_type, projectname, limit, entity_ids)
		self.columns = self._columns
		self.rows = None
		self._writers = {}

	def fetch(self, **filters):
		records, tasks = [], []
		entity_type = self.entity_type

		entities = api.find('Shot', projectname=self.projectname)
		self.entity_ids
		entities.fetch_custom_columns()
		#q = entities._queryset.query
		#q = q.filter(Shot.projectname=='fitta')
		#entities._queryset.query = q

		#if self.limit:
		#	query = query.limit(self.limit)
		#if filters:
		#	query = query.filter(**filters)
		#if self.entity_ids:
		#	query = query.filter(table.id.in_(self.entity_ids))

		##import qshot.sql.helpers as sqh; sqh.print_query(query)
		#records = query.all()

		self.entities = entities
		return self

	def extract_data(self, **filters):
		self.fetch(**filters)
		rows = []
		for t in sorted(self.entities, key=lambda t: t.code.lower()):
			data = {}
			for col in self.columns:
				v = t[col['code']]
				if v in (None, ''):
					if col['datatype'] in ('int', 'float'):
						v = ''
					elif col['datatype']=='bool':
						v = False
					else:
						v = ''
				data[col['code']] = v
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

	def csv(self, cleanup=True):
		if 'csv' not in self._writers:
			rows = self.rows or self.extract_data().rows
			w = CsvWriter(self.projectname, self.entity_type,
			              self.columns, rows, cleanup=cleanup)
			self._writers['csv'] = w
		else:
			w = self._writers['csv']
		isinstance(w, CsvWriter)
		return w

	def excel(self, path=''):
		if 'excel' not in self._writers:
			rows = self.rows or self.extract_data().rows
			w = ExcelWriter(self.projectname, self.entity_type, self.columns, rows)
			self._writers['table'] = w
		else:
			w = self._writers['table']
		isinstance(w, ExcelWriter)
		return w


class Writer(object):
	ext = None
	def __init__(self, projectname, entity_type, columns, rows, order_by='code',
	             cleanup=True, hide_zero=True):
		self.projectname = projectname
		self.entity_type = entity_type
		self.columns = columns
		self.options = {
		    'order_by': order_by,
		    'cleanup': cleanup,
		    'hide_zero': hide_zero,
		    }
		self.rows = rows
		self.data = None

	def _build(self):
		raise RuntimeError('build method must be implemented in subclass')

	def cleanup(self, hide_zero=True):
		column_codes = [c['code'] for c in self.columns]
		cleaned = []

		for row in self.rows:
			row = row.copy()
			cleaned.append(row)
			for col in self.columns:
				code, datatype = col['code'], col['datatype']
				if datatype=='bool':
					row[code] = 'x' if row[code] is True else ''
				if datatype in ('int', 'float'):
					if row[code] is None:
						row[code] = '' if self.options['hide_zero'] else 0
					if row[code] == 0:
						row[code] = '' if self.options['hide_zero'] else 0
		return cleaned


	def print_(self):
		data = self.data or self._build()
		print data

	def _filepath(self, folderpath, filename='qshot_dump', append_date=False):
		if not filename:
			filename = DEFAULT_FILENAME % (self.projectname, self.entity_type)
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


class TableWriter(Writer):
	ext = 'txt'
	def __init__(self, columns, rows, order_by='Name', cleanup=True, hide_zero=True):
		kwargs = locals().copy(); kwargs.pop('self')
		super(TableWriter, self).__init__(projectname='', entity_type='', **kwargs)

	def _build(self):
		if self.options['cleanup']:
			rows = self.cleanup()
		else:
			rows = self.rows

		from qshot.lib.prettytable import PrettyTable
		column_names = [c['name'] for c in self.columns]
		t = PrettyTable(field_names=column_names)
		t.sortby = self.options['order_by']
		t.float_format = "1.1f"
		for c in self.columns:
			if c['datatype'] in ('float','int'):
				t.align[c['code']]='r'
			else:
				t.align[c['code']]='l'

		for row in rows:
			table_row = [row[c['code']] for c in self.columns]
			t.add_row(table_row)
		self.data = t
		return self.data

class CsvWriter(Writer):
	ext = 'csv'
	separator = ';'

	def __init__(self, *args, **kwargs):
		self.msproject = kwargs.pop('msproject', False)
		super(CsvWriter, self).__init__(*args, **kwargs)

	def _build(self, separator=''):
		if self.options['cleanup']:
			rows = self.cleanup()
		else:
			rows = self.rows

		separator = separator or self.separator
		column_codes = [c['code'] for c in self.columns]
		column_names = [c['name'] for c in self.columns]

		self.raw_data = [column_names]
		for row in self.rows:
			csvrow = [row[c] for c in column_codes]
			self.raw_data.append(csvrow)
		lines = [map(unicode, row) for row in self.raw_data]
		self.data = '\n'.join([separator.join(line) for line in lines])
		return self.data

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

		if self.options['cleanup']:
			rows = self.cleanup()
		else:
			rows = self.rows

		self.workbook = wb = xlsxwriter.Workbook(filepath)
		self.worksheet = worksheet = wb.add_worksheet()

		bold = wb.add_format({'bold': True})
		hidden_column = wb.add_format({'color': '#C0C0C0'})#, 'hidden': True, 'locked': True})
		header_format = wb.add_format({'bold': True, 'bg_color': '#C0C0C0', 'color': 'green'})

		column_codes  = [x['code'] for x in self.columns]
		column_names = [x['name'] for x in self.columns]

		excel_rows = [column_names]
		for entry in rows:
			excel_rows.append([entry[c] for c in column_codes])

		# Trying to hide columns
		for i, col in enumerate(self.columns):
			if col.get('hidden'):
				worksheet.set_column(i, None, None, {'hidden': i})
		wb.add_format({'bold': 0})

		# Start from the first cell. Rows and columns are zero indexed.
		startrow = 0
		col = 0

		for rownum, rowdata in enumerate(excel_rows):
			for i, value in enumerate(rowdata):
				if value in ('""', None):
					value = ''
				if rownum==0:
					format = header_format
				elif column_names[i]=='Name':
					format = bold
				elif column_names[i].lower() in ('id', 'task id', 'entity type',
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


if __name__=="__main__":
	dump = QshotDumpTasks('Shot', 'kutoppen', limit=11110)
	table = dump.table()
	table.print_()
	##fp_table = table.save()

	csv = dump.csv()
	csv.print_()
	fp_csv = csv.save(append_date=True)

	excel = dump.excel()
	excel.print_()
	fp_excel = excel.save(append_date=True)
