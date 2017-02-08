def eventlog_restore(event_ids):
	from qshot.sql.helpers import execute
	import qshot.api._base as base

	id_str = ','.join(map(str, event_ids))
	events = execute('SELECT * FROM EventLog WHERE id IN (%s)' % id_str)
	events_by_type = {}
	for event in events:
		events_by_type.setdefault(event['entity_type'],{}).setdefault(event['entity_id'], [])
		events_by_type[event['entity_type']][event['entity_id']].append(event)
	del(events)

	for entity_type, entities in events_by_type.items():
		# do each entity separately because im lazy
		for entity_id, events in entities.items():
			entity = base.resolve_one_entity(entity_type, entity_id)
			for event in events:
				value = event['old_value']
				if value[0]+value[-1] == "''":
					value = value[1:-1]
				setattr(entity, event['attribute_name'], value)
				entity.commit()