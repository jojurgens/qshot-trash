import os, ntpath
from qshot import Path as _Path
from qshot.config import default_projects
__all__ = ['get_path']

def get_path(version, fullres=False,
             splitroot = False,
             take_proxy ='1k',
             take_fullres = 'jpg',
             check_exists = False,
             compatibility = False):
	"""Extract the full path to given version. This is done by combining
	``path_base`` (usuallly a relative path) with either the project's root
	folder, or the version's ``path_root value when it has been set.

	If the version is in both fullres (exr, dpx, etc) and proxy (jpg, png, etc) formats,
	the proxy version is returned unless ``fullres`` is True.

	For stop motion DragonFrame takes, we return the path to the full size
	X1 version in the take folder. If ``take_proxy`` is *'1k'*, we return
	the smaller version in the *feed/hq* folder instead. Or something like that
	"""
	# todo: Misc overriding project root location though env vars
	if version['path_root']:
		root =  version['path_root']
	else:
		root = version['project']['path_root']
	##if version['path_root'] and version['projectname']=='solan2' \
	##   and 'animatic' in version['path_root']:
	##	#2014-08-20 solan hack
	##	project_root = version['path_root']

	##if version['path_root'] and version['project']['technique']=='Stop Motion' \
	##   and version['path_base'] and (version['path_base'].startswith('//')
	##                              or version['path_base'].startswith('\\\\')):
	##	# Ugly stop motion hack  HACK - oh man, how ugly
	##	project_root = ''
    ##
	if not version['path_base']:
		return ''
	path = version['path_base']

	if ':' in version['path_base']:
		#if splitroot:
		#	root = ''
		root = ''

	#else:
	#	if splitroot:
	#		path = version['path_base']
	#	else:
	#		path = os.path.join(root, version['path_base'])
	root = os.path.normpath(root).replace('\\', '/')
	path = os.path.normpath(path).replace('\\', '/')

	# Avoid silliness when both root and path are complete filepaths. If so, path wins
	if path.startswith('//') or path[1]==':':
		root = ''
	if os.name=='nt':
		# Enforce backslash with unc paths
		if root.startswith('\\') or root.startswith('//'):
			root = ntpath.normpath(root)
		if path.startswith('\\') or path.startswith('//'):
			path = ntpath.normpath(path)

	# Add filetype to path. This only works when given path is a properly formatted
	# version path template - eg 's001.%01d.%s'
	filetypes = version['_filetypes'].split(',')
	if not compatibility and len(filetypes)==1:
		# if only jpg/png exists, that is what will be returned for fullres
		result = path[:-2] + filetypes[0]

	elif fullres:
		if version['_filetypes'] and len(filetypes)==1:
			# if only jpg/png exists, that is what will be returned
			result = path[:-2] + filetypes[0]
		elif 'dpx' in filetypes:
			# todo: what if there are several fullres formats - exr AND dpx
			# dbconfig: maybe have a setting for which format to prefer in such cases
			result = path[:-2] + 'dpx'
		elif 'exr' in filetypes:
			result = path[:-2] + 'exr'
		elif 'tif' in filetypes:
			result = path[:-2] + 'tif'
		else:
			result = path # error!

	elif 'jpg' in filetypes:
		result = path[:-2] + 'jpg'

	elif 'jpeg' in filetypes:
		result = path[:-2] + 'jpeg'

	elif 'png' in filetypes:
		result = path[:-2] + 'png'

	elif filetypes:
		# couldn't find any proxy image format; just use whatever is there
		# todo: what if there are several fullres formats - exr AND dpx
		result = path[:-2] + filetypes[0]

	else:
		result = ''

	# Stop motion/Dragonframe hack
	if '.dgn' in result	and not fullres and take_proxy=='1k':
		path = _Path(result)
		name = '_'.join(path.parent.name.split('_')[:-1])
		hq_path = _Path(path.up(2), name+'_feed/hq/', path.name)
		if check_exists:
			if hq_path.parent.exists():
				result = hq_path
		else:
			result = hq_path

	if splitroot:
		return _Path(root), result
	else:
		return _Path(root, result)


if __name__=='__main__':
	knerten_version = {
	    '_filetypes': u'exr,png',
	    'path_base': u'animasjon/A005C039_180822_R0QR/727/A005C039_180822_R0QR.%07d.%s',
	    'path_root': u'N:/knerten5/transfer/toQ/storyline/20190412/plates/PNG',
	    'project_id': 1006L
	}
	get_path(knerten_version)
	prj = {'path_root': 'X:/movie'}
	for root, base in [('N:/movie', 'versions/s001.%01d.%s'),
	                   ('N:/movie', 'versions\\\\s001.%02d.%s'),
	                   ('//qfile02/movie', 'versions\\\\s001.%03d.%s'),
	                   ('//qfile02/movie', 'N:/movie/versions\\\\s001.%03d.%s'),
	                   ('', 'N:/movie/versions\\\\s001.%03d.%s'),
	                   ('', 'versions\\\\s001.%03d.%s'),
	                   ]:
		print get_path({'path_root':root, 'path_base':base, 'project':prj, '_filetypes':'exr,gif'})