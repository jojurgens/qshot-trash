class QuerySet:
	##	rows = q.all()
	##	if not columns:
	##		result = [e.extract() for e in rows]
	##	else:
	##		result = []
	##		for r in rows:
	##			row_data = {}
	##			for i, f in enumerate(columns):
	##				key = '%s.%s' % (f.parententity.mapped_table.key, f.key)
	##				row_data[key] = r[i]
	##			result.append(row_data)

	##	result = {
	##		    'size_total': len(result),
	##		    'size_result': len(result),
	##		    'rows': rows,
	##		    'result': result,
	##		    'limit': None,
	##	        'query': q
	##		    }
	##	return result




##prinxt 'previous week',get_week(-1)
##prinxt 'this week', get_week()
##prinxt 'next week', get_week(1)



##prinxt '-1', get_days_in_month(offset=-1)
##prinxt ' 0', get_days_in_month()
##prinxt ' 1', get_days_in_month(offset=1)
##prinxt ' 1', get_days_in_month(offset=2)
##prinxt ' 1', get_days_in_month(offset=3)
##prinxt ' 1', get_days_in_month(offset=4)



##def find_shots_by_task(shot_query, task_filters):
##	import qshot.sql._find.find_tasks as f
##	reload(f)
##	return f.find_shots_by_task(shot_query, task_filters)


##if __name__=='__main__':
##	from qshot.sql.model import Task, Note
##	TASKS = find_tasks({'operator': 'and',
##	                    'conditions': [
##	                        ['projectname', 'is', [u'big_buck_bunny']],
##	                        ['status', 'is', [u'rev']],
##	                        ['step', 'is', [u'anim']]]},
##	                   #columns=[m.Task.id, m.func.count(m.Note.id)],
##	                   group_by = Task.id
##	                   )
##
##	def find_notes_by_linked_entity(entity_type, linked_ids, extract=False):
##		#LOG('')
##		if entity_type=='Note':
##			return
##		table = m.TABLES[entity_type]
##
##		if isinstance(linked_ids, (int,long)):
##			joinedquery = Note.query().join(table.notes)\
##			    .filter(table.id==linked_id)
##		else:
##			joinedquery = Note.query().join(table.notes)\
##			    .filter(table.id.in_(linked_ids))
##		#sqh.print_query(joinedquery)
##
##		result = joinedquery.all()
##		if extract:
##			result = [x.extract() for x in result]
##		return result
##
##	linked_notes = find_notes_by_linked_entity('Task', [t.id for t in TASKS.result()])
##	linked_notes


