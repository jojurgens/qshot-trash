"""
from qshot.sql.model import TidsBiffen
for e in self._entities:
	tb_args = dict(
		code='Change Activity on TaskWork %s' % e['id'],
		column='taskgroup_id',
		value=value.get('id'),
		taskwork_id=e['id'],
		user_id=e['user_id'],
	)
	tbrecord = TidsBiffen(**tb_args)
	tbrecord.add_to_session(commit=True)

elif action=='force_tidsbanken_sync':
	day = kwargs['day']
	from qshot.sql.model import TidsBiffen
	tb = TidsBiffen(
			code = u'{pname}/{code}/{uname}/{date}/FORCE'.format(
			pname = day.__dict__.get('tw_project_code') or '<unknown project>',
			code = day.tw_code,
			uname = self.context.user['shortname'] or '<unknown user>',
			date=kwargs['day'].tw_date,
		),
		column = 'FORCE SYNC',
		value = "FORCE SYNC",
		taskwork_id = day.tw_id,
		user_id = self.context.user['id'],
	)
	tb.add_to_session(commit=True)
"""
from qshot.sql.model import TidsBiffen, TaskWork
works = (
	TaskWork.query()
	.filter(TaskWork.date >= '2024-03-10')
	.group_by(TaskWork.user_id, TaskWork.date)
	.all()
)
syncbiffer = [
	x[0] for x in (
		TidsBiffen.query(TidsBiffen.code)
		.filter(TidsBiffen.code.like('%Force sync on%'))
		.all()
	)
]
for i, work in enumerate(works):
	code = u'Force sync on {user}/{date}'.format(user=work.user.shortname, date=work.date)
	if code in syncbiffer:
		continue

	tb_args = dict(
		code=code,
		column='hours',
		value=123,
		taskwork_id=work.id,
		user_id=work.user_id,
	)
	tbrecord = TidsBiffen(**tb_args)
	tbrecord.add_to_session(commit=True)
	print(tb_args['code'])
	if i % 10 == 0 and i!=0:
		TidsBiffen.commit()
	if i % 100 == 0 and i!=0:
		TidsBiffen.commit()

