from qshot.api.taskwork import find_or_create

work, new = find_or_create(user=15, entity={'id': 9865, 'entity_type': u'Asset'}, step='design')
work