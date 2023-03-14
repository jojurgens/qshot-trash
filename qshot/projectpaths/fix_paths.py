from __future__ import print_function
import re
import os
from fnmatch import fnmatch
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



class _SetProjectRoot(object):
	def __init__(self, projectname, new_root, old_root=''):#, older_paths=None):
		self.changes = {}

		from qshot.sql.model import Project
		prj = Project.find_one(Project.code==projectname)

		self.new_root = _clean_path(new_root)
		self.old_root = _clean_path(old_root or prj.path_root)
		self.replace_with = ''

		self._register_change(prj, 'path_root', new_root)
		if not prj.path_archive:
			self._register_change(prj, 'path_archive', old_root)

		self.new_root += '/'
		self.old_root += '/'

		thumb = self._update_thumbnail(prj.thumbnail)
		if thumb:
			self._register_change(prj, '_thumbnail', unicode(thumb))

		for key, col in prj.columns().items():
			if key.startswith('path_') and key != 'path_root':
				oldpath = prj[key]
				if isinstance(oldpath, basestring):
					self._register_change(prj, key, oldpath.replace(self.old_root, self.replace_with))

		self._update_children(prj.assetfiles,('path', 'path_origin'))
		self._update_children(prj.assets,    ('path_root', 'path_ref'))
		self._update_children(prj.sequences, ('path_root', 'audio'))
		self._update_children(prj.scenes,    ('path_root', 'path_base'))
		self._update_children(prj.shots,     ('path_root', 'audio'))
		self._update_children(prj.takes,     ('path_root',))
		self._update_children(prj.movies,    ('path_root','path_base'))
		self._update_children(prj.medias,    ('path_root','path_base', 'path_full'))
		self._update_children(prj.versions,  ('path_root','path_base', 'movie_path', 'audio'))

		self.commit()

	def _update_children(self, children, columns, relative=False, update_thumbnail=True):
		for child in children:
			#self.changes.setdefault(f, {})
			#print '\n',f
			for k in columns:
				current_path = _clean_path(child[k])
				if current_path:
					self._register_change(child, k, current_path.replace(self.old_root, self.replace_with))
					#print '    ',k,self.changes[f][k]
##			assf_path_origin = _clean_path(f.path_origin)
##			if old_root in assf_path:
##				self.changes[f]['path'] = assf_path.replace(old_root,'')
##				print f, 'path',self.changes[f]['path']
##			if old_root in assf_path_origin:
##				self.changes[f]['path_origin'] = assf_path.replace(old_root,'')
##				print f, 'path_origin',self.changes[f]['path_origin']

			if hasattr(child, '_thumbnail') and update_thumbnail:
				thumb = self._update_thumbnail(child.thumbnail)
				if thumb:
					self._register_change(child, '_thumbnail', unicode(thumb))


	def _register_change(self, entity, colname, new_value, _print=True):
		old_value = getattr(entity, colname)
		if old_value != new_value:
			self.changes.setdefault(entity, {})
			self.changes[entity][colname] = new_value
			if colname!='_thumbnail' and _print:
				print("<%s '%s'>.%s = '%s'" % (entity.__tablename__, entity.code, colname, new_value))


	def _update_thumbnail(self, thumbnail, return_none_if_unchanged=True):
		if not thumbnail:
			return
		thumbnail.pop('thumbnail', None)
		thumbnail.pop('filmstrip', None)
		changed = False
		for k in ('thumbnail_origin', 'thumbnail_path', 'thumbnail_source',
		          'filmstrip_path','source'):
			if self.old_root in thumbnail.get(k,''):
				thumbnail[k] = thumbnail[k].replace(self.old_root, self.replace_with)
				print('    th.'+k, thumbnail[k])
				changed = True
		if changed or not return_none_if_unchanged:
			return thumbnail

	def commit(self):
		for ent, changes in self.changes.items():
			for col, value in changes.items():
				setattr(ent, col, value)
		ent.commit()

def set_project_root(projectname, new_root, old_root=''):
	obj = _SetProjectRoot(projectname, new_root, old_root)
	obj