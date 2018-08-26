# -*- coding: cp1252-*-
import time
import sys
sys.path.append(r'C:\qvisten_pipeline\qshot_testing\qshot-3')

from qshot import Path
from qshot.sql.model import Asset, Shot, Task, TABLES
ASSERTS = 'qshot-dev' in __file__


class QshotDumptasks(object):

	columns = [('id', 'qs Task id'),
	           ('link_type', 'qs Entity type'),
	           ('asset_type', 'qs Asset type'),
	           ('link_id', 'qs Entity id'),
	           ('link_name', 'qs Entity'),
	           ('step', 'qs Step'),
	           ('status', 'qs Status'),
	           ('code', 'Name'),
	           ('assignees', 'ResourceNames'),
	           ('assignee_ids', 'ResourceNames'),
	           ('bid_days','qs Bid Days'),
	           ('days_adjust','qs Days Adjust'),
	           ('worked', 'qs Days Worked'),
	           ('remaining', 'qs Days Remaining')]

	def __init__(self, link_type, projectname, msproject_compatible=False, limit=None):
		self.link_type, self.projectname, self.msproject_compatible, self.limit \
		    = (link_type, projectname, msproject_compatible, limit)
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
		records = query.all()

		# Fetch tasks, since we need to eagerload users. Maybe that can be done
		# when eagerloading tasks on Shot/Asset?
		# Node.children.property.strategy.join_depth or something like that
		tasks = Task.find(Task.link_type==link_type,
	                  Task.projectname==self.projectname,
	                  joinedload=['users', link_type.lower()], precommit=False)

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

	def export_tasks(self, **filters):
		self.fetch(**filters)
		rows = []
		columnnames = [x[0] for x in self.columns]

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
				data['assignees'] = u'æøå-%s' % (t.users[0].ms_project_name or t.users[0].shortname)
				data['assignee_ids'] = t.users[0].id
			else:
				data['assignees'] = ''
				data['assignee_ids'] = ''

			data['asset_type'] = t.asset.type  # shots not implemented here yet
			data['link_id'] = t.asset_id  # shots not implemented here yet
			data['link_name'] = t.asset.code
			data['link_type'] = 'Asset'
			rows.append(data)

		#self.lines = [';'.join([x[0][1] for x in rows[0]])]
		#for row in rows:
		#	self.lines.append(u';'.join([unicode(x[1]) for x in row]))
		#return self.lines
		self.rows = rows
		return self

	def table(self):
		if 'table' not in self._writers:
			rows = self.rows or self.export_tasks().rows
			w = TableWriter(self.columns, rows)
			self._writers['table'] = w
		else:
			w = self._writers['table']
		isinstance(w, TableWriter)
		return w

	def csv(self):
		if 'csv' not in self._writers:
			rows = self.rows or self.export_tasks().rows
			w = CsvWriter(self.columns, rows)
			self._writers['csv'] = w
		else:
			w = self._writers['csv']
		isinstance(w, CsvWriter)
		return w

	def table(self):
		if 'excel' not in self._writers:
			rows = self.rows or self.export_tasks().rows
			w = ExcelWriter(self.columns, rows)
			self._writers['table'] = w
		else:
			w = self._writers['table']
		isinstance(w, ExcelWriter)
		return w



class Writer(object):
	ext = None
	def __init__(self, columns, rows):
		self.columns = columns
		self.rows = rows
		self.data = None

	def build(self):
		raise RuntimeError('build method must be implemented in subclass')

	def print_(self):
		data = self.data or self.build()
		print data

	def _filepath(self, filepath, parentdir, append_date):
		filepath = Path(filepath) or Path(parentdir, 'qshot_dump.'+self.ext)
		if append_date:
			filepath = filepath.append_date(now=True)
		return filepath

	def save(self, filepath='', parentdir=r'c:\qvisten_pipeline', append_date=False):
		data = self.data or self.build()
		self.filepath = self._filepath(filepath, parentdir, append_date)
		self.filepath.write(unicode(data))
		return self.filepath

class ExcelWriter(Writer):


class TableWriter(Writer):
	ext = 'txt'

	def build(self):
		from qshot.lib.prettytable import PrettyTable
		columnnames = [x[0] for x in self.columns]
		t = PrettyTable(columnnames)
		t.sortby = "code"
		t.float_format = "1.1f"
		for c in columnnames:
			t.align[c]='r' if c in ('bid_days','days_adjust','worked','remaining','assignee_ids') else 'l'

		for row in self.rows:
			row = [row[c] for c in columnnames]
			t.add_row(row)
		self.data = t
		return self.data


class CsvWriter(Writer):
	ext = 'csv'
	separator = ';'

	def build(self):
		columnnames = [x[0] for x in self.columns]
		self.raw_data = [columnnames]
		for row in self.rows:
			csvrow = [row[c] for c in columnnames]
			self.raw_data.append(csvrow)
		lines = [map(unicode, row) for row in self.raw_data]
		self.data = '\n'.join([self.separator.join(line) for line in lines])
		return self.data




if __name__=="__main__":
	dump = QshotDumptasks('Asset', 'sabeltann', limit=100)
	table = dump.table()
	#table.print_()
	fp_table = table.save()

	csv = dump.csv()
	csv.print_()
	fp_csv = csv.save()

	from qshot import Path
	csv = Path(r'S:\Schedule\sabeltann\csv\qshot_assets.csv').append_date(now=True)
	print 'Saved',csv
	csv.write('\n'.join(lines))
	time.sleep(60)