import datetime
from qshot.qsix import unicode
from qshot.sql import session
from sqlalchemy.sql import text
import sqlalchemy.engine.base
import qshot.thumbnail
from .. import config
from .. import datatypes

QUERY = """
SELECT
    IF ( LENGTH(TaskGroup.category) > 0,
	     TaskGroup.category,
		 TaskGroupDefault.category_label )
		 AS "taskgroup.category",
	IF ( LENGTH(TaskGroup.label) > 0,
	     TaskGroup.label,
		 TaskGroupDefault.label )
		 AS "taskgroup.label",

	TaskGroupDefault.number AS "taskgroup.number",
	TaskGroup.id            AS "taskgroup.id",
	TaskGroup.start_date    AS "taskgroup.start_date",
	TaskGroup.end_date      AS "taskgroup.end_date",
	TaskGroup.ended         AS "taskgroup.ended",

	TaskWork.created_by_str,
	TaskWork.taskgroup_id,
	TaskWork.id,
	TaskWork.`code`,
	TaskWork.`name`,
	TaskWork.`date`,
	TaskWork.username,
	TaskWork.step,
	TaskWork.hours,
	TaskWork.comment,
	TaskWork._metadata,

	Project.id         AS "project.id",
	Project.`code`     AS "project.code",
	Project.`name`     AS "project.name",
	Project.tb         AS "project.tb",
	Project.fm         AS "project.fm",
	Project.start_date AS "project.start_date",
	Project.due_date   AS "project.due_date",

	`User`.id          AS "user.id",
	`User`.tb          AS "user.tb",
	`User`.shortname   AS "user.shortname",

	Task.id            AS "task.id",
	Task._thumbnail    AS "task.thumbnail",
	Task.`code`        AS "task.code",
	Task.step          AS "task.step",
	Task.retired       AS "task.retired",
	Task.`status`      AS "task.status",
	Task.bid_days      AS "task.bid_days",
	Task.days_adjust   AS "task.days_adjust",
	Task.worked        AS "task.worked",
	Task.remaining     AS "task.remaining",
	Task.link_type     AS "task.link_type",

	Sequence.id        AS "sequence.id",
	Sequence.`code`    AS "sequence.code",

	Asset.id           AS "asset.id",
	Asset.`code`       AS "asset.code",
	Asset.type         AS "asset.type"

FROM `TaskWork`
	LEFT OUTER JOIN Project          ON Taskwork.project_id = Project.id
	LEFT OUTER JOIN `User`           ON Taskwork.user_id    = `User`.id
	LEFT OUTER JOIN Task             ON Taskwork.task_id    = Task.id
	LEFT OUTER JOIN Sequence         ON Task.sequence_id    = Sequence.id
	LEFT OUTER JOIN Asset            ON Task.asset_id       = Asset.id
	LEFT OUTER JOIN TaskGroup        ON TaskWork.taskgroup_id = TaskGroup.id
	LEFT OUTER JOIN TaskGroupDefault ON TaskGroup.taskgroupdefault_id = TaskGroupDefault.id
WHERE
	TaskWork.retired = FALSE
	AND Task.retired = FALSE
	AND TaskWork.`date` >= :start_date
	AND TaskWork.`date` <= :end_date
	AND `User`.id = :user_id
GROUP BY taskwork.id
ORDER BY TaskWork.`code` DESC

""".strip()


def execute(
	query = QUERY, # type: str
	params=None,
	engine=None, # type: sqlalchemy.engine.base.Engine
	connection=None, # type: sqlalchemy.engine.base.Connection
	as_dict=False,
	close=True,
	**params_as_kwargs
):
	"""Much simplified query executer with less magic"""

	if not connection:
		if not engine:
			engine = session.get_engine()
		connection = engine.connect() # type: sqlalchemy.engine.base.Connection

	if params_as_kwargs:
		if params:
			raise ArithmeticError('bobpnbiososos')
		else:
			params = params_as_kwargs

	querystr = text(query)
	resultset = connection.execute(querystr, params)

	if as_dict:
		result = resultset.mappings().all()
	else:
		result = resultset.fetchall()
	if close:
		connection.close()

	response = list(map(MegaQueryRow, result)) # type: list[MegaQueryRow]

	if response:
		printable_query = \
			QUERY.replace(':start_date', "'%s'" % params['start_date'])\
				 .replace(':end_date', "'%s'" % params['end_date'])\
				 .replace(':user_id', "'%s'" % params['user_id'])
		for row in response:
			row._QUERY = datatypes.SqlQueryString(printable_query)

		if config.PRINT_SQL_QUERIES:
			print('-' * 100)
			print('/* mega_shitball_query.execute() */')
			#print('SELECT ... FROM ... WHERE%s\n' % printable_query.split('WHERE')[-1])
			print(printable_query)
			try:
				print('\n'.join(map(unicode, response)))
			except UnicodeEncodeError:
				print('FOUND %i SHiTHEADS' % len(response))
			print('-' * 100)
	return response

from qshot import sdict

class MegaQueryRow(sdict):
	def __init__(self, data):
		self._db_row = data
		data = dict(data)
		if data['task.thumbnail']:
			data['task.thumbnail'] = \
				qshot.thumbnail.extract_thumbnail(data['task.thumbnail'])

		# Using butt ugly column names here, yo make it easier to locate usages
		self.qqq_asset = {}
		self.qqq_project = {}
		self.qqq_sequence = {}
		self.qqq_task = {}
		self.qqq_taskgroup = {}
		self.qqq_taskwork = {}
		self.qqq_user = {}

		for k, v in data.items():
			if '.' in k:
				k1, k2 = k.split('.')
				self['qqq_' + k1][k2] = v
				self['qqq_' + k1]['entity_type'] = k1.capitalize()
			else:
				#self[k] = v
				self.qqq_taskwork[k] = v

		if not data['task.link_type'] or data['task.link_type'].lower()=='qore':
			if data['taskgroup.category'].lower() \
			   in ('administrasjon', 'administrasjon', 'it'):
				self.qq_data_type = 'Studio Activities'
			else:
				self.qq_data_type = 'Project Activities'
		else:
			self.qq_data_type = '%s Tasks' %  data['task.link_type'].capitalize()

		self.code = '%s/%s/%s/%s' % (
			data['project.name'] or data['project.code'] or 'zzzZZZzzz',
			data['task.code'] or 'zzzZZZzzz',
			data['taskgroup.category'] or 'zzzZZZzzz',
			data['taskgroup.label'] or 'zzzZZZzzz'
		)

		self.qq_taskgroup_category = data['taskgroup.category'] or '' # type: str
		self.qq_taskgroup_label    = data['taskgroup.label'] or '' # type: str
		self.qq_created_by_str     = data['created_by_str'] # type: str
		self.qq_id                 = data['id'] # type: int
		self.qq_name               = data['name'] or '' # type: str
		self.qq_date               = data['date'] # type: datetime.datetime
		self.step                  = data['step'] or '' # type: str
		self.qq_hours              = data['hours'] or 0.0 # type.float
		self.qq_comment            = data['comment'] or '' # type: str
		self.projectname           = data['project.code'] # type: str
		self.qq_project_code       = data['project.code'] # type: str
		self.qq_project_name       = data['project.name'] # type: str
		self.qq_task_id            = data['task.id'] # type: int
		self.status                = data['task.status'] # type: str
		self.qq_task_retired       = data['task.retired'] # type: bool
##		self.qq_taskgroup_number   = data['taskgroup.number']
##		self.qq_taskgroup_start_date=data['taskgroup.start_date']
##		self.qq_taskgroup_end_date = data['taskgroup.end_date']
##		self.qq_taskgroup_end_date = data['taskgroup.end_date']
##		self.qq_taskgroup_id       = data['taskgroup_id']
##		self.qq_username           = data['username']
##		self.qq_step               = data['step']
##		self.qq__metadata          = data['_metadata']
##		self.qq_project_id         = data['project.id']
##		self.qq_project_tb         = data['project.tb']
##		self.qq_project_fm         = data['project.fm']
##		self.qq_project_start_date = data['project.start_date']
##		self.qq_project_due_date   = data['project.due_date']
##		self.qq_user_id            = data['user.id']
##		self.qq_user_tb            = data['user.tb']
##		self.qq_user_shortname     = data['user.shortname']
##		self.qq_task_status        = data['task.status']
##		self.qq_task_thumbnail     = data['task.thumbnail']
##		self.qq_task_code          = data['task.code']
##		self.qq_task_step          = data['task.step']
##		self.qq_task_status        = data['task.status']
##		self.qq_task_bid_days      = data['task.bid_days']
##		self.qq_task_days_adjust   = data['task.days_adjust']
##		self.qq_task_worked        = data['task.worked']
##		self.qq_task_remaining     = data['task.remaining']
##		self.qq_task_link_type     = data['task.link_type']
##		self.qq_sequence_id        = data['sequence.id']
##		self.qq_sequence_code      = data['sequence.code']
##		self.qq_asset_id           = data['asset.id']
##		self.qq_asset_code         = data['asset.code']
##		self.qq_asset_type         = data['asset.type']
		self._name = (
			u'{qq_project_code} - {qq_taskgroup_category}'
			u' / {qq_taskgroup_label} / {task}'
			u' ({qqq_user[shortname]}, {qq_date}, {qq_hours} hrs)'
			.format(task = self.qqq_task['code'] or 'NO TASK',
					**self.__dict__))

	def copy(self):
		return self.__class__(self._db_row)

	def __repr__(self):
		return ("<%s '%s' at %s>" % (self.__class__.__name__,
									 self._name.encode(errors='xmlcharrefreplace'),
									 hex(id(self))))

	def getattr(self):
		raise ArithmeticError('No way, Jose!')


if __name__=='__main__':
	res = execute(QUERY,
				  as_dict = True,
				  start_date = '2023-02-01',
				  end_date = '2023-02-05',
				  username = 'frode'
				  )
	for balle in res:
		print(balle)


