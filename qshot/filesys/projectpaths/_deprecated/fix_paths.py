from __future__ import print_function
import re
import os
import qshot
from qshot import Path
from qshot.qsix import basestring
from qshot.qsix import unicode

##import re
##>>> insensitive_hippo = re.compile(re.escape('hippo'), re.IGNORECASE)
##>>> insensitive_hippo.sub('giraffe', 'I want a hIPpo for my birthday')

def fix_path(entity_type, operation, column, entities, text, text2=''):
	text = os.path.normpath(text).replace('\\', '/')
	updates = []
	if entity_type=='Asset' and column=='path':
		column = 'path_root'
	for ent in entities:
		if ent[column]:
			old_path = os.path.normpath(ent[column]).replace('\\', '/')
			new_path = ''
			if operation=='remove':
				insensitive_hippo = re.compile(re.escape(text), re.IGNORECASE)
				new_path = insensitive_hippo.sub('', old_path)
			elif operation.startswith('split'):
				splat = old_path.partition(text)
				if splat[1] and splat[2]:
					new_path = splat[1] + splat[2]
			elif operation=='replace':
				new_path = old_path.replace(text, text2)
			else:
				raise qshot.exc.ArgumentError('replace')

			if old_path != new_path:
				if new_path.startswith('/'):
					new_path = new_path[1:]
				updates.append({
				    'entity_type': entity_type,
				    'id': ent['id'],
				    column: new_path})

	if updates:
		import qshot.api.db as db
		db.batch_update(entity_type, updates, recycle=False)

	return updates