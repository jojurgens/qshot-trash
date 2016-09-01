import re
import os
from qshot import Path
from qshot.sql.model import Asset, Assetfile
##import re
##>>> insensitive_hippo = re.compile(re.escape('hippo'), re.IGNORECASE)
##>>> insensitive_hippo.sub('giraffe', 'I want a hIPpo for my birthday')

def fix_path(entity_type, operation, column, entities, text):
	text = os.path.normpath(text).replace('\\', '/')

	updates = []
	for ent in entities:
		if ent['path_root']:
			old_path = os.path.normpath(ent['path_root']).replace('\\', '/')
			new_path = ''
			if operation=='remove':
				insensitive_hippo = re.compile(re.escape(text), re.IGNORECASE)
				new_path = insensitive_hippo.sub('', old_path)
				if old_path != new_path:
					if new_path.startswith('/'):
						new_path = new_path[1:]
					#print old_path.ljust(80), '>', new_path
					updates.append({'entity_type': 'Asset',
						            'id': ent['id'],
						            'path_root': new_path})

			elif operation=='split':

				splat = old_path.partition(text)
				if splat[1] and splat[2]:
					new_path = splat[1] + splat[2]

			if new_path:
				if new_path.startswith('/'):
					new_path = new_path[1:]
				updates.append({'entity_type': 'Asset',
					            'id': ent['id'],
					            'path_root': new_path})


	if updates:
		import qshot.api.db as db
		db.batch_update('Asset', updates)

	return updates

"""
updates.append({
						'entity_type': 'Task',
						'id': task.id,
						'__code': task.code,
						'bid_days': bid_days})
"""