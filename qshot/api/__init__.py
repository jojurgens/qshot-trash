"""
	A ``condition`` is a ``condition_group`` dict, containing
	an ``operator`` and a ``condition_list``: ::

	    {'operator': 'and',
		'conditions': [['status', 'is', ['rdy']],
	                   ['usernames', 'is', [u'Jo']]]}

	A ``condition_list`` can contain other ``condition_group`` entries,
	or individual ``condition_expression`` lists:

	"""



import qshot.loggers as _loggers
_logger = _loggers.register_logger(_loggers.get_logname(__file__))
_LOG = _logger.debug

def find_by_id(entity_type, ids=None, joinedload=None, extract=False):
	_LOG('%s, %s, %s' % (entity_type, ids, extract))
	return _equals_or_in(entity_type, 'id', ids, joinedload, extract)

##	table = m.TABLES[entity_type]
##	if isinstance(ids, (int,long)):
##		records = table.find(table.id==ids)
##	elif len(ids)==1:
##		records = table.find(table.id==ids[0])
##	else:
##		records = table.find(table.id.in_(ids))
##
##	if extract:
##		return [r.extract() for r in records]
##	return records

def _equals_or_in(entity_type, key, value, joinedload, extract):
	import qshot.sql.model as m
	table = m.TABLES[entity_type]
	attr = getattr(table, key)

	if isinstance(value, (int,long)):
		records = table.find(attr==value, joinedload=joinedload)
	elif len(value)==1:
		records = table.find(attr==value[0], joinedload=joinedload)
	else:
		records = table.find(attr.in_(value), joinedload=joinedload)

	if extract:
		return [r.extract() for r in records]
	return records


##def find_tasks(**kwargs):
##	import qshot.api.task
##	return qshot.api.task.find(**kwargs)
##
##
##def find(entity_type, **kwargs):
##	if entity_type=='Task':
##		return find_tasks(**kwargs)

