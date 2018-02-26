# -*- coding: utf-8-*-

import time
from qshot.sql.model import DeclarativeBase, TABLES, Asset, Shot, Task, User

from qshot.loggers import register_logger
__debug = register_logger('qshot.sql.save').debug

##def set_value(entity_type, entity_id, key, value):
##	tm = time.time()
##	__debug('set_value: %s(%s).%s = %s' % (entity_type, entity_id, key, value))
##	if entity_type=='Version' and key=='errors':
##		key = '_errors' # fuckit
##
##	import qshot.sql.model as model
##	cls = model.TABLES[entity_type]
##	#prinxt 'SELECT id, code, %s FROM `%s` WHERE id=%s' % (key, entity_type, entity_id)
##	entity = cls.find_one(cls.id==entity_id)
##	setattr(entity, key, value)
##	entity.commit()
##	data = entity.extract()
##	print 'Save (%s sec) %s(%s).%s = %s' % (round(time.time()-tm, 3),
##	                                        entity_type, entity_id, key, value)
##	return data

def set_multi_value(entity_type, ids, key, value, append=False, separator=''):
	"""Sets given value on matching entity/entities. ``ids`` can be a single int,
	in which case only a single record is updated, or a list of entities to update.

	If column type is string and ``append`` is True, given value is added to each record's valueSets given ``value`` on ``column`` on table of ``entity_type`` matching ``id``
	given ``value`` on ``entity_type``'s table *same* value on several records at once.
	If ``append`` adds to string or adds entities etc"""
	__debug('set_multi_value: %s(%s).%s = %s' % (entity_type, ids, key, value))
	if entity_type=='Version' and key=='errors':
		key = '_errors' # fuckit

	import qshot.sql.model as model
	cls = model.TABLES[entity_type]
	#prinxt 'SELECT id, code, %s FROM `%s` WHERE id=%s' % (key, entity_type, entity_id)
	records = cls.find(cls.id.in_(ids))
	for rec in records:
		setattr(rec, key, value)
	cls.commit()
	return [r.extract() for r in records]
