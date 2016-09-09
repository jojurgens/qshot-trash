import re
import os
from qshot import Path
from qshot.sql.model import Asset, Assetfile
##import re
##>>> insensitive_hippo = re.compile(re.escape('hippo'), re.IGNORECASE)
##>>> insensitive_hippo.sub('giraffe', 'I want a hIPpo for my birthday')

def fix_path(entity_type, operation, column, entities, text):
	text = os.path.normpath(text).replace('\\', '/')
	column = {'Asset': column,
	          'Assetfile': 'path_origin'}[entity_type]
	updates = []
	for ent in entities:
		if ent[column]:
			old_path = os.path.normpath(ent[column]).replace('\\', '/')
			new_path = ''
			if operation=='remove':
				insensitive_hippo = re.compile(re.escape(text), re.IGNORECASE)
				new_path = insensitive_hippo.sub('', old_path)
			elif operation=='split':
				splat = old_path.partition(text)
				if splat[1] and splat[2]:
					new_path = splat[1] + splat[2]

			if old_path != new_path:
				if new_path.startswith('/'):
					new_path = new_path[1:]
				updates.append({'entity_type': entity_type,
					            'id': ent['id'],
					            column: new_path})

	if updates:
		import qshot.api.db as db
		db.batch_update(entity_type, updates)

	return updates



def join_projectdir(projectdir, path, return_exists=False):
	path = Path(path)
	if not isinstance(projectdir, basestring):
		projectdir = projectdir['path_root']
	if not (os.name=='nt' and (':' in path or path.startswith('\\\\')
	                           or path.startswith('//')))\
	   and (projectdir and not path.exists()):
		path = Path(projectdir, path)
	if return_exists:
		return path, path.exists()
	return path



def _clean_path(path):
	if path:
		path = path.replace('\\','/')
		if path.endswith('/'):
			path = path[:-1]
	return path


class SetProjectRoot(object):
	def __init__(projectname, new_root, old_root=''):#, older_paths=None):

		from qshot.sql.model import Project
		prj = Project.find_one(Project.code==projectname)

		new_root = _clean_path(new_root) + '/'
		old_root = _clean_path(old_root or prj.path_root) + '/'

		update_thumb = self._update_thumbnail(prj.thumbnail, old_root, new_root)
		if update_thumb:
			prj._thumbnail = unicode(update_thumb)

		for key, col in prj.columns().items():
			if key.startswith('path_') and key != 'path_root':
				oldpath = prj[key]
				if isinstance(oldpath, basestring) and old_root in oldpath:
					print key, oldpath

		if prj.assetfiles:
			self._update_assetfiles(prj, old_root, new_root)

	def _update_assetfiles(projectname, prj, old_root, new_root):
		print 'ASSETFILES'
		for f in prj.assetfiles:
			print '\n',f
			assf_path        = _clean_path(f.path)
			assf_path_origin = _clean_path(f.path_origin)
			if old_root in assf_path:
				print '    path:',assf_path
			if old_root in assf_path_origin:
				print '    path_origin:',assf_path_origin

			update_thumb = self._update_thumbnail(f.thumbnail, old_root, new_root)
			if update_thumb:
				f._thumbnail = unicode(update_thumb)

	def _update_thumbnail(thumbnail, old_root, new_root, return_none_if_unchanged=True):
		if not thumbnail:
			return
		thumbnail.pop('thumbnail', None)
		thumbnail.pop('filmstrip', None)
		for k in ('thumbnail_origin', 'thumbnail_path', 'thumbnail_source'):
			if old_root in thumbnail[k]:
				thumbnail[k] = thumbnail[k].replace(old_root, new_root)
				print '    ',k, thumbnail[k]
		thumbnail


if __name__=='__main__':
	set_project_root('bufdir_funksjonsevne', r'R:\_moving\2016-08-11\bufdir_funksjonsevne')