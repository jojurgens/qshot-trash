"""
Big messy collection of various path related functionality that is used by
Qshot's gui"""

from nuke_filecommands import buildNukeMenu
from maya_filecommands import buildMayaMenu
from qshot import Path

class FileBrowser(object):
	# This old thing is only used by ExplorerWidget > set_asset()
	@classmethod
	def get_assetpath(cls, what, dev, data, step):
		"""Basic hack; used by Qshot's FileBrowser panel"""
		if isinstance(data, list):
			data = data[0]
		d = data

		root = d['path_root']#'%s/asset/%s/%s' % (d['project']['path_root'], d['type'], d['code'])
		if not root:
			import qshot.projectpaths.assetpath as asspath
			root = asspath.assetdir(d['project'], d, step)

		elif root and ':' not in root:
			root = Path(data['project']['path_root'], root)

		dev = ['','/dev'][dev]
		if what in ('design','output'):
			dev = ''

		if what in ('asset','root'):
			if step:
				if step in ('fur','hair','cloth','sim','shading'):
					step = 'look'
				if step=='proxy':
					step = 'model'
				return (root+'/'+step+dev)
			return (root)
		else:
			return (root+'/'+what+dev)


def validate_path(path, strict=True, callback=None):
	# Not in use
	if strict:
		illegal = [x for x in path\
		           if x not in list('abcdefghijklmnopqrstuvwxyz_.0123456789')]
	else:
		# allow any character that can be used in a Windows filename
		# todo: check for : that is not part of filepath
		illegal = [x for x in path\
               if x in ('<','>','"','|','?','*')]
	if illegal:
		if callback:
			callback("The path '%s' contains illegal characters.")
	return False