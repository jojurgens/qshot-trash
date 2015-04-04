import time
import qshot
import qshot.config as CONFIG
import qshot.configg.gui as CONFIG2
import qshot.api._base as base
import qshot.sql.model as m
from sqlalchemy.sql.expression import _BinaryExpression
import qshot.sql.helpers as sqh
import qshot.api.query as api_query
import qshot.api.find as api_find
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
	return api_find.fancyfind('Shot', *args, **kwargs)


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


class ShotQueryResult(api_find.QueryResult2):
	def __init__(self, *args, **kwargs):
		super(ShotQueryResult, self).__init__(*args, **kwargs)

##	def fetch_master_versions(self, step, all_columns = True,
##	                          inject=True, inject_thumbnail=None):
##		import qshot.reader_new as rd
##		versions = rd.add_master_version_to_shot(self.raw, step,
##		                                         all_columns = all_columns,
##		                                         inject = inject,
##		                                         inject_thumbnail = inject_thumbnail,
##		                                         caller = 'ShotQueryResult.fetch_master_versions')
##		return versions

	def fetch_versions(self):
		versions = api_find.find('Version',
		                         ['shot_id', 'is', [s['id'] for s in self.shit]])
		versions_by_shot = {}
		for v in versions.shit:
			versions_by_shot.setdefault(v['shot_id'], [])
			versions_by_shot[v['shot_id']].append(v)
		for s in self.shit:
			s['versions'] = versions_by_shot.get(s['id'], [])

	def fetch_master_versions(self, step='date',
	                          columns = None,
	                          inject = True,
	                          inject_thumbnail = None,
	                          caller = ''):
		caller += 'ShotQueryResult.fetch_master_versions > '
		import qshot.reader_new as read
		reload(read)
##		if columns is None:
##			columns = True
##		elif columns not in (1,0,True,False):
##			raise qshot.ArgumentError('column fanciness not implemented')

		return read.add_master_version_to_shot(self.raw, step, inject,
		                                       inject_thumbnail, columns, caller)



if __name__=='__main__':
	shots = api_find.fancyfind('Shot', projectname='solan2')
	shots.fetch_versions()
	shots.expire()
	shots
