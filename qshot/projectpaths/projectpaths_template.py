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
    'imformat_render': 'png',
    'imformat_comp': 'jpeg',
    'imformat_blast': 'jpg',
    #'sep_num_ext': '%(separator)s%(framenum)s.%(ext)s', # % ('.', framenum, imseq_format) # ie _0001.jpg
    #'sep_num_ext_animatic': '%(separator)s%(framenum)s.%(ext)s'#  % ('_', framenum, imseq_format), # ie _0001.jpg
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
		    ('SEQ','seqname'), ('SHOT','shotname'),('ASSET','assetname'),
		    ('STEP','step'), ('VERSION', 'version'), ('SIZE', 'size')]:
			self.requires[propertyname] = replace_string in self



tpl['projectdir']  = Entry('PROJECT_DIR', 'project')
# help: the main project directory. This value must be passed when instancing class
# svn: False

tpl['config']         = Entry('self.projectdir/.config', 'project')
tpl['asset']          = Entry('self.projectdir/asset', 'project')
tpl['documents']      = Entry('self.projectdir/documents', 'project')
tpl['dailies']        = Entry('self.projectdir/dailies', 'project')

#
tpl['editorial']      = Entry('self.projectdir/editorial', 'project', 'The main folder for the editorial work. Contains FinalCut/Avid/Premiere project etc')
tpl['animatic']       = Entry('self.editorial/animatic', 'project')
tpl['storyboard']     = Entry('self.animatic/storyboard', 'project')
tpl['element']        = Entry('self.projectdir/element', 'project')
tpl['footage']        = Entry('self.projectdir/footage', 'project')
tpl['output']         = Entry('self.projectdir/output', 'project')
tpl['online']         = Entry('self.projectdir/online', 'project')
tpl['preproduction']  = Entry('self.projectdir/preproduction', 'project')
tpl['promotion']      = Entry('self.projectdir/promotion_presentation', 'project')
tpl['publish']        = Entry('self.editorial/publish', 'project')
tpl['xml_dir']        = Entry('self.editorial/publish/xml', 'project') # 2016-06-03
tpl['xml']            = Entry('self.xml_dir/SEQ.xml', 'project') # 2016-06-03
tpl['transfer']       = Entry('self.projectdir/transfer', 'project')

# -----------------------------------------------------------------------------
# seq/shot
tpl['seqdir']    = Entry('self.footage/SEQ', 'sequence')
tpl['shot_root'] = Entry('self.seqdir/shots')
tpl['shotdir']   = Entry('self.shot_root/SHOT', 'shot')
tpl['animdir']   = Entry('self.seqdir/anim', 'shot') # feature film
tpl['lightdir']  = Entry('self.seqdir/light', 'shot') # feature film
tpl['compdir']   = Entry('self.shotdir/comp', 'shot')
tpl['compfile']  = Entry('self.compdir/SHOT_comp_VERSION.nk', 'shot')
tpl['platedir']  = Entry('self.shotdir/plate', 'shot')




tpl['comp_template_project'] = Entry('self.footage/templates/%(projectname)s_comp_template.nk', 'comp')
tpl['comp_template_seq']     = Entry('self.shot_root/templates/SEQ_comp_template.nk', 'comp')

# ------------------------------------------------------------------------------
tpl['editproject_sequence'] = Entry('self.editorial / projects / SEQ / SEQ.[edit_app_ext]', 'editorial')
tpl['editorial_sequence'] = Entry('self.editorial / sequences / SEQ ', 'editorial')

# editorial
tpl['editproject_sequence'] = Entry('self.editorial / projects / SEQ / SEQ.[edit_app_ext]', 'editorial')

# audio
tpl['audiodir']       = Entry('self.editorial / sequences / SEQ / audio', ('sequence', 'editorial'))
tpl['audio_sequence'] = Entry('self.audiodir / SEQ_v%02d.wav', ('sequence', 'editorial'))
tpl['audio_shot']     = Entry('self.audiodir / shots / SHOT_h%s_t%s.wav', ('shot', 'editorial'))

# older template - pre kardemomme or something like that
##tpl['output_layout']      = Entry('self.shotdir / output_layout', 'footage')
##tpl['output_block']       = Entry('self.shotdir / output_block', 'footage')
##tpl['output_anim']        = Entry('self.shotdir / output_anim', 'footage')

# The new Kutoppen/Sabeltann folder structure
tpl['output_render']      = Entry('self.output / render/SEQ/shots/SHOT', 'output')

#old version with comp output to footage folder
##tpl['output_comp']        = Entry('self.shotdir/output_comp', 'footage')

tpl['output_layout']      = Entry('self.output/layout/SEQ/shots/SHOT', 'footage')
tpl['output_block']       = Entry('self.output/block/SEQ/shots/SHOT', 'footage')
tpl['output_anim']        = Entry('self.output/anim/SEQ/shots/SHOT', 'footage')

tpl['output_comp']           = Entry('self.output/comp/SEQ/shots/SHOT', 'output')
##tpl['output_comp_sabeltann'] = Entry('self.output/comp/SEQ/shots/SHOT', 'output')
tpl['output_anim2d']      = Entry('self.output / anim2d/SEQ/shots/SHOT', 'output')
tpl['output_cache_anim']  = Entry('self.output / cache_anim/SEQ/shots/SHOT', 'output')
tpl['output_previz']      = Entry('self.output / previz/SEQ/shots/SHOT', 'output')
tpl['output_track']       = Entry('self.output / track/SEQ/shots/SHOT', 'output')
tpl['output_water_dir']   = Entry('self.output/water/SEQ/shots/SHOT', 'output')
tpl['output_vfx_dir']     = Entry('self.output/vfx/SEQ/shots/SHOT/{layer}-VERSION/preview', 'output')
tpl['output_assetsim_dir']= Entry('self.output/assetsim/SEQ/shots/SHOT/{layer}-VERSION/preview', 'output')
tpl['output_clothsim_dir'] = Entry('self.output/clothsim/SEQ/shots/SHOT/{layer}-VERSION/preview', 'output')
tpl['output_hairsim_dir'] = Entry('self.output/hairsim/SEQ/shots/SHOT/{layer}-VERSION/preview', 'output')
tpl['output_crowdsim_dir'] = Entry('self.output/crowdsim/SEQ/shots/SHOT/main/VERSION/preview', 'output')
tpl['output_slap_dir'] = Entry('self.output/slap/SEQ/shots/SHOT', 'output')
tpl['output_ass_shotdir'] = Entry(r'\\qtemp\rendertemp\kutoppen\output\render\SEQ\shots\SHOT', 'output') # kutoppen hack

# The old version. Used on Knutsen, Elias and a few other movies. This does not have
# an Output folder; the renders are inside the footage folder instead
## tpl['output_render']      = Entry('self.shotdir / output_render', 'output')
## tpl['output_cache_anim']  = Entry('self.shotdir / output_cache_anim', 'output')
## tpl['output_ass_shotdir'] = Entry(r'\\qtemp\rendertemp\elias\footage\SEQ\shots\SHOT\output_render', 'editorial')
## tpl['image_sequence_light']    = Entry('self.shotdir / output_render / VERSION / SHOT-beauty[sep][framenum].[imformat_render]', 'output')

# Why the  sudden change in naming conventions? Need to support old system as well.
tpl['output_vfx'] = tpl['output_vfx_dir']
tpl['output_assetsim'] = tpl['output_assetsim_dir']

tpl['image_sequence_animatic'] = Entry('self.editorial / animatic / image_sequence / SEQ / SEQ_animatic[sep][framenum].[imformat_blast]', 'editorial')

###  output\anim\q014.0\shots\q014.0_s001.0\v001\preview\q014.0_s001.0_anim_v001.00999.jpg"
##for step in ('animatic','layout','block','anim','sim'):
##	tpl['image_sequence_'+step]  = Entry(
##		'self.output_{0} / VERSION / '
##		'SHOT_{0}_VERSION[sep][framenum].[imformat_blast]'
##		.format(step),
##		'render'
##	)

tpl['image_sequence']    = Entry(('self.shotdir / output_{step} / VERSION / '
                                  'SHOT_{step}_VERSION[sep][framenum].[imformat_blast]'), 'render')
##tpl['image_sequence_block']    = Entry('self.shotdir / output_anim / VERSION / SHOT_anim_VERSION[sep][framenum].[imformat_blast]', 'render')
##tpl['image_sequence_anim']     = tpl['image_sequence_block']
##tpl['image_sequence_tech']     = Entry(tpl['image_sequence_anim'].replace('anim','tech'), ('sequence', 'editorial'))

##tpl['image_sequence_layout']      = Entry('self.output_layout/SEQ/shots/SHOT/VERSION/preview/SHOT_layout_VERSION.[framenum].jpg', 'output')

tpl['image_sequence_layout']     = Entry('self.output_layout/VERSION/preview/SHOT_layout_VERSION[sep][framenum].[imformat_blast]', 'render')
tpl['image_sequence_block']      = Entry('self.output_block/VERSION/preview/SHOT_block_VERSION[sep][framenum].[imformat_blast]', 'render')
tpl['image_sequence_anim']       = Entry('self.output_anim/VERSION/preview/SHOT_anim_VERSION[sep][framenum].[imformat_blast]', 'render')
tpl['image_sequence_cache_anim'] =Entry('self.output_cache_anim / VERSION / preview / SHOT_cache_anim__VERSION[framenum].jpg', 'output')
tpl['image_sequence_previz']   = Entry('self.output_previz / VERSION / SHOT_previz_VERSION[framenum].jpg', 'output')
tpl['image_sequence_track']    = Entry('self.output_track / VERSION / SHOT_track_VERSION[framenum].jpg', 'output')
tpl['image_sequence_anim2d']    = Entry('self.output_anim2d / VERSION / SHOT-{layer}[sep][framenum].[imformat_render]', 'output')
tpl['image_sequence_light']    = Entry('self.output_render / VERSION / SHOT-beauty[sep][framenum].[imformat_render]', 'output')
tpl['image_sequence_render']   = Entry(tpl['image_sequence_light'], 'output')

# old version with comp output to footage folder
##tpl['image_sequence_comp']     = Entry('self.shotdir / output_comp / VERSION / SHOT_comp_VERSION[sep][framenum].[imformat_comp]', 'footage')
tpl['image_sequence_comp']           = Entry('self.output_comp / VERSION / SHOT_comp_VERSION[sep][framenum].[imformat_comp]', 'output')
##tpl['image_sequence_comp_sabeltann'] = Entry('self.output_comp_sabeltann / VERSION / SHOT_comp_VERSION[sep][framenum].[imformat_comp]', 'output')

tpl['image_sequence_slap']           = Entry('self.output_slap_dir / VERSION / SHOT_slap-VERSION[sep][framenum].jpg', 'output')
tpl['image_sequence_vfx']      = Entry('self.output_vfx_dir / SHOT_vfx_VERSION[sep][framenum].[imformat_comp]', 'output')
tpl['image_sequence_assetsim'] = Entry('self.output_assetsim_dir / SHOT_assetsim-{layer}-VERSION[sep][framenum].[imformat_blast]', 'footage')
tpl['image_sequence_clothsim'] = Entry('self.output_clothsim_dir / SHOT_clothsim-{layer}-VERSION[sep][framenum].[imformat_blast]', 'footage')
tpl['image_sequence_hairsim'] = Entry('self.output_hairsim_dir / SHOT_hairsim-{layer}-VERSION[sep][framenum].[imformat_blast]', 'footage')
tpl['image_sequence_crowdsim'] = Entry('self.output_crowdsim_dir / SHOT_VERSION.[framenum].png', 'footage')

tpl['IMSEQ_NAME_RENDER']  = Entry('SHOT-RENDER--{layer}-{rpass}---VERSION-{quality}.[framenum].[imformat_render]', 'output')
tpl['IMSEQ_NAME_VFX']     = Entry('SHOT-VFX--{layer}---VERSION[sep][framenum].[imformat_blast]', 'output')


tpl['playblast_temp']          = Entry('self.editorial / playblast_temp / SHOT_STEP / SHOT_STEP', 'shot')

tpl['movie_sequence'] = Entry('self.editorial / sequences / SEQ / SEQ_STEP.[movie_format]', ('sequence', 'editorial'))
tpl['movie_shotdir']  = Entry('self.editorial / sequences / SEQ / shots', ('shot', 'editorial'))
# BUG: Bloody version argument isnt passed, and this shit goes all the way through GetImageSequence
tpl['movie_shot']     = Entry('self.movie_shotdir / STEP / SHOT_STEP.[movie_format]', ('shot', 'editorial'))


# ------------------------------------------------------------------------------
# publish, thumbnails, etc

### thumbnails
### Some pipeline steps may have differently named thumbnails.
### Animatic thumbnails are named seq_framenum.ext as animatic shots havent been named yet.
##tpl['thumbnail_animatic'] = Entry('self.publish / thumbnails / %i / SEQ_animatic.[sep_num_ext_animatic]', 'publish')
##tpl['thumbnail']      = Entry('self.publish / thumbnails / %i / SHOT_STEP.[thumbnail_format]', 'publish')
##
### publish
##tpl['xmldir']         = Entry('self.publish / xml', 'publish')
##tpl['xmlfile']        = Entry('self.publish / xml / SEQ.xml', 'publish')
##tpl['xml']            = Entry('self.publish / xml / SEQ.xml', 'publish')
##tpl['csv']            = Entry('self.publish / shotgun  / SEQ.csv', 'publish')
##tpl['history']        = Entry('self.publish / history', 'publish')
##tpl['maya_cache_dir'] = Entry('self.publish / maya', 'publish')
##tpl['maya_cache_file']= Entry('self.publish / maya / SEQ.py', 'publish')

# {projectdir}/{asset}/{category}/{assetname}/{step}/{boing}/{xxx}/{version}/{assername}_{step}_{fuckboing}_{filth}_{version}.mb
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
				raise Exception('Could not resolve all paths')

		#pung = [(k,v) for k,v in entries.items()]
		#for k, v in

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
		#for t in self.types:
		#	entries[t] = odict()
		for k, pth in self.paths.items():
			if type in pth.type:
				entries[k] = self.paths[k]
		return entries

if __name__=='__main__':
	piss = ['class ProjectPaths_Properties_mixin(object):']
	for k in [k for k in TEMPLATE.keys()
	          if not k.startswith('_')
	          and k not in ('projectdir','editorial')]:
		piss.append('''
	@property
	def %s(self):
		return self.get('%s')''' % (k, k))
	Path(Path(__file__).parent, '_properties_mixin.py').write('\n'.join(piss))