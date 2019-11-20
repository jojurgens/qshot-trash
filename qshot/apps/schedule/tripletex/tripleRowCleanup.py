# -*- coding: cp1252-*-
import time
import re
import qshot
from qshot import sdict
import preview as tx_repr
from qconfig.naming import is_shotname
import qshot.lib.helpers as h


NAME          = 'aktivitet navn'
USER          = 'ansatt'
DATE          = 'dato'
HOURS         = 'timer'
COMMENT       = 'kommentar'
EMPLOYEE_ID   = 'ansattnummer'
DEFAULT_STEPS = ['anim','light','comp']
HOURS_DAY     = 7.5
SEC_PER_DAY = {'layout': 40,
               'anim': 5.3,
               'knerten4': 5
               }
CSV_DIR       = 'S:/Schedule'
RAW_INPUT     = not qshot.DEV
ROUND = 2
IGNORE = [
    ['Frode Mohrsen','2016-01-21'],
    ['Frode Mohrsen','2016-01-25'],
    ['Frode Mohrsen','2016-01-26'],
    ['Frode Mohrsen','2016-01-27'],
    ['Frode Mohrsen','2016-01-28'],
    ['Frode Mohrsen','2016-01-29'],
    ['Frode Mohrsen','2016-02-01'],
    ['Frode Mohrsen','2016-02-02'],
    ['Frode Mohrsen','2016-03-17'],]

NAME_CAN_START_WITH = ('asset','sequence','seq','shot','char:','prop:','set:')
MAP_NAME_TO_TYPE = {'char:':'Asset', 'prop:':'Asset', 'set:':'Asset'}

DIGITS = list('0123456789,.')



def _timing(key, tm):
	tm2 = time.time()
	TIMING[key][0] += 1
	TIMING[key][1] += tm2 - tm
	return tm2

TIMING = {
        '_cast_to_int_or_float': [0, 0],
        '_parse_comment': [0, 0],
        '_set_row_step_etype': [0, 0],
        '_set_user': [0, 0],
        '_set_hours': [0, 0],
        'init': [0, 0],
        'a': [0, 0],
        'b': [0, 0],
        'c': [0, 0],
        'd': [0, 0],
        'e': [0, 0],
    }


class TripleRowClean(sdict):
	"""
	The ``TripleRow`` class takes a single csv row and extracts all relevant information from it.

	Since each row may contain hours logged on multiple tasks, a ``TripleRow`` may
	contain task entries for the same step, but for several different tasks on multiple entities:

	The original TripleTex entries look like this: ::

		Aktivitet navn    ansatt      timer     kommentar
		---------------   ----------  -------   ----------------------------------------
		SEQ: 01 Layout    Frode       7.5       q001.0
		SEQ: 01 Layout    Frode       5         q001.0,q002.0
		SEQ: 03 Anim      Frode       5.6       q002.0
		SEQ: 03 Anim      Frode       7         q001.0,q002.0,q003.0
		---------------   ----------  -------   ----------------------------------------

	We use the names of Tripletex tasks to figure out which rows should be matched
	to Qshot tasks. The naming is *'{entity_type} {weight} {step}'* - for example
	*'ASSET 01 model'* or *'SEQ: 03 anim'*. The artist then enters the name of the
	asset or sequence worked on in the Tripletex task's comment field.

		>>> reader = TruckerTexas('kutoppen',
		...                       'S:/schedule/tripletex_kutoppen.csv',
		...                        steps=['layout','block','anim'])
		>>> reader.logentries_resolved
		[<TripleRow(layout:q002.0 - Frode, 2016-05-26)>,
		 <TripleRow(layout:q001.0,q002.0 - Frode, 2016-05-26)>,
		 <TripleRow(anim:q002.0 - Frode, 2016-05-26)>,
		 <TripleRow(anim:q001.0,q002.0,q003.0 - Frode, 2016-05-26)>]


		>>> reader.logentries_resolved[3].__dict__
		   {'_critical_errors': [],
			'_entities': ['q002.0', 'q003.0'],
			'_entities_unresolved': ['q004.0'],
			'_entity_type': 'Sequence',
			'_hours': 3.75,
			'_step': 'anim',
			'_task_entries': [<_TaskWithTimeLog>, <_TaskWithTimeLog>],
			'_tasks': [{'code': 'q002.0_anim', 'id': 65260L, 'link_type': 'Sequence', 'step': 'anim'},
					   {'code': 'q003.0_anim', 'id': 65261L, 'link_type': 'Sequence', 'step': 'anim'}],
			'_user': {'employee_id': 16,
					  'id': 45,
					  'shortname': 'Frode'},
			'aktivitet navn': 'SEQUENCE: 02 Anim',
			'ansatt': 'Frode Mohrsen',
			'ansattnummer': 16,
			'dato': '2016-05-26',
			'kommentar': 'q002.0,q003.0,q004.0',
			'timer': 7.5,
			'uke': 21,
			<...>}

	Those csv rows that are resolved, and whose step is included in the
	``step`` argument, are added to ``TruckerTexas.logentries_resolved``.
	Each of these are instances of ``TripleRow``. ::

	Most of the parsing and resolving - to connect the csv data to the relevant Qshot tasks,
	is done by ``TripleRow``.
	"""

	##class EntityHourEntry(object):
	##	def __init__(self, entity, hours, word):
	##		self.entity = entity
	##		self.hours = hours
	##		self.word = word
    ##
	##	def __repr__(self):
	##		return '<EntityHourEntry %s/%s/%s>' % entity, hours, word

	def __init__(self, import_steps, tasks_all, entitynames_lower, users, data, row_number):
		tm_total = time.time()

		self._critical_errors = []
		self._warnings = []
		# Need some method to resolve Tripletex step names against Qshot. Just hack it for now
		if data[NAME]=='CHAR ASSET FX':
			self._row_step = 'assfx'
		else:
			self._row_step = data[NAME].split(' ')[-1].lower()
		tm = _timing('a', tm_total)

		self._entities_unresolved = []
		##self._tasks_unresolved = []
		self._no_task_found = []
		self._words = []
		self._row_number = row_number
		tm = _timing('b', tm)

		self._task_linked_entities_lower = entitynames_lower # map(unicode.lower, task_linked_entities)
		tm = _timing('c', tm)
		self._tasks_all_lower = tasks_all # dict((k.lower(), v) for k,v in tasks_all.items()) OH GOD NO!
		tm = _timing('d', tm)

		##self._resolved_hours = None

		# cast data to float or int where applicable
		tm = time.time()
		self._cast_to_int_or_float(data)
		tm = _timing('_cast_to_int_or_float', tm)

		self.__dict__.update(data)
		self.data = data

		if not data[COMMENT]:
			raise Exception('no comment')

		# Split comment by comma, then look for entries with or without hours specified
		self._parse_comment(self[COMMENT], self._tasks_all_lower, self._task_linked_entities_lower)
		tm = _timing('_parse_comment', tm)

		# Extract step and entity type from row - eg 'ASSET: 02 Model'
		self._set_row_step_etype(import_steps)
		tm = _timing('_set_row_step_etype', tm)

		# Match employee_id in CSV to corresponding Qshot user.
		self._set_user(users)
		tm = _timing('_set_user', tm)

		self._set_hours()
		_timing('_set_hours', tm)
		_timing('init', tm_total)
		self

	def __repr__(self):
		x = self
		x = "<TripleRow({tasks} - {user}, {date}, {numtasks} task{s}/{hours} hours \"{comment}\") at {address}>"\
	       .format(tasks    = ','.join([t['code'] for t in x._tasks]),
	               user     = x._user['shortname'] if x._user else 'NONE',
	               date     = x.data[DATE],
	               hours    = x[HOURS],
	               numtasks = len(x._tasks),
	               s        = '' if len(x._tasks) == 1 else 's',
	               comment  = x[COMMENT],
	               address = hex(id(x)).upper().replace('X', 'x'))
		return x

	def _parse_comment(self, comment, all_tasks, task_linked_entities):
		"""
		* First clean up commas - they're used as separators, but users may
		  accidentally use commas for decimals instead of dot.
		* Split comment by comma, then look for entries with or without hours specified
		  For example 'seq1,seq2' - or 'seq1:1, seq2:3' - and so on
		* Hook up tasks
		"""

		# Double check goddamn Michelle tasks
		##if 'q005' in comment:
		##	if 'q005_003.0' in comment:
		##		print("HGHGKGKJGK&PT(TO&O*TO")
		##	comment = comment.replace('q005.0_s002.0, q005_003.0', 'q005.0')
		##	print '\n',self[NAME], self[USER].split(' ')[0], comment, self[HOURS]
        ##
        ##
		##"""
		##SEQ: ANIM Yaprak   q005.0                          2.5     2.5
		##SEQ: ANIM Michelle q009.0_s016.0, q005.0_s002.0    7.5     3.75
		##SEQ: ANIM Michelle q005.0_s002.0, q005_003.0       7.5     7.5
		##SEQ: ANIM Michelle q009.0, q005.0,  q005.0         7.5     3.75
		##SEQ: ANIM Michelle q005.0                          7.5     3.75
		##"""

		if '#' in comment:
			# Secret commenting functionality - we only use this for unit testing for now
			secret_comment = comment.split('#')[-1].strip()
			comment = comment.split('#')[0].strip()

		# First split comment by commas, so we get 'foo,bar:2' > ['foo','bar:2']
		split_commas =  [x.strip() for x in comment.strip().split(',') if x.strip()]
		if len(split_commas)==1:
			comment2 = split_commas[0] # only one entry
		else:
			# Oh man, I don't rembember what this is good for, since we just
			# reconstruct the comment string WITH commas again afterwards
			comment2 = []
			for i, chunk in enumerate(split_commas):
				if not chunk:
					pass # redundant
				elif i==len(split_commas)-1:
					comment2.append(chunk)
				elif chunk[-1].isdigit() and split_commas[i+1] and split_commas[i+1][0].isdigit():
					comment2.append(chunk+'.')
				elif chunk.strip()[-1].isdigit() and split_commas[i+1] and split_commas[i+1][0].isdigit():
					# should we strip?
					comment2.append(chunk+'.')
				else:
					comment2.append(chunk+',')

		# Split comment by comma, then look for entries with or without hours specified
		# For example 'seq1,seq2' - or 'seq1:1, seq2:3' - and so on
		entities_hours = {}
		words = re.sub(' +',' ',''.join(comment2).replace(',',' '))
		words = [x.strip() for x in words.split(' ') if x]

		def _convert_shotnames(words):
			# If user has written shotname, convert to seqname\
			convert_shotname = False
			for i, word in enumerate(words):
				if is_shotname(word):
					words[i] = word.split('_')[0]
					convert_shotname = True
			if convert_shotname:
				words = h.list_unique(words)
			return words

		words2 = _convert_shotnames(words[:])
		if words!=words2:
			print 'Shotnames to seq:', words, '>', words2

		self._words = [w.lower() for w in words2]
		self._words_resolved, self._words_unresolved = [], []

		for w in self._words:
			if ':' in w:
				splat = [x.strip() for x in w.lower().split(':')]
				if len(splat)==2:
					# hours specified in comment - eg 'seq1:1, seq2:3'
					entity, hours = splat
				else:
					print '*'*80
					print 'WARNING'
					try:
						msg =  (u"    Failed to parse comment entry '%s' in line %s."
						       " The comment will be ignored.") % (x, self._row_number)
						print(msg)
						self._warnings.append(msg)
					except UnicodeDecodeError:
						msg = ("    Failed to parse comment entry in line %s, probably because certain Scandinavian letters were used. "
						       " The comment will be ignored.") % (self._row_number)
						print(msg)
						self._warnings.append(msg)
					print '   ',self[NAME], '-', self[USER], '-', self[DATE]
					print "    User comment: '%s'" % self[COMMENT].strip()
					entity, hours = w, None
					print '*'*80
			else:
				# Single entity mentioned in comment
				entity, hours = w, None

			if entity.endswith(self._row_step):
				# User put task name in comment, not just entity name
				entity = entity.replace('_'+self._row_step, '')

			if entity in task_linked_entities:
				# Entity mentioned in comments found in list of db task entities
				# Add the hours value to entities hours - eg {'q050.0': '0.5'}
				entities_hours[entity] = hours
				self._words_resolved.append(w)
			else:
				self._words_unresolved.append(w)
				self._entities_unresolved.append(entity)

		# Hack to highlight unresolved words in Jupyter table
		self._wordstring = self._highlight_comment_words()

		# Hook up tasks
		self._tasks = []
		for entity, hours in entities_hours.items():
			if hours:
				if not all([x in DIGITS for x in hours]):
					##print (u'\nERROR line %i - Failed to extract hours from comment by %s on %s:\n    "%s"'
					##       % (self._row_number, self[USER], self.dato, self[COMMENT]))
					##self._warnings.append(u'Failed to extract hours - got %s' % hours)
					hours = None
				else:
					if hours=='.0.5':
						# fuuuuuuck
						hours = '0.5'
					try:
						hours = float(hours)
					except ValueError:
						msg = ('WARNING line %i - Could not convert %s to a decimal value.'
						       ' (%s/%s - "%s")') % (self._row_number, hours, self.dato, self.ansatt, self.kommentar)
						self._warnings.append(msg)
						print(msg)
						hours = 0
			else:
				hours = None

			task_code = entity + '_' + self._row_step
			if task_code not in all_tasks.keys():
				self._no_task_found.append([entity, hours])
				try:
					wrn = ('WARNING line %i - No matching task: %s %s, %s - "%s"'\
					       % (self._row_number, self[NAME], self[USER], self.dato, self[COMMENT]))
				except:
					wrn = 'WARNING line %i - No matching task: %s - "%s"' \
					    % (self._row_number, self.dato, self[COMMENT])
				print(wrn)
				self._warnings.append(wrn)

			else:

				self._tasks.append({'entity': entity,
					                'hours': hours,
					                'step': self._row_step,
					                'date': self.data[DATE]})
				if task_code in all_tasks.keys():
					self._tasks[-1].update(all_tasks[task_code])
				##print self.kommentar, '-', entity, '/', hours, '-', self['aktivitet navn'], self._row_step

##		if self._resolved_hours and self[HOURS] != self._resolved_hours:
##			print '-'*80
##			print 'WARNING'
##			print (u"    Failed to resolve all hour entries in line %s." % self._row_number)
##			print self[HOURS] , self._resolved_hours
##			print '   ',self[NAME], '-', self[USER], '-', self[DATE]
##			print "    User comment: '%s'" % self[COMMENT].strip()
##			self._warnings.append("Failed to resolve all hour entries in line %s." % self._row_number)
##			print '-'*80
		self

	def _highlight_comment_words(self):
		# Hack to highlight unresolved words in Ipython table
		# I'm so sorry for this being ugly
		"""
		crate_kjapp_model:added lanterns bunting_model:scale fix gaffeltruck1_model:publish fix planks_model:publish fix bolt_and_nut_model:scale fix barnehagetante_model:uv fix
		crate_kjapp_model:added lanterns, bunting_model:scale fix, gaffeltruck1_model:publish fix, planks_model:publish fix, bolt_and_nut_model:scale fix, barnehagetante_model:uv fix,
		"""
		fy_faen = self[COMMENT].strip().replace(',',', ').replace('   ',' ').replace('  ',' ').split(' ')
		for x in self._words_unresolved:
			for i, w in enumerate(fy_faen):
				if x==w.replace(',',''):
					fy_faen[i] = '<font color=red>%s</font>' % x
		self._wordstring = self[COMMENT] + '<br>' + ' '.join(fy_faen)
		self._wordstring = ' '.join(fy_faen)
		return self._wordstring


	def _set_row_step_etype(self, steps):
		"""Extract step and entity type from row - eg 'ASSET: 02 Model'"""
		# eg 'ASSET: 02 Model'
		words = self[NAME].lower().split(' ')
		etype = words[0].replace(':','').capitalize()
		if any([words[0].startswith(x) for x in MAP_NAME_TO_TYPE]):
			etype = MAP_NAME_TO_TYPE[words[0]]
		# Hack hack hack
		if self._row_step=='assfx':
			step = 'assfx'
		else:
			step = words[-1]
			if step!=self._row_step:
				qshot.RAISE_HELL('step')

		if step=='design':
			# yet another hack. This time so we don't have to bother Sylvia with\
			# adjusting stuff to this idiotic system
			self._entity_type, self._row_step = 'Asset', 'design'
		elif step in steps\
		   and etype in ('Asset','Sequence','Seq','Shot'):
			self._entity_type, self._row_step =  etype, step
		elif step=='assfx' and etype in ('Char', 'Asset'):
			self._entity_type, self._row_step =  etype, step
		else:
			self._entity_type, self._row_step = '', ''
		if self._entity_type=='Seq':
			self._entity_type = 'Sequence'


	def _set_hours(self):
		"""
		Handle entries without hours entered in comment, including where OTHER
		tasks on the same row has hour comments
		"""
		# For entities that have no hours entered in the comment, decide average
		# by first subtracting hours entered on any other entities in comment,
		# then divide the remaining task hours by number of entities without
		# hours in comment.
		entries_w_hours  = [x for x in self._tasks if x['hours'] is not None]
		entries_wo_hours = [x for x in self._tasks if x['hours'] is None]
		specified_hours  = sum([float(x['hours']) for x in entries_w_hours])
		remaining_hours = (self[HOURS] - specified_hours)
		if entries_wo_hours:
			remaining_hours  /= len(entries_wo_hours)
		for entry in entries_wo_hours:
			entry['hours'] = remaining_hours


	def _set_user(self, users):
		"""
		Match employee_id in CSV to corresponding Qshot user.

		All Qvisten employees have an id number that is used in Tripletex,
		and is added to the user record in Qshot as well.
		"""
		self._user = users.get(self[EMPLOYEE_ID])
		if not self._user:
			try:
				username = '%s, ' % str(self.ansatt)
			except:
				username = ''
			message = ('Could not find matching user for %semployee id %s.') % (username, self.ansattnummer)
			self._critical_errors.append(message)


	def _cast_to_int_or_float(self, data):
		data_updates = {}
		for k,v in data.items():
			if k==DATE:
				data_updates[k] = tx_repr.strptime(v)
				continue
			elif k==COMMENT:
				continue

			##if k==HOURS:
			##	data_updates[HOURS] = float(data[HOURS].replace(',','.')) # hour entry for whole record

			if v and all([x.isdigit() for x in v]):
				data_updates[k] = int(v)
			elif v and all([x in DIGITS for x in list(v)]):
				# floats may be written as 1.0 or 1,0 - so we're checking for both
				data_updates[k] = float(v.replace(',','.'))
		data.update(data_updates)
		del(data_updates)

##def test():
##	import _test_data as t
##	comments = [
##	    #'monkeyWoollySpiderCaptain:3,0-design,monkeyScout:5,36-design',
##	    #'monkeySpiderA:2,66-design,blackLadyCaptainsCabinInt:0,5-design,pelican:3,75-design,pinky:1,33-design',
##	    #'pinky:2,33-design,pelican:5,99-design',
##	    #'monkeySpiderA:3,5 - Hodeskisser, sirikit:3 - Turnaround, sirikit:1 - DesignAttachNewHeadToBody',
##	    #'kjuttavigaDiningRoomInt - Designskisse'
##	    'fruitChilliA 0.25, fruitChilliB 0.25, fruitChilliC 0.25, fruitChilliD 0.25, fruitPapricaA 0.25, fruitPapricaB 0.25, fruitPotatoA 0.25'
##	]
##	#rows = [x for x in t.ROWS if x['kommentar'] in comments]
##	rows = t.ROWS[:3]
##	RESULTS = []
##	for i, row in enumerate(rows):
##		rowobj = TripleRowClean(t.STEPS, t.TASKS_ALL, t.LINKED_ENTITIES, t.USERS, row, i)
##		RESULTS.append((row, rowobj))
##
##	for source, result in RESULTS:
##		#fuckyou = []
##		#for t in result._tasks:
##		#	fuckyou.append([dict()])
##		print source['kommentar']
##		for t in result._tasks:
##			print '\t', dict((k, t[k]) for k in ('entity','step','hours'))
##	source
##if __name__=='__main__':
##	test()
