"""
Delete records that have been accidentally created in prpduction database (oops!)
"""
import os
os.environ['MYSQL_UNITTEST'] = 'True'

import qshot
from qshot.sql.schema import SCHEMA
from qshot.sql.model import Project, EntityBase, Task, User, Asset, Sequence, Shot, or_




DRY_RUN = False
PRINT = True
DEATH = {}
def print_(*x):
	if PRINT:
		print(*x)

def unlink_all(record:EntityBase):
	if record.__tablename__=='Task':
		task: Task = record
		if task.taskgroup:
			unlink_all(task.taskgroup)
		for tw in task.taskwork:
			unlink_all(tw)

	relationships = record.columns(columns=False)
	for colname, relationship_property in relationships.items():
		value = getattr(record, colname)
		if value:
			schema = SCHEMA[record.__tablename__][colname]
			print_('        %s.%s (%s): %s' % (
				record.__tablename__, colname, schema['relationship_type'], value
			))
			if not DRY_RUN:
				if schema['relationship_type'] in ('m2m', 'o2m'):
					setattr(record, colname, [])
				else:
					setattr(record, colname, None)
			record.commit()
	DEATH.setdefault(record.__tablename__, []).append(record)

def unlink_tasks(tasks):
	for t in tasks:
		if t.taskgroup:
			unlink_all(t.taskgroup)
		for tw in t.taskwork:
			unlink_all(tw)
		print_('    ',t)
		unlink_all(t)

if __name__=='__main__':
	projects = Project.find(
		or_(
			Project.code.like('unittest%'),
			Project.code.like('z-DELETE-%'),
			Project.code.like('publish_shots-%'),
			Project.code.in_(['MyMovie', 'MegaCommercial'])
		),
		include_retired=True,
	)
	for p in projects:
		print('*'*100)
		for a in p.assets:
			print_('  ',a)
			for t in a.tasks:
				print_('    ',t)
				unlink_all(t)
			unlink_all(a)
		for s in p.shots:
			print_('  ',s)
			for t in s.tasks:
				print_('    ',t)
				unlink_all(t)
			unlink_all(s)
		for q in p.sequences:
			print_('  ',q)
			for t in q.tasks:
				print_('    ',t)
				unlink_all(t)
		unlink_all(p)

	for typ, records in DEATH.items():
		for rec in records:
			rec.retired=1
		print(
			'SELECT * FROM %s WHERE id IN (%s);' % (
				typ, ', '.join(map(str, [rec.id for rec in records])))
		)

	for typ, records in DEATH.items():
		if not DRY_RUN:
			for rec in records:
				rec.session.delete(rec)
				rec.commit()
		qshot._BREAKPOINT

		##users = User.find(User.code.in_(['ollie.johnston', 'frank.thomas']), include_retired=True)

