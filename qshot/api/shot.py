import re
from fnmatch import fnmatch

class ShotNameMatch(object):
	"""Prodces a string that can be used with ``fnmatch`` or in SQL queries to
	match shot names. This *only* works with Qvisten's shot naming conventions
	(*q001.0_s001.0* etc)"""
	def __init__(self, shotname, searchtext):
		self.shotname = shotname
		self.searchtext = searchtext
		self.searchtext_cleaned = self._clean_searchtext(shotname, searchtext)

	@classmethod
	def _clean_searchtext(cls, searchtext, print_=False):
		"""Standardizes the input string for easier matching."""
		result = searchtext.strip().lower()
		result = re.sub(' +',' ',result)
		result = re.sub('_+',' ',result)

		# only use space as separator here
		result = result.replace('_',' ')

		# always put q first, unless only searching for shot or have wildcard first
		if not any([result.startswith(x) for x in ('q','s','*')]):
			result = 'q'+result

		# insert s before shot number
		if 's' not in result:
			result = result.replace(' ', ' s').replace('_', '_s')
		elif 's' in result and ' s' not in result:
			result = result.replace('s', ' s')

		for x, y in [('qq', 'q'), ('**', '*'), ('ss','s')]:
			if x in result: # if statement here so we can put breakpoint
				result = result.replace(x, y)

		# remove extra spaces
		result = re.sub(' +',' ',result)

		if print_:
			print '_clean_searchtext:  ',searchtext.ljust(13), result
		return result.strip()

	@classmethod
	def _split_seq_shot(self, searchtext):
		seq, shot = '', ''
		searchtext = re.sub(' +',' ',searchtext) # just to be on the safe side
		splat = searchtext.strip().split(' ')

		if not splat:
			raise ValueError('Parse error - cleaned search text is empty')

		elif len(splat)>2:
			raise ValueError('Too many spaces in search text')

		#if len(splat)==1:
		if splat[0].startswith('q'):
			if len(splat)==1:
				seq, shot = splat[0], ''
			else:
				seq, shot = splat
		elif splat[0].startswith('s'):
			seq, shot = '', splat[0]
		elif len(splat):
			seq, shot = splat[0], ''
		else:
			seq, shot = splat

		if seq.startswith('q'):
			seq = seq[1:]
		if shot.startswith('s'):
			shot = shot[1:]
		return [seq, shot]
	"""
1            q001**
s1           q*
q            None
s            None
q1s1         q001*_s001*
 q1 s1       q001*_s001*
q1_s1        q001*_s001*
q1__s1       q001*_s001*
q1_ _s1      q001*_s001*
q1*s*1       q1*_s*1
q1*s1        q1*_s001*
q*1 1        q*1_s001*
q1 s1        q001*_s001*
q1_s1        q001*_s001*
q1_001       q001*_s001*
q01 s01      q001*_s001*
q1 1         q001*_s001*
q1.2s1       q001.2_s001*
q1.2 1       q001.2_s001*
q1.2 1.1     q001.2_s001.1
q1 1         q001*_s001*
1 1          q001*_s001*
1 s1         q001*_s001*

"""

	@classmethod
	def _make_numbers(self, seq, shot):
		def pad_num(text):
			if '*' in text:
				return text
			if '.' in text:
				num1,num2 = text.split('.')
				return '%03d.%s' % (int(num1), num2)
			else:
				return '%03d*' % int(text)

		def wildcard(prefix, text):
			if not text.startswith('*'):
				text = prefix+text
			if '.' not in text and not text.endswith('*'):
				text = text + '.*'
			return text

		if seq:
			if '*' in seq:
				seq = wildcard('q', seq)
			else:
				seq = 'q'+pad_num(seq)
		if shot:
			if '*' in shot:
				shot = wildcard('s', shot)
			else:
				shot = 's'+pad_num(shot)

		if seq and shot:
			return '%s_%s' % (seq, shot)
		elif seq:
			return seq
		elif shot:
			return shot
		else:
			return 'x'




def test_clean_searchtext(): # q00* > q00*.
	for pattern, expect in [('q1s1',    'q1 s1'    ),
	                        (' q1 s1 ', 'q1 s1'    ),
	                        ('q1_s1 ',  'q1 s1'    ),
	                        ('q1__s1 ', 'q1 s1'    ),
	                        ('q1_ _s1 ', 'q1 s1'    ),
	                        ('q1*s*1',  'q1* s*1'  ),
	                        ('q1 s1',   'q1 s1'    ),
	                        ('q1_s1',   'q1 s1'    ),
	                        ('q1_001',  'q1 s001'  ),
	                        ('q01 s01', 'q01 s01'  ),
	                        ('q1 1',    'q1 s1'    ),
	                        ('q1.2s1',  'q1.2 s1'  ),
	                        ('q1.2 1',  'q1.2 s1'  ),
	                        ('q1.2 1.1','q1.2 s1.1'),
	                        ('q1 1',    'q1 s1'    ),
	                        ('1 1',     'q1 s1'    ),
	                        ('1 s1',    'q1 s1'    ),
	                        ('1',       'q1'       ),
	                        ('s1',      's1'       )]:
		result =  ShotNameMatch._clean_searchtext(pattern)
		if  result != expect:
			# Do it again, in case we want to set a breakpoint here
			ShotNameMatch._clean_searchtext(pattern)
			raise AssertionError("Passed '%s' - expected %s; got '%s'"
			                     % (pattern, expect, result))
test_clean_searchtext()


def test_split_seq_shot():
	for pattern, expect in [('q1s1',    ['1','1']    ),
	                        (' q1 s1 ', ['1','1']    ),
	                        ('q1_s1 ',  ['1','1']    ),
	                        ('q1__s1 ', ['1','1']    ),
	                        ('q1_ _s1 ',['1','1']    ),
	                        ('q1*s*1',  ['1*','*1']  ),
	                        ('q1*s1',   ['1*','1']   ),
	                        ('q*1 1',   ['*1','1']   ),
	                        ('q1 s1',   ['1','1']    ),
	                        ('q1_s1',   ['1','1']    ),
	                        ('q1_001',  ['1','001']    ),
	                        ('q01 s01', ['01','01']    ),
	                        ('q1 1',    ['1','1']    ),
	                        ('q1.2s1',  ['1.2','1']  ),
	                        ('q1.2 1',  ['1.2','1']  ),
	                        ('q1.2 1.1',['1.2','1.1']),
	                        ('q1 1',    ['1','1']    ),
	                        ('1 1',     ['1','1']    ),
	                        ('1 s1',    ['1','1']    ),
	                        ('1',       ['1','']     ),
	                        ('s1',      ['','1']     ),
	                        ('q',       ['','']      ),
	                        ('s',       ['','']      )]:
		cleaned = ShotNameMatch._clean_searchtext(pattern)
		result =  ShotNameMatch._split_seq_shot(cleaned)

		if  result != expect:
			# Do it again, in case we want to set a breakpoint here
			ShotNameMatch._split_seq_shot(pattern)
			raise AssertionError("Passed '%s' - expected %s; got '%s'"
			                     % (pattern, expect, result))
test_split_seq_shot()



def test_make_numbers():
	for pattern, expect in [ ('q1*s*1',  ['1*','*1']  ),
	                        ('q1*s1',   ['1*','1']   ),
	                        ('00*',   ['1*','1']   ),
	                        ('q*1 1',   ['*1','1']   ),
	                        ('q1 s1',   ['1','1']    ),
	                        ('q1_s1',   ['1','1']    ),
	                        ('q1_001',  ['1','001']    ),
	                        ('q01 s01', ['01','01']    ),
	                        ('q1 1',    ['1','1']    ),
	                        ('q1.2s1',  ['1.2','1']  ),
	                        ('q1.2 1',  ['1.2','1']  ),
	                        ('q1.2 1.1',['1.2','1.1']),
	                        ('q1 1',    ['1','1']    ),
	                        ('1 1',     ['1','1']    ),
	                        ('1 s1',    ['1','1']    ),
	                        ('1',       ['1','']     ),
	                        ('s1',      ['','1']     ),
	                        ('q',       ['','']      ),
	                        ('s',       ['','']      ),

	                        ('q1s1',    ['1','1']    ),
	                        (' q1 s1 ', ['1','1']    ),
	                        ('q1_s1 ',  ['1','1']    ),
	                        ('q1__s1 ', ['1','1']    ),
	                        ('q1_ _s1 ',['1','1']    ),
	                       ]:
		cleaned = ShotNameMatch._clean_searchtext(pattern)
		seq, shot =  ShotNameMatch._split_seq_shot(cleaned)
		seqshotnum =  ShotNameMatch._make_numbers(seq, shot)
		print '%s%s[%s%s] - %s' % (pattern.ljust(13), cleaned.ljust(13),
		                            seq.rjust(4), shot.rjust(4), seqshotnum)

##		if  result != expect:
##			# Do it again, in case we want to set a breakpoint here
##			ShotNameMatch._split_seq_shot(pattern)
##			raise AssertionError("Passed '%s' - expected %s; got '%s'"
##			                     % (pattern, expect, result))
test_make_numbers()
test_make_numbers()


import time
import qshot
import qshot.config as CONFIG
import qshot.configg.gui as CONFIG2
import qshot.api._base as base
import qshot.sql.model as m
from sqlalchemy.sql.expression import _BinaryExpression
import qshot.sql.helpers as sqh
import qshot.api.query as api_query
import qshot.config_tasks as config_tasks

ENTITY_TYPE = 'Shot'
TABLE = m.Shot

from qshot.loggers import register_logger, get_logname
__debug = register_logger(get_logname(__file__)).debug
__critical = register_logger(get_logname(__file__)).critical



"""
S:\pipeline\external\python\site-packages\sqlalchemy\sql\expression.py:1921:
SAWarning: The IN-predicate on "Version.shot_id" was invoked with an empty
sequence. This results in a contradiction, which nonetheless can be expensive
to evaluate. Consider alternative strategies for improved performance.

  return self._in_impl(operators.in_op, operators.notin_op, other)
"""
def find(*args, **kwargs): # i hink qshot calls reader.find_shots most of the time
	import qshot.api.find as api_find
	return api_find.find('Shot', *args, **kwargs)
##	if kwargs.get('api2'):
##		import qshot.api.find as api_find
##		return api_find.find('Shot', *args, **kwargs)
##	else:
##		return _find(*args, **kwargs)


def create(
    code        = '',
    project = None,
    sequence = None,
    assert_unique = True,
    commit = True,
    **kwargs):

	args = kwargs.copy()
	args['code'] = code

	if not code:
		raise ValueError('Code field is empty')
	project = base.resolve_entity('Project', project)
	sequence = base.resolve_entity('Sequence', sequence, project)
	args['project'] = project
	args['sequence'] = sequence

	if assert_unique:
		if not project or project.id is None:
			# project must be comitted in order to check uniqueness. Probably stupid
			raise Exception('Cannot check uniqueness of asset name when no project '
						    'specified, or project hasn\'t been comitted yet')
		assets_w_same_code = sqh.execute(
			"SELECT id, code from Shot where code='%s' and project_id=%s" % (code, project.id))
		if assets_w_same_code:
			raise base.UniqueNameError("A Shot named '%s' already exists in project '%s'"
						               % (code, project.code))

	ARGS = {}
	columns = m.Shot.columns()
	for k, v in args.items():
		if k in columns:
			ARGS[k] = v

	ENTITY = m.Shot(**ARGS)
	ENTITY.add_to_session()

	if commit:
		ENTITY.commit()

	return ENTITY

##if __name__=='__main__':
##	create('q666.0_s000.0', 'kongsberg_uae', 'q666.0', title='TestRenders')

def _find(conditions = None,  # args to queryset
          #dates      = None,
          text_search = '',
          columns    = None,
          group_by   = None,
          order_by   = None,
          joinedload = None,
          exclude_omitted = True,

          # simple clauses
          id         = -1,
          code       = -1,
          project    = -1,

          # relational clauses
          asset      = -1,
          #asset_id   = -1,

          # shot specific clauses
          master_versions = '',

          #caller = '',

          # what to return
          return_query = True,
          extract = False,

          *expressions,
          **kwargs
          ):
	print 'DEPRECATED: api.shot.find'
	expressions = list(expressions)
	initial_args = locals().copy()
	id
	ARGS = {}
	for k, v in initial_args.items():
		if k == 'kwargs':
			continue
		elif v == -1:
			'no_value break'
			continue
		elif v == qshot.NO_VALUE: # 2014-06-22 exclude -1 args immediately
			continue
		elif isinstance(v, _BinaryExpression):
			expressions.append(v)
			ARGS[k] = -1
		else:
			ARGS[k] = v
	ARGS.update(kwargs)

	QUERY_ARGS = {}
	for k in ('conditions', 'text_search', 'columns', 'group_by', 'order_by',
		      'exclude_omitted', 'joinedload', 'expressions'):
		QUERY_ARGS[k] = ARGS.pop(k)

	"""
	del(conditions, dates, columns, group_by, order_by, joinedload,
	    exclude_omitted, id, code, project, asset, shot, expressions,
	    step, status, usernames, start_date, due_date, duration, link_type)
	"""


	if ENTITY_TYPE == 'Task':
		# TASK SPECIFIC sanity check
		if ARGS['asset'] != -1 and ARGS['link_type'] not in ('Asset',-1, None,''):
			raise ValueError("Cannot filter by asset when 'link_type' is set to '%s'" % link_type)
		if ARGS['shot'] != -1 and ARGS['link_type'] not in ('Shot',-1, None,''):
			raise ValueError("Cannot filter by shot when 'link_type' is set to '%s'" % link_type)

		# Resolve links. This may fire off separate queries, so lots of optimisation
		# to do here. We should cache the entities, and use id if that is whats passed.
		if isinstance(ARGS['asset'], (int,long)):
			QUERY_ARGS['expressions'].append(
				TABLE.asset_id == ARGS['asset'])
		elif isinstance(ARGS['shot'], (int,long)):
			QUERY_ARGS['expressions'].append(
				TABLE.shot_id == ARGS['shot'])

##	if ARGS['project']  == ----1:
##		ARGS['project'] = None
##	if ARGS['project']:
##		ARGS['project'] = base.resolve_entity('Project', ARGS['project'])
##		"""
##		something really isnt working here:
##		DOESNT WORK:
##		   QUERY_ARGS['expressions'].append(TABLE.project_id==ARGS['project'].id)
##		WORKS:
##		   QUERY_ARGS['expressions'].append(TABLE.project_id==ARGS['project'].id)
##		"""
##		QUERY_ARGS['expressions'].append(TABLE.project_id==ARGS['project'].id)
##

# resolve link args. Need big refactor here
#	resolved_shit
##	if ENTITY_TYPE == 'Task':
##		for k in ('shot', 'asset'):
##			if ARGS[k] not in (-1,'',None):
##				ARGS[k] = base.resolve_entity(k.capitalize(), ARGS[k], project=ARGS['project'])
##				QUERY_ARGS['expressions'].append(getattr(TABLE, k+'_id') == ARGS[k].id)

#!!! this is already implemented on queryset
##def add_project(self, project):
##	import qshot.api.scratch
##	clause = qshot.api.scratch.make_project_clause(self.table, project)

	if 1:# ENTITY_TYPE == 'Task':
		for k, v in ARGS.items():
			if v != -1:
				if k == 'project':
					ARGS['project'] = base.resolve_entity('Project', ARGS['project'])
					"""
					something really isnt working here:
					DOESNT WORK:
					   QUERY_ARGS['expressions'].append(TABLE.project_id==ARGS['project'].id)
					WORKS:
					   QUERY_ARGS['expressions'].append(TABLE.project_id==ARGS['project'].id)
					"""
					QUERY_ARGS['expressions'].append(TABLE.project_id==ARGS['project'].id)

					ARGS['project'] = base.resolve_entity('Project', ARGS['project'])

				elif k in TABLE.columns()\
					 and not (ENTITY_TYPE == 'Task' and k in ('asset', 'shot', 'project')):
					QUERY_ARGS['expressions'].append(getattr(TABLE, k) == ARGS.pop(k))

					#QUERY_ARGS[k] = ARGS.pop(k)

##		if k not in ('conditions', 'caller', 'text_search', 'dates', 'columns',
##		             'group_by', 'order_by', 'exclude_omitted', 'joinedload',
##		             'extract', 'execute', 'magic', 'expressions', 'kwargs'):
##			if v != -1:
##				kwargs[k] = v

	# --------------------------------------------------------------------------
	queryset = api_query.QuerySet(ENTITY_TYPE, **QUERY_ARGS)
	q = queryset.query
	# --------------------------------------------------------------------------
	if ENTITY_TYPE == 'Task' and ARGS['dates']:
		# TASK SPECIFIC, though not really - refactor to work w other date columns
		date_query = api_query.DateQuery(q, ARGS['dates'])
		date_query.print_()
		q = date_query.query

	queryset.query = q

	if ENTITY_TYPE=='Shot' and master_versions:
		assert isinstance(master_versions, basestring)
		shots = q.all()
		add_master_version_to_shot(shots, master_versions, inject=True)
		if extract:
			return [s.extract() for s in shots]
		return shots

	if return_query:
		return queryset
	elif extract:
		return [rec.extract() for rec in query]
	else:
		return queryset.all()


def add_master_version_to_shot(shots, step, inject=False):
	import qshot.api.version as api_version
	tm = time.time()
	ids = [s['id'] for s in shots]
	versions = m.Version.find(m.Version.shot_id.in_(ids),
		                      m.Version.step==step,
		                      m.Version.master==True)
	print 'VERSION QUERY',round(time.time()-tm, 4)
	#versions = [v.extract() for v in versions]
	versions = map(api_version._add_version_data, versions)
#	for v in version:
	#versions = [v.extract() for v in versions]
##	if not versions:
##		for s in shots:
##			s['version_latest'] = None
##			s['versions'] = []
##	else:
	versions_by_shot_id = dict((v['shot_id'],v) for v in versions)
	versions = {}
	for s in shots:
		versions[s['id']] = versions_by_shot_id.get(s['id'])
		if inject:
			s['version_latest'] = versions[s['id']]
##		version =  versions_by_shot_id.get(s['id'])
##		if not version:
##			s['version_latest'] = None
##			s['versions'] = []
##		else:
##			version = version.extract()
##			version = _add_version_data(version)
##			s['version_latest'] = version
##			s['versions'] = []

	return versions

def _check_records(records):
	if not records:
		return {}
	elif isinstance(user_records, (list, tuple)):
		return dict((x.id, x) for x in records)
	elif isinstance(records, dict):
		return records
	else:
		raise TypeError("'records' must be dict or list")

##
##def apply_audio(shots, audiopath):
##	#raise NotImplementedError('audio')
##	shots = base.resolve('Shot', shots)
##	audio_offset = 0#shots[0].edit_in
##	for s in shots:
##		s.audio = audiopath
##		s.audio_offset = audio_offset#s.edit_in - audio_initial_offset
##		audio_offset += s.cut_duration
##	shots[0].commit()

##def apply_audio(shots, audiopath):
##	#raise NotImplementedError('audio')
##	shots = base.resolve('Shot', shots)
##	audio_offset = 0#shots[0].edit_in
##	for s in shots:
##		s.audio = audiopath
##		s.audio_offset = audio_offset#s.edit_in - audio_initial_offset
##		audio_offset += s.cut_duration
##	shots[0].commit()

##
##def apply_audio(shots, audiopath):
##	#raise NotImplementedError('audio')
##	shots = base.resolve('Shot', shots)
##	audio_offset = 0#shots[0].edit_in
##	for s in shots:
##		s.audio = audiopath % s.code
##		s.audio_offset = 0
##		#audio_offset += s.cut_duration
##	shots[0].commit()

##FITTE = {}
##for s in SATAN:
##	FITTE[s.id] = [s.audio, s.audio_offset]

##FAENFAENFAEN = {25695L: [u'N:/Odd/editorial/sequences/q007.0/audio/q007.0_v001.wav', 0L],
##                25696L: [u'N:/Odd/editorial/sequences/q007.0/audio/q007.0_v001.wav', 192L],
##                25697L: [u'N:/Odd/editorial/sequences/q007.0/audio/q007.0_v001.wav', 398L],
##                25698L: [u'N:/Odd/editorial/sequences/q007.0/audio/q007.0_v001.wav', 450L],
##                25699L: [u'N:/Odd/editorial/sequences/q007.0/audio/q007.0_v001.wav', 513L],
##                25700L: [u'N:/Odd/editorial/sequences/q007.0/audio/q007.0_v001.wav', 550L],
##                25701L: [u'N:/Odd/editorial/sequences/q007.0/audio/q007.0_v001.wav', 706L],
##                25702L: [u'N:/Odd/editorial/sequences/q007.0/audio/q007.0_v001.wav', 750L],
##                25703L: [u'N:/Odd/editorial/sequences/q007.0/audio/q007.0_v001.wav', 794L],
##                25704L: [u'N:/Odd/editorial/sequences/q016.0/audio/q016.0_v001.wav', 0L],
##                25705L: [u'N:/Odd/editorial/sequences/q016.0/audio/q016.0_v001.wav', 167L],
##                25706L: [u'N:/Odd/editorial/sequences/q016.0/audio/q016.0_v001.wav', 262L],
##                25707L: [u'N:/Odd/editorial/sequences/q016.0/audio/q016.0_v001.wav', 296L],
##                25708L: [u'N:/Odd/editorial/sequences/q016.0/audio/q016.0_v001.wav', 350L],
##                25709L: [u'N:/Odd/editorial/sequences/q016.0/audio/q016.0_v001.wav', 413L],
##                25710L: [u'N:/Odd/editorial/sequences/q016.0/audio/q016.0_v001.wav', 470L],
##                25711L: [u'N:/Odd/editorial/sequences/q016.0/audio/q016.0_v001.wav', 613L],
##                25712L: [u'N:/Odd/editorial/sequences/q016.0/audio/q016.0_v001.wav', 655L],
##                25713L: [u'N:/Odd/editorial/sequences/q016.0/audio/q016.0_v001.wav', 728L],
##                25714L: [u'N:/Odd/editorial/sequences/q016.0/audio/q016.0_v001.wav', 867L],
##                25715L: [u'N:/Odd/editorial/sequences/q016.0/audio/q016.0_v001.wav', 944L],
##                25716L: [u'N:/Odd/editorial/sequences/q016.0/audio/q016.0_v001.wav', 1054L],
##                25717L: [u'N:/Odd/editorial/sequences/q016.0/audio/q016.0_v001.wav', 1108L],
##                25718L: [u'N:/Odd/editorial/sequences/q016.0/audio/q016.0_v001.wav', 1188L],
##                25719L: [u'N:/Odd/editorial/sequences/q016.0/audio/q016.0_v001.wav', 1290L],
##                25720L: [u'N:/Odd/editorial/sequences/q016.0/audio/q016.0_v001.wav', 1375L],
##                25721L: [u'N:/Odd/editorial/sequences/q016.0/audio/q016.0_v001.wav', 1392L],
##                25722L: [u'N:/Odd/editorial/sequences/q016.0/audio/q016.0_v001.wav', 1404L],
##                25723L: [u'', 0L],
##                25724L: [u'N:/Odd/editorial/sequences/q003.0/audio/q003.0_v001.wav', 0L],
##                25725L: [u'', 0L],
##                25726L: [u'', 0L],
##                25727L: [u'N:/Odd/editorial/sequences/q004.0/audio/q004.0_v001.wav', 0L],
##                25728L: [u'N:/Odd/editorial/sequences/q004.0/audio/q004.0_v001.wav', 124L],
##                25729L: [u'N:/Odd/editorial/sequences/q004.0/audio/q004.0_v001.wav', 276L],
##                25730L: [u'N:/Odd/editorial/sequences/q004.0/audio/q004.0_v001.wav', 351L],
##                25731L: [u'N:/Odd/editorial/sequences/q004.0/audio/q004.0_v001.wav', 420L],
##                25732L: [u'-1', -1L],
##                25734L: [u'-1', -1L],
##                25735L: [u'-1', -1L],
##                25736L: [u'-1', -1L],
##                25737L: [u'N:/Odd/editorial/sequences/q005.0/audio/q005.0_v001.wav', 0L],
##                25738L: [u'N:/Odd/editorial/sequences/q006.0/audio/q006.0_v001.wav', 0L],
##                25739L: [u'N:/Odd/editorial/sequences/q006.0/audio/q006.0_v001.wav', 174L],
##                25740L: [u'N:/Odd/editorial/sequences/q006.0/audio/q006.0_v001.wav', 242L],
##                25741L: [u'N:/Odd/editorial/sequences/q006.0/audio/q006.0_v001.wav', 393L],
##                25742L: [u'N:/Odd/editorial/sequences/q006.0/audio/q006.0_v001.wav', 493L],
##                25743L: [u'N:/Odd/editorial/sequences/q008.0/audio/q008.0_v001.wav', 0L],
##                25744L: [u'N:/Odd/editorial/sequences/q008.0/audio/q008.0_v001.wav', 61L],
##                25745L: [u'N:/Odd/editorial/sequences/q008.0/audio/q008.0_v001.wav', 162L],
##                25746L: [u'N:/Odd/editorial/sequences/q008.0/audio/q008.0_v001.wav', 193L],
##                25747L: [u'N:/Odd/editorial/sequences/q008.0/audio/q008.0_v001.wav', 277L],
##                25748L: [u'N:/Odd/editorial/sequences/q012.0/audio/q012.0_v001.wav', 0L],
##                25749L: [u'N:/Odd/editorial/sequences/q012.0/audio/q012.0_v001.wav', 45L],
##                25750L: [u'N:/Odd/editorial/sequences/q012.0/audio/q012.0_v001.wav', 133L],
##                25751L: [u'N:/Odd/editorial/sequences/q013.0/audio/q013.0_v001.wav', 0L],
##                25752L: [u'N:/Odd/editorial/sequences/q013.0/audio/q013.0_v001.wav', 90L],
##                25753L: [u'N:/Odd/editorial/sequences/q013.0/audio/q013.0_v001.wav', 237L],
##                25754L: [u'N:/Odd/editorial/sequences/q013.0/audio/q013.0_v001.wav', 474L],
##                25755L: [u'N:/Odd/editorial/sequences/q014.0/audio/q014.0_v001.wav', 0L],
##                25756L: [u'N:/Odd/editorial/sequences/q014.0/audio/q014.0_v001.wav', 140L],
##                25757L: [u'N:/Odd/editorial/sequences/q014.0/audio/q014.0_v001.wav', 328L],
##                25758L: [u'N:/Odd/editorial/sequences/q014.0/audio/q014.0_v001.wav', 370L],
##                25759L: [u'N:/Odd/editorial/sequences/q015.0/audio/q015.0_v001.wav', 0L],
##                25760L: [u'N:/Odd/editorial/sequences/q015.0/audio/q015.0_v001.wav', 99L],
##                25761L: [u'N:/Odd/editorial/sequences/q015.0/audio/q015.0_v001.wav', 222L],
##                25763L: [u'N:/Odd/editorial/sequences/q015.0/audio/q015.0_v001.wav', 368L],
##                25764L: [u'N:/Odd/editorial/sequences/q017.0/audio/q017.0_v001.wav', 0L],
##                25765L: [u'N:/Odd/editorial/sequences/q017.0/audio/q017.0_v001.wav', 142L],
##                25766L: [u'N:/Odd/editorial/sequences/q017.0/audio/q017.0_v001.wav', 369L],
##                25767L: [u'N:/Odd/editorial/sequences/q017.0/audio/q017.0_v001.wav', 436L],
##                25768L: [u'N:/Odd/editorial/sequences/q017.0/audio/q017.0_v001.wav', 579L],
##                25769L: [u'N:/Odd/editorial/sequences/q018.0/audio/q018.0_v001.wav', 0L],
##                25770L: [u'N:/Odd/editorial/sequences/q018.0/audio/q018.0_v001.wav', 88L],
##                25771L: [u'N:/Odd/editorial/sequences/q018.0/audio/q018.0_v001.wav', 168L],
##                25772L: [u'N:/Odd/editorial/sequences/q018.0/audio/q018.0_v001.wav', 229L],
##                25773L: [u'', 0L],
##                25774L: [u'', 0L],
##                25775L: [u'', 0L],
##                25776L: [u'N:/Odd/editorial/sequences/q001.0/audio/q001.0_s004.0_v001.wav',
##                         0L],
##                25781L: [u'N:/Odd/editorial/sequences/q009.0/audio/q009.0_v001.wav', 0L],
##                25784L: [u'N:/Odd/editorial/sequences/q009.0/audio/q009.0_v001.wav', 282L],
##                25785L: [u'N:/Odd/editorial/sequences/q009.0/audio/q009.0_v001.wav', 352L],
##                25786L: [u'N:/Odd/editorial/sequences/q009.0/audio/q009.0_v001.wav', 394L],
##                25787L: [u'N:/Odd/editorial/sequences/q009.0/audio/q009.0_v001.wav', 426L],
##                25788L: [u'N:/Odd/editorial/sequences/q009.0/audio/q009.0_v001.wav', 563L],
##                25789L: [u'N:/Odd/editorial/sequences/q009.0/audio/q009.0_v001.wav', 654L],
##                25790L: [u'N:/Odd/editorial/sequences/q009.0/audio/q009.0_v001.wav', 748L],
##                25791L: [u'N:/Odd/editorial/sequences/q009.0/audio/q009.0_v001.wav', 832L],
##                25792L: [u'N:/Odd/editorial/sequences/q009.0/audio/q009.0_v001.wav', 951L],
##                25793L: [u'N:/Odd/editorial/sequences/q009.0/audio/q009.0_v001.wav', 1020L],
##                25794L: [u'N:/Odd/editorial/sequences/q009.0/audio/q009.0_v001.wav', 1111L],
##                25797L: [u'N:/Odd/editorial/sequences/q009.0/audio/q009.0_v001.wav', 1395L],
##                25798L: [u'N:/Odd/editorial/sequences/q009.0/audio/q009.0_v001.wav', 1465L],
##                25800L: [u'N:/Odd/editorial/sequences/q009.0/audio/q009.0_v001.wav', 1574L],
##                25801L: [u'N:/Odd/editorial/sequences/q009.0/audio/q009.0_v001.wav', 1698L],
##                25802L: [u'N:/Odd/editorial/sequences/q009.0/audio/q009.0_v001.wav', 1778L],
##                25803L: [u'N:/Odd/editorial/sequences/q009.0/audio/q009.0_v001.wav', 1823L],
##                25804L: [u'N:/Odd/editorial/sequences/q009.0/audio/q009.0_v001.wav', 1880L],
##                25805L: [u'N:/Odd/editorial/sequences/q009.0/audio/q009.0_v001.wav', 1955L],
##                25806L: [u'N:/Odd/editorial/sequences/q009.0/audio/q009.0_v001.wav', 1991L],
##                25807L: [u'N:/Odd/editorial/sequences/q009.0/audio/q009.0_v001.wav', 2050L],
##                25808L: [u'N:/Odd/editorial/sequences/q010.0/audio/q010.0_v001.wav', 0L],
##                25809L: [u'N:/Odd/editorial/sequences/q010.0/audio/q010.0_v001.wav', 57L],
##                25811L: [u'N:/Odd/editorial/sequences/q010.0/audio/q010.0_v001.wav', 198L],
##                25812L: [u'N:/Odd/editorial/sequences/q010.0/audio/q010.0_v001.wav', 215L],
##                25813L: [u'N:/Odd/editorial/sequences/q010.0/audio/q010.0_v001.wav', 240L],
##                25814L: [u'N:/Odd/editorial/sequences/q010.0/audio/q010.0_v001.wav', 259L],
##                25815L: [u'N:/Odd/editorial/sequences/q010.0/audio/q010.0_v001.wav', 336L],
##                25816L: [u'N:/Odd/editorial/sequences/q010.0/audio/q010.0_v001.wav', 453L],
##                25817L: [u'N:/Odd/editorial/sequences/q010.0/audio/q010.0_v001.wav', 527L],
##                25818L: [u'N:/Odd/editorial/sequences/q010.0/audio/q010.0_v001.wav', 635L],
##                25819L: [u'N:/Odd/editorial/sequences/q010.0/audio/q010.0_v001.wav', 731L],
##                25820L: [u'N:/Odd/editorial/sequences/q010.0/audio/q010.0_v001.wav', 774L],
##                25821L: [u'N:/Odd/editorial/sequences/q011.0/audio/q011.0_v001.wav', 0L],
##                25822L: [u'N:/Odd/editorial/sequences/q011.0/audio/q011.0_v001.wav', 58L],
##                25823L: [u'N:/Odd/editorial/sequences/q011.0/audio/q011.0_v001.wav', 378L],
##                25824L: [u'N:/Odd/editorial/sequences/q011.0/audio/q011.0_v001.wav', 462L],
##                25825L: [u'N:/Odd/editorial/sequences/q011.0/audio/q011.0_v001.wav', 515L],
##                25826L: [u'N:/Odd/editorial/sequences/q011.0/audio/q011.0_v001.wav', 569L],
##                25827L: [u'N:/Odd/editorial/sequences/q011.0/audio/q011.0_v001.wav', 599L],
##                25828L: [u'N:/Odd/editorial/sequences/q011.0/audio/q011.0_v001.wav', 631L],
##                25829L: [u'N:/Odd/editorial/sequences/q011.0/audio/q011.0_v001.wav', 675L],
##                25830L: [u'N:/Odd/editorial/sequences/q011.0/audio/q011.0_v001.wav', 716L],
##                25837L: [u'-1', -1L],
##                25838L: [u'N:/Odd/editorial/sequences/q013.0/audio/q013.0_v001.wav', 306L],
##                25839L: [u'N:/Odd/editorial/sequences/q013.0/audio/q013.0_v001.wav', 377L],
##                25857L: [u'-1', -1L],
##                25858L: [u'N:/Odd/editorial/sequences/q015.0/audio/q015.0_v001.wav', 292L],
##                25905L: [u'', 0L],
##                25906L: [u'N:/Odd/editorial/sequences/q001.0/audio/q001.0_s002.5_v001.wav',
##                         0L]}


##SATAN = m.Shot.find(m.Shot.projectname=='odd')
##FUCK = {'audio':{}, 'offset': {}, 'orphans':[]}
##for s in SATAN:
##	if s.seqname=='q009.0':
##		continue
##	if s.id not in FAENFAENFAEN:
##		FUCK['orphans'].append(s)
##	else:
##		oldaudio, oldoffset = FAENFAENFAEN[s.id]
##		if s.audio.replace('\\','/') != oldaudio.replace('\\','/')\
##		   and oldaudio not in ('',None,'-1'):
##			FUCK['audio'][s.code] = ( oldaudio, '>', s.audio)
##		if s.audio_offset != oldoffset\
##		   and oldoffset != -1:
##			FUCK['offset'][s.code] = (oldoffset, '>', s.audio_offset)
##FUCK

##
##if __name__=='__main__':
##	apply_audio([25781, 25784, 25785, 25786, 25787, 25788, 25789, 25790, 25791, 25792, 25793, 25794, 26011, 26012, 25797, 25798, 26013, 25800, 25801, 25802, 25803, 25804, 25805, 25806, 25807],
##	            r"N:/Odd/editorial/sequences/q009.0/audio/shots/%s_v003.wav")
##
##	##if __name__=='__main__':
##	##	from qshot.sql.model import Sequence, sqh
	##	seqs = Sequence.query(joinedload=['shots'], order_by=[Sequence.code])\
	##	                .filter(Sequence.projectname=='odd')
	##	sqh.print_query(seqs)
	##	for seq in seqs:
	##		audio_offset = 0
	##		shots = sorted(seq.shots, key=lambda s: s.code)
	##		for shot in shots:
	##			shot.audio = r'N:\Odd\editorial\sequences\{seq.code}\audio\{seq.code}_v001.wav'.format(seq=seq)
	##			print shot, audio_offset
	##			shot.audio_offset = audio_offset
	##			audio_offset += shot.cut_duration
	##	Sequence.commit()


