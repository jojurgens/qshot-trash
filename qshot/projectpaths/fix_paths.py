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
		db.batch_update(entity_type, updates)

	return updates

# Some filthy Qvisten hacking
_UNC_MAPPING = {
	'/qfile02/':                          'N:/',
	'/qfile02.qvisten.no/':               'N:/',
	'/storage/film':                      'N:/',
	'/storage.qvisten.no/film':           'N:/',
	'/storage/':                          'N:/',
	'/storage.qvisten.no/':               'N:/',
	'/storage01/commercial/':             'P:/',
	'/storage01.qvisten.no/commercial/':  'P:/',
	'/storage01/contractors/':            'K:/',
	'/storage01.qvisten.no/contractors/': 'K:/'
}
_UNC_MAPPING_REGEX = {}
for k in _UNC_MAPPING:
	_UNC_MAPPING_REGEX[k] = re.compile(re.escape(k), re.IGNORECASE)

def join_projectdir(projectdir, path, return_exists=False):
	if not isinstance(projectdir, basestring):
		# Let's
		projectdir = projectdir['path_root']
	projectdir = os.path.normpath(projectdir).replace('\\','/')
	path = os.path.normpath(path).replace('\\','/')

	if path[1]==':':
		# make sure driveletters are upper case
		path = path[0].upper() + path[1:]

	if projectdir.endswith('feature') and path.startswith('feature'):
		# Seen this on kardemomme animatic Version.path_base includes 'feature'
		projectdir = projectdir[:-7]

	# Convert any unc paths to driveletter (Qvisten Hack)
	for unc, driveletter in _UNC_MAPPING.items():
		if unc in path.lower():
			path = _UNC_MAPPING_REGEX[unc].sub(driveletter, path)
			if path.startswith('/'):
				path = path[1:]

	if not path.startswith(projectdir):
		path = os.path.normpath(projectdir + '/' + path).replace('\\','/')

	if return_exists:
		return Path(path), os.path.exists(path)
	return Path(path)

if __name__=='__main__':
	print(join_projectdir('N:/knutsen2', 'asset/char/knutsen'))
	print(join_projectdir('N:/knutsen2', r'asset\char\knutsen'))
	print(join_projectdir('N:/knutsen2/', r'asset\char\knutsen'))
	print(join_projectdir('N:/knutsen2//', r'asset\char\knutsen'))
	print(join_projectdir('N:/knutsen2', r'asset\char\knutsen'))
	print(join_projectdir('N:/knutsen2', 'N:/knutsen2//asset\char\knutsen'))
	print(join_projectdir('N:/knutsen2', '//qfile02/knutsen2//asset\char\knutsen'))
	print(join_projectdir('N:/knutsen2', '//QFILE02/knutsen2//asset\char\knutsen'))
	print(join_projectdir('N:/knutsen2', '/QFILE02.qvisten.no/knutsen2//asset\char\knutsen'))

def _clean_path(path):
	if path:
		while path.startswith('/'):
			path = path[1:]
		path = os.path.normpath(path)
		path = path.replace('\\','/')
		#if path.endswith('/'):
		#	path = path[:-1]
	return path