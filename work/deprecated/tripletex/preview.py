import datetime as dt
import warnings
import qshot
from qshot.qsix import basestring
from qshot.qsix import unicode
from qshot.qsix import reload

def repr_tripletext_reader(self):
	def shorten_data(x, max_len=300):
		x = str(x)
		if len(x) > max_len+2:
			x = '<i>%i items:<br></i> %s ... %s' % (len(v),  x[:max_len], x[-1])
		x = x.replace(" u'", " '")\
		    .replace('{','&#123;')\
		    .replace('}','&#125;')
		return x

	columns = [k for k in sorted(self.__dict__.keys())
	           if not k.startswith('__')]
	data = {}
	for k, v in self.__dict__.items():
		if k in ('_import_steps','_entities','_steps_in_csv'):
			data[k] = shorten_data(v)
		elif isinstance(v, (list, set, tuple, dict)) or k=='tasks':
			data[k] = '<i>%i items' % len(v)
		else:
			data[k] = v

	reload(qshot._ipython)
	return qshot._ipython.property_list(data, columns)


class ReaderRowsPreview(object):
	"""
	Generates HTML table showing all Tripletex rows that contain Qshot tasks.

	This can called with a number of filtering arguments, to limit which rows
	are shown. For example:

	 ``reader.rows(entity='stella', user='randi')``
	 ``reader.rows(entity=['stella',hagbart'], user='randi')``
	 ``reader.rows(min_date='2016-07-01')``
	 ``reader.rows(step='model', week=25, min_hours=4)``

	 ``reader.rows(entity = ['elias_lunvik','kula'],
	             step = ['rig','shapes'],
	             user = 'frode',
	             min_date = '2016-06-01',
	             max_date = '2016-06-30',
	             order_by='entity')``

	``order_by`` specifies how to sort the table. Possible values are *'entity'*
	(the linked entity's name), *'date_newest'* to sort by date with the
	newest first, and *'date_oldest'* to sort by date with the oldest first.
	The default is date_newest.

	The following filters are supported: ::


	  | Argument      | Type       | Comment                                                         |
	  |---------------|------------|-----------------------------------------------------------------|
	  | ``entity``    | str/list   | Asset or sequence name(s)                                       |
	  | ``step``      | str/list   | For example *'model'*, or *['model','rig']*                     |
	  | ``link_type`` | str        | *'Asset'* or *'Sequence'*                                       |
	  | ``unresolved``| bool       | All rows with unknown words in comment                          |
	  | ``user``      | str        | The Qshot username (usually the first name)                     |
	  | ``min_hours`` | float      | Minimum number of hours worked (rounded off to nearest integer) |
	  | ``max_hours`` | float      | Maximum number of hours worked (rounded off to nearest integer) |
	  | ``week``      | int        | Calendar week number                                            |
	  | ``date``      | str        | For example ``'2016-05-35'``                                    |
	  | ``min_date``  | str        | For example ``'2016-05-35'``                                    |
	  | ``max_date``  | str        | For example ``'2016-05-35'``                                    |
	"""
	columns = ['line', 'uke',  'dato', 'date_pretty', '_user', '_row_step', 'total_task_hours', '_task', 'task_hours', '_wordstring']
	headers = ['Csv<br>Line', '<br>Week', '<br>Date', 'Date<br>Pretty', '<br>User',  '<br>Step', 'Total<br>Hours',   '<br>Task', 'Task<br>Hours', '<br>Tripletex Comment']

	def __init__(self, data, order_by='date_newest', **filters):
		self.data = data
		if order_by not in ('entity','date_newest','date_oldest'):
			raise qshot.ArgumentError("Unknown 'order_by' value: '%s'" % order_by)
		self.order_by = order_by
		self.filters = filters
		for k in ('date','min_date','max_date'):
			if filters[k]:
				filters[k] = strptime(filters[k])


	def _repr_html_(self):
		return self.html()

	def html(self):
		"""TODO
		| `days`        | int        | Number of days to show, counting backwards from today. NOT IMPLEMENTED. |
		"""
		def compare(match, value):
			if isinstance(match, basestring):
				return value.lower() == match.lower()
			else:
				return any([x.lower() == value.lower() for x in match])

		from .importer import HOURS, ROUND
		ff = self.filters
		rows = []

		for timelog_entry in self.data:
			entities = [x['entity'] for x in timelog_entry._task_entries]
			for task in timelog_entry._task_entries:

				total_hours = timelog_entry[HOURS]
				task_hours = task['hours']
				if ff['step'] and not compare(ff['step'],
				                              timelog_entry['_row_step']):
					continue
				if ff['entity'] and not compare(ff['entity'], task['entity']):
					continue
				if ff['link_type'] and ff['link_type'] != task['link_type']:
					continue
				if ff['unresolved'] and not timelog_entry._words_unresolved:
					continue
				if ff['user'] \
			       and timelog_entry['_user']['shortname'].lower() != ff['user'].lower():
					continue
				if ff['hours'] and int(task_hours) != int(ff['hours']):
					continue
				if ff['min_hours'] and task_hours < ff['min_hours']:
					continue
				if ff['max_hours'] and task_hours > ff['max_hours']:
					continue

##				if ff['days']:
##					if any([ff[x] for x in ('week','min_date', 'max_date', 'date')]):
##						warnings.warn("The week, min_date, max_date and date arguments can't be used when days is specified.")
##					if isinstance(task.date, basestring):
##						task.date = dt.datetime.strptime(task.date, '%Y-%m-%d')
##						today = dt.datetime.now()

##					continue
				if ff['week'] and int(timelog_entry['uke']) != int(ff['week']):
					continue

				if ff['min_date'] or ff['max_date'] or ff['date']:
					date = strptime(timelog_entry['dato'])
					if ff['min_date'] and date < ff['min_date']:
						continue
					if ff['max_date'] and date > ff['max_date']:
						continue
					if ff['date'] and date != ff['date']:
						continue

				entry = [] # biold the entry that will be used in html output
				for k in self.columns:
##					if k=='unresolved':
##						entry.append(len(timelog_entry._words_unresolved))
					if k=='date_pretty':
						date = strptime(task['date'])
						entry.append(date.strftime('%a, %B %d'))
					elif k=='total_task_hours':
						entry.append(round(total_hours, ROUND))
					elif k=='task_hours':
						entry.append(round(task_hours, ROUND))
					elif k=='_task':
						entry.append('<b>%s</b><font color=grey> - %i</font>' % (task['code'],task['id']))
					elif k=='_user':
						entry.append(timelog_entry['_user']['shortname'])
					elif k=='entities':
						entry.append(', '.join(entities))
					elif k=='_wordstring':
##						html highlighting of comment is shit, skip for now
##						entry.append(unicode(timelog_entry['_wordstring']) + '<br>' + timelog_entry['kommentar'])
						try:
							entry.append(unicode(timelog_entry['kommentar']))
						except:
							unicode_hell = []
							for x in timelog_entry['kommentar']:
								try:
									unicode_hell.append(unicode(x))
								except:
									unicode_hell.append('#')
							entry.append(u''.join(unicode_hell))

##						if timelog_entry._warning:
##							entry[-1] += u'<font color=red>%s</font>' % timelog_entry._warning
					elif k=='line':
						entry.append(timelog_entry._row_number)
					else:
						try:
							entry.append(unicode(timelog_entry[k]))
						except UnicodeDecodeError:
							entry.append('<font color=lightgrey>&aelig;&oslash;&aring; display error</font>')
				entry = dict(zip(self.columns, entry))
				rows.append(entry)

		rows_by_date = dict(((x['_user'],x['dato']),[]) for x in rows)
		for row in rows:
			rows_by_date[(row['_user'],row['dato'])].append(row)

		rows2 = []
		colors = ['success','info','warning','danger']
		i = 0
		for date, rows in rows_by_date.items():
			for r in rows:
				r['color'] = colors[i]
			if i==3:
				i = 0
			else:
				i += 1
			rows2.extend(rows)

		if self.order_by=='date_newest':
			rows2 = sorted(rows2, key=lambda x: x['dato'])
			rows2.reverse()
		elif self.order_by=='date_oldest':
			rows2 = sorted(rows2, key=lambda x: x['dato'])
		else:
			rows2 = sorted(rows2, key=lambda x: x['_task'])

		import jinja2
		html = jinja2.Environment().from_string(qshot._ipython.LIST_TABLE_TEMPLATE_ROWCOLORS)
		html = html.render(headers=self.headers, columns=self.columns, rows=rows2)
		return html


def TaskData_repr(self):
	from .importer import ROUND
	return "<_TaskData({code}:{id}) {usernames} - {num_days} days/{total_hours} hours at {address}>"\
           .format(code=self.code, id=self.id,
                   total_hours = round(self.total_task_hours, ROUND),
                   num_days = len(self.days),
                   usernames = ', '.join(self.users.keys()),
                   address = hex(id(self)).upper().replace('X', 'x'))


def TaskData_repr_html(self):
	from .importer import ROUND
	text = ('<b>{code}</b> ({id}) - <br>{usernames} - {num_days} days/{total_hours} hours')\
        .format(code=self.code, id=self.id,
                total_hours = round(self.total_task_hours, ROUND),
                num_days = len(self.days),
                usernames= ', '.join(self.users.keys()))
	columns = ['date', 'user', 'hours', 'user_total', 'task_total']
	rows = []
	for day in self.days:
		user_entry = self.users[day['user']]
		rows.append([day['date'],
	                 day['user'],
	                 round(day['hours'], ROUND),
	                 round(user_entry['total_hours'], ROUND),
	                 round(self.total_task_hours, ROUND)])

	import jinja2
	table = jinja2.Environment().from_string(qshot._ipython.LIST_TABLE_TEMPLATE)
	table = table.render(headers=columns, rows=rows)
	table = table.replace('table-condensed"',' table-condensed; table-layout:fixed" ')
	table = table.replace('"font-size:12px"','"font-size:12px; width:400px"')
	return text + '<br>' + table

# TimeLogEntry
##	def print_(self):
##		entry = self
##		if self['_entities_unresolved']:
##			unresolved = "\n  UNRESOLVED: %s" % self['_entities_unresolved']
##		else:
##			unresolved = ''
##		data = dict(name     = self.data[NAME],
##		            user     = self.data['ansatt'],
##		            date     = self.data['dato'],
##		            comment  = self.data[COMMENT],
##		            tasks    = [x['code'] for x in self['_tasks']],
##		            #entities = self['_entities'],
##		            unresolved = unresolved,
##		            total    = self.data[HOURS])
##
##		text = ("\n'{name}' - {user}, {date}"
##		        "\n     comment: '{comment}'"
##		        "\n       tasks: {tasks}"
##		        "\n    entities: {entities}"
##		        "{unresolved}"
##		        "\ntotal hours: {total}")
##
####		text = "{step}:{entities} - {user}, {date}"\
####			.format(step = self._step,
####				    user     = entry['ansatt'],
####				    date     = entry['dato'],
####				    entities = ','.join(entry['_entities']))
##		print text.format(data)

from UserList import UserList
class UpdatePreview(UserList):
	columns = ['Task', 'Id',
	           'Remaining (old value)', 'Remaining (new value)',
	           'Worked (old value)', 'Worked (new value)']

	def _repr_html_(self):
		return self.html()

	def html(self):
		rows = []
		for x in self:
			if x['__changed_columns'] != ['_metadata']:
				entry = {'Task': x['__entity_code'],
					     'Id': x['id'],
					     'entity_type': x['entity_type'],
					     'Remaining (old value)':'',
				         'Remaining (new value)':'',
					     'Worked (old value)':'',
				         'Worked (new value)':''}

				for k in ['remaining', 'worked']:
					if k in x or k in x['__old_values']:
						entry[k.capitalize()+' (old value)'] = x['__old_values'][k]
						entry[k.capitalize()+' (new value)'] = x[k]
				rows.append(entry)
		rows = sorted(rows, key=lambda x: (x['entity_type'],x['Task']))
		if not rows:
			return 'No changes'

		import jinja2
		table = jinja2.Environment().from_string(qshot._ipython.LIST_TABLE_TEMPLATE)
		table = table.render(headers=self.columns,
		                     rows=[[row[h] for h in self.columns] for row in rows])
		table = table.replace('table-condensed"',' table-condensed; table-layout:fixed" ')
		table = table.replace('<td ','<td ')
		table = table.replace('"font-size:12px"', '"font-size:12px; width:400px"')
		return table


def strptime(date):
	if isinstance(date, dt.date):
		return date
	elif isinstance(date, dt.datetime):
		return date.date()
	elif date:
		if '-' in date:
			date = dt.datetime.strptime(date, '%Y-%m-%d').date()
		elif '/' in date:
			date = dt.datetime.strptime(date, '%d/%m/%Y').date()
		else:
			date = dt.datetime.strptime(date, '%Y.%m.%d').date()
	return date
