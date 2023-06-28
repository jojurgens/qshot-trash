"""
>>> ppaths = ProjectPaths(
...         projectname = 'spermageddon',
...         seqname = 'q020.0',
...         shotname = 'q020.0_s001.0',
...         version = 'v001',
...         projectdir = pdir,
... )

>>> ppaths.get('compdir')
Path('N:/spermageddon/feature/footage/q020.0/shots/q020.0_s001.0/comp')

>>> ppaths.get('image_sequence_comp')
Path('N:/spermageddon/feature/output/comp/q020.0/shots/q020.0_s001.0/v001/q020.0_s001.0_comp_v001.%05d.jpg')

>>> ppaths.get('image_sequence_comp', version='VERSION_100')
Path('N:/spermageddon/feature/output/comp/q020.0/shots/q020.0_s001.0/VERSION_100/q020.0_s001.0_comp_VERSION_100.%05d.jpg')

>>> ppaths.get('image_sequence_comp', seqname='seq1', shotname='seq1_shot1', version='BALLZ')
Path('N:/spermageddon/feature/output/comp/seq1/shots/seq1_shot1/BALLZ/seq1_shot1_comp_BALLZ.%05d.jpg')
"""

import os, imp
if __name__=='__main__':
	dirname = os.path.dirname
	qshotdir = dirname(dirname(dirname(dirname(__file__)))) + '/qshot'
	module = imp.load_module('startup', *imp.find_module('startup', [qshotdir]))
	module.startup()

from qshot import Path
from qshot.projectpaths.new.projectpaths_new import ProjectPaths


def test(ppaths, key, expect, *args, **kwargs):
	result = ppaths.get(key)
	if '{layer}' in result:
		result = result.format(layer='main') # hack
	if '%0' in result:
		result = Path(result % 1001)
	print(
		'{key:>25}: {path}{match} {exists}'.format(
			key=key,
			match=' MISMATCH' if result != expect else '',
			exists='' if result.exists() else 'MISSING',
			path=result#.replace(ppaths.projectdir, ''),
		)
	)


def demo():
	pdir = 'N:/spermageddon/feature'

	ppaths = ProjectPaths(
		projectname = 'spermageddon',
		seqname = 'q020.0',
		shotname = 'q020.0_s001.0',
		version = 'v001',
		projectdir = pdir,
	)

	for key, expect in (
		('editorial',         pdir + '/editorial'),
		('footage',           pdir + '/footage'),
		('seqdir',            pdir + '/footage/q020.0'),
		('', ''),
		('shotdir',           pdir + '/footage/q020.0/shots/q020.0_s001.0'),
		('animdir',           pdir + '/footage/q020.0/anim'),
		('lightdir',          pdir + '/footage/q020.0/light'),
		('compdir',           pdir + '/footage/q020.0/shots/q020.0_s001.0/comp'),
		('compfile',          pdir + '/footage/q020.0/shots/q020.0_s001.0/comp/q020.0_s001.0_comp_v001.nk'),
		('', ''),
		('output_anim',       pdir + '/output/anim/q020.0/shots/q020.0_s001.0'),
		('output_cache_anim', pdir + '/output/cache_anim/q020.0/shots/q020.0_s001.0'),
		('output_assetsim',   pdir + '/output/assetsim/q020.0/shots/q020.0_s001.0/main/v001/preview'),
		('output_crowdsim',   pdir + '/output/crowdsim/q020.0/shots/q020.0_s001.0/main/v001/preview'),
		('output_render',     pdir + '/output/render/q020.0/shots/q020.0_s001.0'),
		('output_comp',       pdir + '/output/comp/q020.0/shots/q020.0_s001.0'),
		('', ''),
		('image_sequence_animatic',   pdir + '/editorial/animatic/image_sequence/q020.0/q020.0_animatic.01001.jpg'),
		('image_sequence_anim',       pdir + '/output/anim/q020.0/shots/q020.0_s001.0/v001/preview/q020.0_s001.0_anim_v001.01001.jpg'),
		('image_sequence_cache_anim', pdir + '/output/cache_anim/q020.0/shots/q020.0_s001.0/main/v001/preview/q020.0_s001.0_cache_anim_v001.01001.png'),
		('image_sequence_render',     pdir + '/output/render/q020.0/shots/q020.0_s001.0/main-v001/q020.0_s001.0-main-v001.01001.jpg'),
		('image_sequence_comp',       pdir + '/output/comp/q020.0/shots/q020.0_s001.0/v001/q020.0_s001.0_comp_v001.01001.jpg'),
	):
		if key:
			test(ppaths, key, expect)
		else:
			print('')

if __name__=='__main__':
	demo()

# TODO:
"""
CACHE_USD = (
	'{projectdir}/output/cache_anim/{seq}/shots/{shot}/{layer}/'
	'{version}/cache/{what}.usd'.format(
		projectdir=entity['project']['path_root'],
		seq=seqname,
		shot=shotname,
		what=what,
		layer='main',
		version='',
	)
)

def cache_usd(what, entity, parent=None):
	if entity['entity_type']=='Shot':
		seqname = entity['seqname']
		shotname = entity['code']
	elif entity['entity_type']=='Task':
		# fixme api.find Task join shot blablabla
		seqname = entity['code'].split('_')[0] # pray
		shotname = '_'.join(entity['code'].split('_')[:2]) # pray
	else:
		raise NotImplemented('cache_usd for entity type %s' % entity['entity_type'])


	from qshot.projectpaths import ProjectPaths, projectpaths_template_keys as ppk
	prp = ProjectPaths(project=entity['project'])
	cache_rootdir = Path(
		prp.get(ppk.IMSEQ_CACHE, seqname=seqname,
				shotname=shotname, version='VERSION'
				).split('VERSION')[0]
	)
	cache_version_dirs = cache_rootdir.listdir('v0*')
	cache_version_dirs.reverse()

	for cache_version_dir in cache_version_dirs:
		path = cache_version_dir + '/cache/%s.usd' % what
		if not path.exists():
			path += 'a'
		if path.exists():
			_launch_usdview(parent, entity, path)
			return
	if parent:
		QtGui.QMessageBox.warning(
			parent, 'no such luck',
			'Could not find any cache versions in ' + cache_rootdir
		)
"""