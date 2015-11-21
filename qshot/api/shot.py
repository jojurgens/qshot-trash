import time
import qshot
import qshot.config as CONFIG
import qshot.configg.gui as CONFIG2
import _all as api
import qshot.sql.model as m
from sqlalchemy.sql.expression import _BinaryExpression
import qshot.sql.helpers as sqh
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
	return api.find('Shot', *args, **kwargs)


def create(code        = '',
           project = None,
           sequence = None,
           assert_unique = True,
           commit = True,
           **kwargs):

	args = kwargs.copy()
	args['code'] = code

	if not code:
		raise ValueError('Code field is empty')
	project = api.resolve_entity('Project', project)
	sequence = api.resolve_entity('Sequence', sequence, project)
	args['project'] = project
	args['sequence'] = sequence

	if assert_unique:
		if not project or project.id is None:
			# project must be comitted in order to check uniqueness. Probably stupid
			raise Exception('Cannot check uniqueness of asset name when no project '
			                'specified, or project hasn\'t been comitted yet')
		assets_w_same_code = api.db.execute(
		    "SELECT id, code from Shot where code='%s' and project_id=%s" % (code, project.id))
		if assets_w_same_code:
			raise api.UniqueNameError("A Shot named '%s' already exists in project '%s'"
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

def linked_tasks(shots): # not in use yet
	"""Given a list of shots, fetches tasks for each shot and adds them to
	``shot.tasks`` on each shot. Returns  a ``TaskList`` of all matching tasks found."""
	import qshot.reader2 as read
	from entitylist import TaskList

	tasks_by_shot = read._fetch_linked_tasks('Shot', self, inject=False)
	TM = time.time()
	tm = time.time()
	tasks = []
	for fiskefett in tasks_by_shot.values():
		tasks.extend(fiskefett)

	tm = time.time()
	all_tasks = TaskList()._inject_data(tasks)
	print '    fetch_tasks A inject: %s sec' % (round(time.time()-tm, 3))
	tm = time.time()

	# merge tasks and shots so that tasks have a shot entry and shots have a task list
	_base.merge_parents_children(self, 'tasks',
                            all_tasks, 'shot', 'shot_id')
	print '    fetch_tasks B merge: %s sec' % (round(time.time()-tm, 3))
	tm = time.time()

	# map the 'tasks' entries on each shot to TaskList
	for x in self:
		tasks = x.tasks
		x.tasks = TaskList()
		if tasks:
			x.tasks._inject_data(tasks, make_nice=False)
		if 'qshot-dev' in tasks:
			x.TASKS = dict((t.step, t) for t in x.tasks) # just to make life easy
	print '    fetch_tasks C cast: %s sec' % round(time.time()-tm, 3)
	print 'fetch %i tasks: %s sec total' % (len(all_tasks), round(time.time()-TM, 3))
	return all_tasks

def linked_versions(shots): # not in use yet
	versions = api.find('Version',
	                    ['shot_id', 'is', [s['id'] for s in self.shit]])
	versions_by_shot = {}
	for v in versions.shit:
		versions_by_shot.setdefault(v['shot_id'], [])
		versions_by_shot[v['shot_id']].append(v)
	for s in self.shit:
		s['versions'] = versions_by_shot.get(s['id'], [])


def linked_master_versions(shots, step='date',
                           columns = None,
                           inject = True,
                           inject_thumbnail = None,
                           caller = ''): # not in use yet
	"""Fetches the latest version for each shot and adds it shot shot.version_latest."""

	caller += 'ShotQueryResult.fetch_master_versions > '
	import qshot.reader_new as read
	return read.add_master_version_to_shot(self.raw, step, inject,
	                                       inject_thumbnail, columns, caller)


##class ShotQueryResult(api_find.QueryResult2):
##	def __init__(self, *args, **kwargs):
##		super(ShotQueryResult, self).__init__(*args, **kwargs)
##
##	def fetch_versions(self):
##		versions = api.find('Version',
##		                         ['shot_id', 'is', [s['id'] for s in self.shit]])
##		versions_by_shot = {}
##		for v in versions.shit:
##			versions_by_shot.setdefault(v['shot_id'], [])
##			versions_by_shot[v['shot_id']].append(v)
##		for s in self.shit:
##			s['versions'] = versions_by_shot.get(s['id'], [])
##
##	def fetch_master_versions(self, step='date',
##	                          columns = None,
##	                          inject = True,
##	                          inject_thumbnail = None,
##	                          caller = ''):
##		caller += 'ShotQueryResult.fetch_master_versions > '
##		import qshot.reader_new as read
##		return read.add_master_version_to_shot(self.raw, step, inject,
##		                                       inject_thumbnail, columns, caller)





def apply_audio(shots, audiopath):
	raise NotImplementedError('audio')
	shots = api.resolve('Shot', shots)
	for s in shots:
		s.audio = audiopath
		s.audio_offset = s.edit_in




def _merge_shots(shots, code, version):
	from qshot.sql.schema import SCHEMA
	import itertools
	shots = api.resolve('Shot', shots)
	version = api.resolve('Version', version)
	first, last = shots[0], shots[-1]

	#version = sorted(shots[inherit_version_index].versions, key=lambda x: x.mewest)

	new_shot = m.Shot(code,
	                  project   = first.project,
	                  sequence  = first.sequence,
	                  cut_in    = first.cut_in,
	                  cut_out   = last.cut_out,
	                  edit_in   = first.edit_in,
	                  edit_out  = last.edit_out,
	                  cut_order = first.cut_order,
	                  _thumbnail = version._thumbnail)
	assets = []
	for s in shots:
		assets.extend(s.assets)
	#assets = list(itertools.chain([list(x.assets) for x in shots]))
	new_shot.assets = list(set(assets))

	new_version = m.Version(code + version.code[13:],
	                        name = version.name,
	                        shot = new_shot,
	                        project = new_shot.project,
	                        sequence = new_shot.sequence,
	                        source_in = new_shot.cut_in,
	                        source_out = new_shot.cut_out,
	                        _thumbnail = version._thumbnail)
	version_exclude = ['_thumbnail', 'code','created_at', 'created_by_id',
	                   'created_by_str', 'project_id', 'projectname', 'retired',
	                   'sequence_id', 'shot_id', 'shotname', 'source_in', 'source_out',
	                   'seqname', 'take_id', 'updated_at', 'updated_by_id', 'updated_by_str']

	for k in ['_errors', '_filetypes', '_id_passes', '_metadata', '_render_passes',
	          'age_difference', 'audio', 'audio_offset', 'comment', 'current', 'days',
	          'equal_length', 'layer', 'length', 'master', 'missing_frameranges',
	          'movie_path', 'name', 'newest', 'oldest', 'overshoot', 'path_base',
	          'path_root', 'rotate', 'size', 'status', 'step', ]:
		if k not in version_exclude:
			setattr(new_version, k, getattr(version, k))

	new_shot.add_to_session()
	new_shot.commit()

if __name__=='__main__':
	merge_shots([25036, 25037, 25038], 'q009.7_s074.5', 39210)



##if __name__=='__main__':
##	from qshot.sql.model import Sequence, sqh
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


if __name__=='__main__':

	shots = api.find('Shot', projectname='solan2')
	shots.fetch_versions()
	shots.expire()
	shots
