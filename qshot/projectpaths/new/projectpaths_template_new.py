"""
This  script is CRAP.

This one works similarly and is better:
C:\qvisten_pipeline\qshot-dev\qshot\programs\dragon\paths.py

We're gradually phasing out this old joke
"""
from qshot.qsix import unicode, basestring
import os
import socket
from qshot.lib.dicts import odict
from qshot.lib.helpers import list_cleanup
from qshot import Path

TEMPLATE = odict()
tpl = TEMPLATE


defaults = {
    'edit_app_ext': 'prmr',
    'movie_format': 'mov',
    'thumbnail_format': 'jpg',
    'sep': '.',
    'framenum': '%05d',
    'imformat_render': 'jpg',
    'imformat_comp': 'jpg',
    'imformat_blast': 'jpg',
}
class Entry(unicode):
	def __new__(cls, name, *args, **kwargs):
		return unicode.__new__(cls, name)

	def __init__(self, value, type='', doc=''):
		self.path = value
		if isinstance(type, basestring):
			self.type = (type,)
		else:
			self.type = tuple(type)
		self.doc = doc

	def set_requires(self):
		# must be called AFTER resolving 'self.' strings
		self.requires = {}
		for replace_string, propertyname in [
			('SEQ', 'seqname'),
			('SHOT', 'shotname'),
			('ASSET', 'assetname'),
			('STEP', 'step'),
			('VERSION', 'version'),
			#('{layer}', 'layer'),
		]:
			self.requires[propertyname] = replace_string in self



tpl['projectdir']  = Entry('PROJECT_DIR', 'project')

# Various stuff, not output related
tpl['config']         = Entry('self.projectdir/.config', 'project')
tpl['asset']          = Entry('self.projectdir/asset', 'project')
tpl['dailies']        = Entry('self.projectdir/dailies', 'project')
tpl['editorial']      = Entry('self.projectdir/editorial', 'project')
tpl['footage']        = Entry('self.projectdir/footage', 'project')
tpl['output']         = Entry('self.projectdir/output', 'project')

# -----------------------------------------------------------------------------
# seq/shot
tpl['seqdir']    = Entry('self.footage/SEQ', 'sequence')
tpl['shot_root'] = Entry('self.seqdir/shots')
tpl['shotdir']   = Entry('self.shot_root/SHOT')
tpl['animdir']   = Entry('self.seqdir/anim')
tpl['lightdir']  = Entry('self.seqdir/light')
tpl['compdir']   = Entry('self.shotdir/comp')
tpl['compfile']  = Entry('self.compdir/SHOT_comp_VERSION.nk')

# ------------------------------------------------------------------------------
# editorial
tpl['editproject_sequence']      = Entry('self.editorial/projects/SEQ/SEQ.[edit_app_ext]')
tpl['editorial_sequence']        = Entry('self.editorial/sequences/SEQ')
tpl['editproject_sequence']      = Entry('self.editorial/projects/SEQ/SEQ.[edit_app_ext]')
tpl['movie_sequence']            = Entry('self.editorial/sequences/SEQ/SEQ_STEP.[movie_format]', ('sequence'))
tpl['movie_shotdir']             = Entry('self.editorial/sequences/SEQ/shots', ('shot'))
tpl['movie_shot']                = Entry('self.movie_shotdir/STEP/SHOT_STEP.[movie_format]', ('shot'))

# output folders
tpl['output_anim']               = Entry('self.output/anim/SEQ/shots/SHOT')
tpl['output_anim2d']             = Entry('self.output/anim2d/SEQ/shots/SHOT')
tpl['output_assetsim']           = Entry('self.output/assetsim/SEQ/shots/SHOT/{layer}/VERSION/preview')
tpl['output_block']              = Entry('self.output/block/SEQ/shots/SHOT')
tpl['output_cache_anim']         = Entry('self.output/cache_anim/SEQ/shots/SHOT')
tpl['output_comp']               = Entry('self.output/comp/SEQ/shots/SHOT')
tpl['output_crowdsim']           = Entry('self.output/crowdsim/SEQ/shots/SHOT/main/VERSION/preview')
tpl['output_layout']             = Entry('self.output/layout/SEQ/shots/SHOT')
tpl['output_previz']             = Entry('self.output/previz/SEQ/shots/SHOT')
tpl['output_render']             = Entry('self.output/render/SEQ/shots/SHOT')
tpl['output_vfx']                = Entry('self.output/vfx/SEQ/shots/SHOT/{layer}-VERSION/preview')


# image sequences
tpl['image_sequence_animatic']   = Entry('self.editorial/animatic/image_sequence/SEQ/SEQ_animatic[sep][framenum].[imformat_blast]')
tpl['image_sequence']            = Entry(('self.shotdir/output_{step}/VERSION/'
										  'SHOT_{step}_VERSION[sep][framenum].[imformat_blast]'), 'render')
tpl['image_sequence_layout']     = Entry('self.output_layout/VERSION/preview/SHOT_layout_VERSION[sep][framenum].[imformat_blast]', 'render')
tpl['image_sequence_block']      = Entry('self.output_block/VERSION/preview/SHOT_block_VERSION[sep][framenum].[imformat_blast]', 'render')
tpl['image_sequence_anim']       = Entry('self.output_anim/VERSION/preview/SHOT_anim_VERSION[sep][framenum].[imformat_blast]', 'render')
tpl['image_sequence_cache_anim'] = Entry('self.output_cache_anim/main/VERSION/preview/SHOT_cache_anim_VERSION[sep][framenum].png')
tpl['image_sequence_previz']     = Entry('self.output_previz/VERSION/SHOT_previz_VERSION[framenum].jpg')
tpl['image_sequence_anim2d']     = Entry('self.output_anim2d/VERSION/SHOT-{layer}[sep][framenum].[imformat_render]')
tpl['image_sequence_light']      = Entry('self.output_render/{layer}-VERSION/SHOT-{layer}-VERSION.[framenum].[imformat_render]')
tpl['image_sequence_render']     = Entry(tpl['image_sequence_light'])
tpl['image_sequence_comp']       = Entry('self.output_comp/VERSION/SHOT_comp_VERSION[sep][framenum].[imformat_comp]')

tpl['image_sequence_vfx']        = Entry('self.output_vfx/SHOT_vfx_VERSION[sep][framenum].[imformat_comp]')
tpl['image_sequence_assetsim']   = Entry('self.output_assetsim/SHOT_assetsim-{layer}-VERSION[sep][framenum].[imformat_blast]')
tpl['image_sequence_crowdsim']   = Entry('self.output_crowdsim/SHOT_VERSION.[framenum].png')

class Template(object):
	types = (
	    'project',
	    'sequence',
	    'shot',
	    'take',
	    'render',
	    'editorial',
	    'asset',
	    'publish',
	    'output',
	    'footage')

	def __init__(self, template=None, **overrides):
		self.template = template or TEMPLATE.copy()

		entries = odict()
		for k, v in self.template.items():
			entries[k] = v.replace(' ','')

		i = 0
		while any([pt.startswith('self.') for pt in entries.values()]):
			for k, pt in entries.items():
				if k in overrides and overrides[k]:
					pt = overrides[k]
					entries[k] = overrides[k]
				elif pt.startswith('self.'):
					path_chunks = pt.replace('self.','').split('/')
					var, path = path_chunks[0], '/'.join(path_chunks[1:])
					if var in entries and not entries[var].startswith('self'):
						entries[k] = entries[var] + '/' + '/'.join(path_chunks[1:])
			i += 1
			if i==1000:
				print('\n'.join(
					['%s: %s' % (k, v)
					 for k, v in entries.items()
					 if v.startswith('self.')]
				))
				raise Exception('Could not resolve all paths')

		for k in entries.keys():
			for kk, vv in defaults.items():
				entries[k] = entries[k].replace('[%s]'%kk, vv)

		self.paths = odict()
		for k, v in entries.items():
			self.paths[k] = Entry(v)
			self.paths[k].__dict__ = self.template[k].__dict__.copy()
			self.paths[k].template_str = unicode(self.template[k])

			if k=='compdir':
				self.paths[k].set_requires()
			self.paths[k].set_requires()


	def fix_slash(self, values):
		for k, v in values.items():
			if isinstance(v, Path):
				values[k] = unicode(v)
			if isinstance(v, basestring):
				values[k] = values[k].replace('\\', '/')
		return values

	def _get_types(self): # deprecated
		entries = []
		for k, pth in self.paths.items():
			entries.extend(pth.type)
		return list_cleanup(entries)

	def get_type(self, type):
		entries = odict()
		for k, pth in self.paths.items():
			if type in pth.type:
				entries[k] = self.paths[k]
		return entries