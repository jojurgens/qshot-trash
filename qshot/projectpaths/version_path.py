"""
This code is ugly as sin, but it works (mostly). We'll be replacing all of this with qtemplates soon
"""
from __future__ import print_function
import os, ntpath
from qshot import Path as _Path

from qshot import loggers
LOG = loggers.getLogger(__name__)

def extract_path(version, fullres=False, movie=None,
			 splitroot = False,
			 take_proxy ='1k',
			 take_fullres = 'jpg',
			 check_exists = False,
			 compatibility = False,
			 insert_framenumber = False,
			 get_editorial_movs = False):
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
	# todo: Various issues with arnold names on Kardemomme
	# todo: Option to resolve %s in file names

	# screw this: totally too much hassle
	## Usually, the movie will just be an export of the image sequence, but
	## there are cases - mainly with Maya playblasts - where the version holds
	## both an image sequence AND a movie that may be different. This happens
	## with Maya playblasts - where the user has changed between blasting as
	## image sequence and as movie - and bioth have been saved to the same
	## version. This is on the list for things to change before 2025.
	## As long as neither ``image_sequence`` and ``movie`` are both ``None``, we
	## deal with this by checking the metadata that Maya will have saved to the version in caeses where the
	if (version['step'] in ('layout', 'block', 'anim', 'previz')
		and movie is None
		and version['path_movie']
		and ('mov' in version['_filetypes'] or 'mp4' in version['_filetypes'])):
		movie = True

	if version['path_root']:
		root =  version['path_root']
	else:
		root = version['project']['path_root']

	path = ''
	if movie:
		if version['path_movie']:
			path = version['path_movie']
		else:
			# Sometimes the mov has been stored on path_base *tis was a bug for a wile in 2021)
			if version['_filetypes'] == 'mov':
				path = version['path_base']
				if path.endswith('.%s'):
					path = path % version['_filetypes']
		if not path and get_editorial_movs:
			# 2022 hack
			path = movie_path(version, 'dnxhd')
	else:
		if not version['path_base']:
			return (_Path(''), '') if splitroot else _Path('')
		path = version['path_base']
	if not path:
		raise Exception('path is none')
	root = os.path.normpath(root).replace('\\', '/')
	path = os.path.normpath(path).replace('\\', '/')

	# Avoid silliness when both root and path are complete filepaths. If so, path wins
	if path.startswith('//') or path[1]==':': # what about Linux paths here?
		root = ''
	elif path.startswith('/') and root:
		path = path[1:]

	if os.name=='nt':
		# Enforce backslash with unc paths
		if root.startswith('//'):
			root = ntpath.normpath(root)
		if path.startswith('//'):
			path = ntpath.normpath(path)

	if movie:
		result = path
	else:
		# Add filetype to path. This only works when given path is a properly formatted
		# version path template - eg 's001.%01d.%s'
		if isinstance(version['_filetypes'], (list, tuple)):
			# New bug in 3.7.3. Already fixed, but just checking to be sure
			try:
				from qshot.lib.qdebug import report_message
				report_message('_filetypes is list',
							   payload_data={'id': version.get('id', None),
											 'path': path,
											 'code': version.get('code', None),
											 'filetypes': version['_filetypes']
											 })
			except:
				pass # where do we report the error reporter having an error?
		else:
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
		if '.dgn' in result	and not fullres and take_proxy=='1k':# and version['projectname']!='kardemommeby':
			path = _Path(result)
			name = '_'.join(path.parent.name.split('_')[:-1])
			hq_path = _Path(path.up(2), name+'_feed/hq/', path.name)
			if check_exists:
				from qshot import RAISE_HELL
				RAISE_HELL('DEPRECATED ARG: check_exists')
				if hq_path.parent.exists():
					result = hq_path
			else:
				result = hq_path
	if insert_framenumber and '%0' in result:
		result = result % version['source_in']
	return (_Path(root), result) if splitroot else _Path(root, result)

get_path = extract_path

def movie_path(version, subdir='dnxhd'):
	"""Returns a movie path according to the default path template for given version"""
	path = ('{projectdir}/movies/shots/{step}/{seqname}/{subdir}/{version}.mov'
			).format(projectdir = version['project']['path_root'],
					 step = version['step'],
					 seqname = version.get('seqname', version['code'].split('_')[0]),
					 subdir = subdir,
					 version = version['code'])
	return _Path(path)


def _mov_path_for_entity(entity, check_exists=False, forceHack=False):
	if isinstance(entity, (list, tuple)):
		entity = entity[0]

	if forceHack:
		if entity['entity_type']=='Version':
			path = ('{projectdir}/movies/shots/{step}/{seq}/dnxhd/{code}.mov'
					.format(projectdir=entity['project']['path_root'],
							seq = entity['shotname'].split('_')[0],
							step = entity['step'],
							code = entity['code']))
		elif entity['entity_type'] == 'PlayItem':
			path = ('{projectdir}/movies/shots/{step}/{seq}/dnxhd/{code}.mov'
					.format(projectdir=entity['project']['path_root'],
							seq = entity['version']['shotname'].split('_')[0],
							step = entity['version']['step'],
							code = entity['version']['code']))
		else:
			path = ('{projectdir}/movies/shots/{step}/{seqname}/dnxhd/{code}.mov'
					.format(projectdir=entity['project']['path_root'],
							seqname=entity['seqname'],
							step=entity['version_latest']['step'],
							code=entity['version_latest']['code']))
		if not os.path.exists(path):
			path = path.replace('dnxhd', 'maya')
		return _Path(path)

	path = None
	if entity['entity_type']=='PlayItem':
		return _mov_path_for_entity(entity, forceHack=True)
	if entity['entity_type']=='Movie':
		path = entity['path_base']
	elif entity['entity_type']=='Shot':
		if entity['version_latest'] == 'deferred_load':
			return '' # show message
		else:
			path = get_path(entity['version_latest'], movie=True)
	elif entity['entity_type']=='Version':
		path = get_path(entity, movie=True)
	return path


def _mov_is_newer(version):
	"""
	If both imseq and movie on version, check date on both and use newest.
	This is just a temp fix while we're switching from img seq to mov based playback
	"""
	if version['path_movie']:
		mov = get_path(version, movie=True)
	else:
		return False
	img = get_path(version, movie=False)

	if (version['newest'] and version['movie_date']
		and version['newest'] > version['movie_date']):
		return False

	# Compare age of mov and proxy on disk. We gonna need a maintenance script to check this.
	# Should we check fullres as well?
	if img.parent: # yapraks bug
		imgfiles = img.parent.files(['*.jpg', '*png'])
		if imgfiles:
			# Actually check dates of files on disk. We will use dates stored in
			# Qshot on version eventually,but not sure that's always correct yet
			newest = max([img.modified().datetime for img in imgfiles])
			return mov.modified().datetime > newest
	return True


from qshot import Path
def _ugly_animatic_hack__output_path(shot, version):
	v = version
	versionnum = v['code'].split('-v')[-1]
	if all([x.isdigit() for x in versionnum]) and len(versionnum)==3:
		versionnum = int(versionnum)+1
	else:
		versionnum = 666

	version_code = v['code'].split('-v')[0]
	fuckme = '_'.join(version_code.split('-')[1:])
	seqname = shot['seqname']
	outpath = Path(v['project']['path_root'],
                   'output/animatic', seqname, 'image_sequence',
	               ('{fuckme}-v{versionnum:03d}/'
	                '{seqname}-{fuckme}-v{versionnum:03d}.%05d.jpg').format(**locals()))
	# N:\kardemommeby\feature\output\anim    \q089.0\shots\q089.0_s001.5\v002\preview\q089.0_s001.5_anim_v002.02001.jpg
	# N:\kardemommeby\feature\output\animatic\q065.0\shots\q065.0_s000.5\v003\preview\q065.0_s000.5-animatic03-v003.%%05d.jpg
	return outpath

def _ugly_animatic_hack__output_shot_path(shot, version):
	v = version
	versionnum = v['code'].split('-v')[-1]
	if all([x.isdigit() for x in versionnum]) and len(versionnum)==3:
		versionnum = int(versionnum)+1
	else:
		versionnum = 666

	version_code = v['code'].split('-v')[0]
	fuckme = '_'.join(version_code.split('-')[1:])
	seqname = shot['seqname']
	shotname = shot['code']
	outpath = Path(v['project']['path_root'],
                   'output/animatic', seqname, 'shots',
	               ('{shotname}/{fuckme}-v{versionnum:03d}/preview/'
	                '{shotname}-{fuckme}-v{versionnum:03d}.%05d.jpg').format(**locals()))
	# N:\kardemommeby\feature\output\anim    \q089.0\shots\q089.0_s001.5\v002\preview\q089.0_s001.5_anim_v002.02001.jpg
	# N:\kardemommeby\feature\output\animatic\q065.0\shots\q065.0_s000.5\v003\preview\q065.0_s000.5-animatic03-v003.%%05d.jpg
	return outpath

def _ugly_mayamov_hack__output_path(shot, version):
	v = version
	versionstr = v['code'].split('_v')[-1]
	if all([x.isdigit() for x in versionstr]) and len(versionstr)==3:
		versionstr = 'v'+versionstr
	else:
		return

	tpl = ('{projectdir}/output/{step}/{seqname}/shots/{shotname}/{versionstr}'
	       '/preview/{shotname}_{step}_{versionstr}.%05d.jpg')
	filepath = tpl.format(projectdir = v['project']['path_root'],
						  versionstr = versionstr,
						  step = version['step'],
						  seqname=shot['seqname'],
						  shotname = shot['code'])
	return Path(filepath)





def get_path_template(projectname, seqname, shotname, step, version='VERSION',
                      projectpaths=None, projectdir=''):
	"""Get the image sequence for a specific pipeline step;
	eg *preview/seq/shot/block, preview/seq/shot/anim/."""
	LOG.debug('get_path_template(**%s)' % str(locals()))
	import qshot.projectpaths as prp
	projectpaths = projectpaths or prp.ProjectPaths(projectname,
	                                                projectdir=projectdir)

	if 'image_sequence_' + step in projectpaths.paths: # ie 'image_sequence_animatic'
		msg = ("projectpaths.get('image_sequence_{step}', '{seqname}',"
		       " '{shotname}', step='{step}', version='{version}')").format(**locals())
		LOG.nag(msg)
		pth = projectpaths._ppget(('image_sequence_' + step),
				               seqname=seqname, shotname=shotname, step=step,
				               version=version)
		LOG.nag("path: %s" % pth)
	else:
		LOG.nag('Get generic projectpath')
		msg = ("projectpaths.get('image_sequence', '{seqname}',"
		       " '{shotname}', step='{step}', version='{version}')").format(**locals())
		LOG.nag(msg)
		pth = Path(projectpaths._ppget('image_sequence',
		                            seqname=seqname, shotname=shotname, step=step,
		                            version=version))
		LOG.nag("path ('image_sequence') = '%s'" % pth)
		pth = pth.format(step=step)
	return pth


if __name__=='__main__':
	knerten_version = {
	    '_filetypes': u'exr,png',
	    'path_base': u'animasjon/A005C039_180822_R0QR/727/A005C039_180822_R0QR.%07d.%s',
	    'path_root': u'N:/knerten5/transfer/toQ/storyline/20190412/plates/PNG',
	    'project_id': 1006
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
		print(get_path({'path_root':root, 'path_base':base, 'project':prj, '_filetypes':'exr,gif'}))