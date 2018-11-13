
class EntityCache(object):
	def __init__(self, projectname, print_timing=True):

		self._task_columns = ('id,code,step,status,link_type,worked,remaining,asset_id,'
		                     'sequence_id,shot_id').split(',')

		api.find('Project', projectname=projectname) # init connection, to get more precise timing info

		TM = tm = time.time()
		tasks = api.find('Task', projectname=projectname,
			             columns=self._task_columns,
			             query_name='q::tripletex')
		print 'FETCH %i TASKS: %s' % (len(tasks), round(time.time()-tm, 3))
		tm = time.time()


##		tasks = api.find('Task', projectname=projectname,
##			             query_name='q::tripletex')
##		print 'FETCH %i TASKS 1: %s' % (len(tasks), round(time.time()-tm, 3)); tm = time.time()
##
##		tm = time.time()
##		tasks = api.find('Task', projectname=projectname,
##			             columns=self._task_columns,
##			             query_name='q::tripletex')
##		print 'FETCH %i TASKS 2c: %s' % (len(tasks), round(time.time()-tm, 3)); tm = time.time()
##
##		tm = time.time()
##		tasks = api.find('Task', projectname=projectname,
##			             query_name='q::tripletex')
##		print 'FETCH %i TASKS 3: %s' % (len(tasks), round(time.time()-tm, 3)); tm = time.time()
##
##		tasks = api.find('Task', projectname=projectname,
##			             columns=self._task_columns,
##			             query_name='q::tripletex')
##		print 'FETCH %i TASKS 4c: %s' % (len(tasks), round(time.time()-tm, 3)); tm = time.time()
##
##		tasks = api.find('Task', projectname=projectname,
##			             columns=self._task_columns,
##			             query_name='q::tripletex')
##		print 'FETCH %i TASKS 5c: %s' % (len(tasks), round(time.time()-tm, 3)); tm = time.time()
##
##		tasks = api.find('Task', projectname=projectname,
##			             query_name='q::tripletex')
##		print 'FETCH %i TASKS 6: %s' % (len(tasks), round(time.time()-tm, 3)); tm = time.time()


		for t in tasks:
			t.__dict__['_curent_value_worked'] = t.worked
			t.__dict__['_current_value_remaining'] = t.remaining

		assets = tasks.fetch_assets()
		print 'FETCH %i ASSETS: %s' % (len(assets), round(time.time()-tm, 3)); tm = time.time()

		seqs = tasks.fetch_sequences()
		print 'FETCH %i SEQS: %s' % (len(seqs), round(time.time()-tm, 3)); tm = time.time()


		shots = tasks.fetch_shots()
		print 'FETCH %i SHOTS: %s' % (len(shots), round(time.time()-tm, 3)); tm = time.time()

		self.tasks = tasks
		t.link_type
		self.taskdict = dict(((t.entity.code, t.step), t) for t in tasks)
		self.assets = assets
		self.sequences = seqs
		self.shots = shots
		print 'FETCH CACHE DATA: %s sec total' % round(time.time()-TM, 3)
		self


parent_child = {
        'design': ['model'],
        'model': ['texture','look','shapes','rig'],
        'layout': ['block'],
        'block': ['anim'],
        'anim': ['light','fx'],
        'light': ['comp'],
    }

class TruckerTexas(object):
	def _read_csv(self):
		"""Extract each row in the csv to a dict"""
		##def unicode_csv_reader(unicode_csv_data, dialect=csv.excel, **kwargs):
		##	# csv.py doesn't do Unicode; encode temporarily as UTF-8:
		##	csv_reader = csv.reader(utf_8_encoder(unicode_csv_data),
		##			                dialect=dialect, **kwargs)
		##	for row in csv_reader:
		##		# decode UTF-8 back to Unicode, cell by cell:
		##		#yield [unicode(cell, ENCODING) for cell in row]
		##		yield [cell for cell in row]
	##
		##def utf_8_encoder(unicode_csv_data):
		##	for line in unicode_csv_data:
		##		try:
		##			yield line.encode(ENCODING)
		##		except UnicodeDecodeError:
		##			yield line

		with open(self._csv_path, 'rt') as f:
			reader = csv.reader(f, dialect='Tripletex')
			raw_rows = [row for row in reader]
		##for row in raw_rows:
		##	for i, text in enumerate(row):
		##		row[i] = unicode(text, ENCODING)

		headers = [x.lower() for x in raw_rows[0]]
		rows = [dict(zip(headers, [x for x in row])) for row in raw_rows[1:] if row]
		return rows