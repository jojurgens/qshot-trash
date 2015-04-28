"""
TODO:
 - Separate RenderPass class
 - self.readnodes list, not keys (cant key id passes by passname)
 - Move backgroundPass detection to ProjectPaths
 - Always consider bgPass as a layer?

This whole thing works fine, but I don't understand it.



if not any([r'qvisten_pipeline\rv' in p for p in sys.path]):
    sys.path.insert(0, r'C:\qvisten_pipeline\rv\qvisten')
    sys.path.insert(0, r'C:\qvisten_pipeline\rv\qvisten\pyqt_maya')
import qshot.programs.nuke.gui.load_shot as qload
reload(qload)
qload.QreadGui()


"""
PROJECTNAME = 'knutsen'
SET_RENDER_INFO = False

import time
TM = time.time()
import os, sys

import pprint

if 'nuke' in sys.executable.lower():
	import nuke
	import nukescripts
else:
	import dummy_nuke as nuke
	import dummy_nuke as nukescripts

from main import get_projectname, get_shotname, get_seqname
from qshot.lib.qpath import Path
# ------------------------------------------------------------------------------

USERNAME = os.environ.get('USER', os.environ.get('USERNAME'))
NUKE_SKIP_QREAD = os.environ.get('NUKE_SKIP_QREAD', USERNAME=='qube')

print '-'*80
print '[qread] - USERNAME:', USERNAME
print '[qread] - env var NUKE_SKIP_QREAD:',os.environ.get('NUKE_SKIP_QREAD')
print '[qread] - NUKE_SKIP_QREAD:', NUKE_SKIP_QREAD
print '-'*80
# ------------------------------------------------------------------------------

# Defaults - move to global/project config
HIGHRES_FORMAT = 'dpx'
LOWRES_FORMAT  = 'jpeg'
JPEG_QUALITY   = 0.95
VERSION_NAME   = 'v001'
HIGHRES_OUTPUT_PATH = ''
LOWRES_OUTPUT_PATH  = ''

class Qread(object):
	def __init__(self,
	             projectname='',
	             seqname='',
	             shotname='',
		         highres_format = '',
		         lowres_format = '',
		         jpeg_quality = None,
		         version = None,
		         version_name = '',
		         highres_output_path = '',
		         lowres_output_path = '',
		         prnt = True,
		         lazy=True):
		args = locals().copy()
		del(args['self'])
		print '\n%s\nQread(**%s)' % ('.'*80, args)
		self.prnt = prnt
		self.warnings = []
		self.errors = []

		# initialize some values that are set by _get_args right afterwards
		# todo: move to self.config > all of these will be settable through env var
		self.highres_format = ''
		self.lowres_format  = ''
		self.jpeg_quality   = ''
		self.version_name   = ''
		self.highres_output_path = ''
		self.lowres_output_path  = ''

		# set above values based on input, or globals or env vards or whatev. Maybe clean this - lots of duplicate code and useless shit
		args = locals().copy()
		for k in ('projectname', 'seqname', 'shotname', 'lazy'):
			del(args[k])
		args = self._get_args(args)
		vars(self).update(args)

		# get_projectname() etc functions are waaay out of date; just hack it for knutsen now
		self.projectname = projectname or get_projectname() # todo: test getting from file?
		self.seqname     = seqname     or get_seqname()
		self.shotname    = shotname    or get_shotname()

		# Instance ProjectPaths
		self.projectpaths= self._get_projectpaths_class()

		# projectpaths.GetImageSequence is totally deprecated, but keeping it for now
##		self.imseqs      = self._get_imseq_class()
##		self._version = version
##		if not lazy and not version:
##			# search on disk for footage belonging to this shot # OH MY GOD, NO NO NO
##			self._version = self.imseqs.get_image_sequence()

		# get list of qRead/qDeepRead nodes, *except* id pass nodes
		self.readnodes = get_readnodes(warnings=self.warnings, errors=self.errors)
		self.writenodes = get_writenodes()

		self.id_nodes = [] # not in use
		#self.nodenames = self.readnodes.keys()  # not in use

		if SET_RENDER_INFO:
			self.render_info_node = \
			    [n for n in nuke.allNodes('BackdropNode') if n.name()=='Render_Info']

			if self.render_info_node:
				self.render_info_node = self.render_info_node[0]


	def _get_args(self, args):
		"""Set various arguments. These are passed to the class constructor, or
		set with environment varaibles"""

		defaults = (
			('highres_format', HIGHRES_FORMAT),
			('lowres_format',  LOWRES_FORMAT),
			('jpeg_quality',   JPEG_QUALITY),
			('version_name',   VERSION_NAME),
			('highres_output_path', HIGHRES_OUTPUT_PATH),
			('lowres_output_path',  LOWRES_OUTPUT_PATH))

		values = {}
		for key, default in defaults:
			if args[key] not in ('', None):
				values[key] = args[key]
			elif os.environ.get('NUKE_'+key.upper()) not in ('', None):
				values[key] = os.environ['NUKE_'+key.upper()]
			else:
				values[key] = default

		if self.highres_format and self.highres_output_path:
			print "WARNING: 'highres_format' is ignored when 'highres_output_path' is passed as well"
		if self.lowres_format and self.lowres_output_path:
			print "WARNING: 'lowres_format' is ignored when 'lowres_output_path' is passed as well"

		#for k, v in values
		print pprint.pformat(values)
		return values


##	def get_version(self):#, layer='main'):
##		#if not self._version:
##		print '2215: get versions'
##		self._versions = get_versions(PROJECTNAME, self.shotname)
##		if not self._versions:
##			return None
##		#versions = [v for v in self._versions if v.layer==layer]
##		versions = sorted(versions, key=lambda v: v.newest)
##		#self._version = self._versions[-1]
##		if versions:
##			return versions[-1]
##		return None

##	def apply(self, quiet=False): # do the magic
##		print '3922: apply()'
##		mainlayer = self.get_version()
##		if not mainlayer:
##			print '\n'.join(self.warnings)
##			return -18
##			#raise Exception('Could not find any render footage for shot')
##		self.set_all_reader_paths(mainlayer, quiet=quiet)
##		self.set_root_framerange()
##		self.set_writer_paths()
##		self.set_postage_stamp()
##		if SET_RENDER_INFO:
##			self.set_render_info()
##
##		if self.warnings:
##			print '\n'.join(self.warnings)
##		return True

##	@property
##	def version(self):
##		if not self._version:
##			print '2215: get versions'
##			self._versions = get_versions(PROJECTNAME, self.shotname)
##			if not self._versions:
##				return None
##			self._version = self._versions[-1]
##		return self._version

	def apply(self, quiet=False): # do the magic
		print '3922: apply()'
		all_versions = get_versions(PROJECTNAME, self.shotname)
##		if not mainlayer:
##			print '\n'.join(self.warnings)
##			return -18
##			#raise Exception('Could not find any render footage for shot')
		self.set_all_reader_paths(all_versions, quiet=quiet)
		self.set_root_framerange()
		self.set_writer_paths()
		self.set_postage_stamp()
		self.set_focus_locator()
		if SET_RENDER_INFO:
			self.set_render_info()

		if self.warnings:
			self.warnings = sorted(set(self.warnings))
			print '\n'.join(self.warnings)
			#nuke.message('\n'.join(self.warnings))
		return True


	def set_all_reader_paths(self, versions, quiet=False):
		print '7416: set_all_reader_paths()'
		# match layers to readNodes
		readnodes_by_layer = get_readnodes(by_layer=True,
		                          warnings=self.warnings, errors=self.errors)
		readnodes = {}
		for (layer, rpass), nodes in get_readnodes(by_layer=False).items():
			# fix for stupid Knutsen layer/pass system. fix on next movie
			if layer in ('fx','fix','custpom'):
				readnodes[rpass] = nodes

		layers_w_read = {}
		layers_no_read = {}
		for layer, layerversions in versions.items():
			if layer in readnodes:
				layers_w_read[layer] = [layerversions,
				                        readnodes[layer]]
			elif layer in readnodes_by_layer.keys():
				layers_w_read[layer] = [layerversions,
				                        readnodes_by_layer[layer]]
			else:
				self.warnings.append("Found no matching read node for layer '%s'" % layer)
				"""
				readnode = self.create_orphan_readnode(layer, layerversions)
				layers_w_read[layer] = [layerversions,
				                        readnode]
				"""

		for layer, (versions,readnodes_by_layer) in layers_w_read.items():
			if len(versions)>1:
				versions
			self.set_reader_paths(readnodes_by_layer[0], versions, '')

		#self.create_orphan_readnode(layers_no_read)
		"""
	def create_orphan_readnode(self, layername, versions):
		version = versions[-1]
		layer_shortname = layername.replace('custom_','').replace('fx_','').replace('fix_','')
		paste = DEEPREAD % {'layer': layername,
	                        'xpos': -235.0 -100,
	                        'ypos': -5206.0 - 100}
		nukescripts.dropData('text/plain', '''# Result: ''')
		"""

##		#for layer,
##		render_passes = version._render_passes or []
##		# some fucking bug
##		if isinstance(render_passes, basestring):
##			render_passes = [render_passes]
##
##		if 'beauty' not in render_passes and 'beauty' in version.pathXX():
##			# HACK HACK; should save beauty w render passes on version
##			render_passes.append('beauty')
##
##		# hikk hokkety; check for beauty
##		if not render_passes:
##			print '7416: set_all_reader_paths() - NO RENDER PASSES'
##			self.reset() # nothing to do here
##			if not quiet:
##				nuke.message('No footage found')
##			#self.errors.append('No footage found')
##			return
##		#render_passes = map(unicode.lower, render_passes.split(','))
##
### 2014: deprecated set_background_HACK
##
##		for passname in render_passes:
##			# todo: refactor so we have RenderPass class
##			key = ('main', passname)
##			if key not in self.readnodes:
##				key = ('master', passname)
##
##			if key not in self.readnodes:
##				self.warnings.append("No qRead node exists for layer/renderpass %s/%s" % ('main', passname))
##			else:
##				for node in self.readnodes[key]:
##					#node = self.readnodes[passname]
##					self.set_reader_paths(node, version, passname)
##
##
##		# 2014
##		# cheap id pass hack for rulletrappen goes here
##		self.cheap_idpass_hack()

# 2014: deprecated set_background_HACK

	def set_reader_paths(self, node, versions, passname):
		if node['disable'].value():
			print 'Skipping disabled node', node['name'].value()
			return
		print '-'*80
		print '8791: set_reader_paths()'
		version = versions[-1]

		# let's just assume these fuckers are exr
		path = version.pathXX('exr').replace('\\','/')

		# get list of files on disk *for now( rather than using Version
		#files = path.parent.files('*%s*exr'%passname)
##		# passfiles HACK: ONLY DO EXR
##		passfiles = {'exr': Path(version.pathXX()).parent.files('*%s*exr'%passname)}
##		#pass_files = {'ex
##		exr_tpl = passfiles['exr'][0].splitnum('#', join=True)
##		exr_tpl = exr_tpl.fslash


# disabled 2014 rulletrappen
##		# **************************************************************
##		exr_tpl, proxy_tpl = '', ''
##		if 'exr' in passfiles:
##			exr_tpl = passfiles['exr'][0].splitnum('#', join=True)
##		else:
##			self.warnings.append("No exr footage found for renderpass '%s'" % passname)
##
##		if passname=='beauty': # beauty pass has both png and exr. Other passes only exr; except id passes only png
##			if 'png' in passfiles:
##				proxy_tpl = passfiles['png'][0].splitnum('#', join=True)
##			elif 'jpeg' in passfiles:
##				proxy_tpl = passfiles['jpeg'][0].splitnum('#', join=True)
##			elif 'jpg' in passfiles:
##				proxy_tpl = passfiles['jpg'][0].splitnum('#', join=True)
##			#else:
##				self.warnings.append("No proxy (png/jpeg) found for renderpass '%s'" % passname)

		# --------------------------------------------------------------
		# get frame range from pass files
##		cut_in, cut_out = 1,1
##		for ext in ('exr', 'dpx', 'tif', 'tiff', 'png', 'jpeg', 'jpg', 'iff', 'tga'):
##			if ext in passfiles.keys():
##				cut_in  = int(Path(passfiles[ext][0]).splitnum()[1])
##				cut_out = int(Path(passfiles[ext][-1]).splitnum()[1])
##				break
##		else:
##			self.warnings.append("Couldn't figure out frame range for renderpass '%s'" % passname)
##			print self.warnings[-1]
		"""

##		if exr_tpl: #move to RenderPass class
##			cut_in = Path(passfiles['exr'][0]).splitnum(to_int=True)
##			cut_out   = Path(passfiles['exr'][-1]).splitnum(to_int=True)
##		elif 'png' in passfiles:
##			cut_in = Path(passfiles['png'][0]).splitnum(to_int=True)
##			cut_out   = Path(passfiles['png'][-1]).splitnum(to_int=True)
##		elif 'jpeg' in passfiles:
##			cut_in = Path(passfiles['jpeg'][0]).splitnum(to_int=True)
##			cut_out   = Path(passfiles['jpeg'][-1]).splitnum(to_int=True)
##		elif 'jpg' in passfiles:
##			cut_in = Path(passfiles['jpg'][0]).splitnum(to_int=True)
##			cut_out   = Path(passfiles['jpg'][-1]).splitnum(to_int=True)
		"""

		# **************************************************************

##		# use proxy if no exr
##		if not exr_tpl:
##			#self.warnings.append("No exr found for renderpass '%s'; using png/jpeg" % passname)
##			exr_tpl = proxy_tpl

		print '    node:    ', node.name()
		print '    path:    ', path
		print '    version: ', version
		for k in ['layer',
		          'source_in',
		          'source_out',
		          'length',
		          'master',
		          'oldest',
		          'newest',
		          'size',
		          'status',
		          'missing_frameranges',]:
			print '         '+k.ljust(10),version[k]
##		print '         version: ', version
##		print '         cut_in:  ', version.source_in
##		print '         cut_out: ', version.source_out

##		if self.prnt:
##			print "node('%s')['file'].setValue('%s')" % (node.name(), exr_tpl)

		node['file'].setValue(path)
		node['label'].setValue('[value q_version] [value q_renderpass]')

		node['first'].setValue(version.source_in)
		node['last'].setValue(version.source_out)
		node['origfirst'].setValue(version.source_in)
		node['origlast'].setValue(version.source_out)

		#node['q_layer'].setValue('master') # if not layername blah blah blah
		#node['q_version'].setValue(V.versionname)
##		if passname=='beauty':
##			node['proxy'].setValue(exr_tpl.replace('.exr','.png'))

##		# find id pass reader node
##		idPassReader = [n for n in nuke.allNodes('qRead') \
##	                    if n['q_renderpass'].value()=='idPass']
##		if idPassReader:
##			idPassReader = idPassReader[0]


##	def cheap_idpass_hack(self):
##		print '3431: cheap_idpass_hack()'
##
##		id_layer = self.get_version('id')
##		if id_layer:
##			readnodes = self.readnodes.get(('id','beauty'), [])
##			for read in readnodes:
##				self.set_reader_paths(read, id_layer, 'beauty')
##
##
##		setExtension_version = self.get_version('setExtension')
##		if setExtension_version:
##			passes = setExtension_version.passes
##			if 'beauty' not in passes:
##				passes.append('beauty')
##			for rpass in passes:
##				readnodes = self.readnodes.get(('setextension',rpass), [])
##				for read in readnodes:
##					self.set_reader_paths(read, setExtension_version, rpass)

# 2014: deprecated set_background_HACK
# 2014: deprecated set_id_passes_HACK


	def set_focus_locator(self):
		seq = self.seqname
		shot = self.shotname.replace('.','_')
		set_focus_locator(seq, shot)



	def print_all(self):
		print 'root.first_frame', nuke.root().knob('first_frame').value()
		print 'root.last_frame', nuke.root().knob('first_frame').value()

		for n in self.readnodes.values():
			print '\nReadNode', n.name()
			for k in ('name', 'file', 'proxy', 'first', 'last', 'origfirst',
					  'origlast', 'q_renderpass', 'q_version', 'label', 'postage_stamp'):
				print '\t%s%s' % (k.ljust(20,'.'), n[k].value())

		#writenodes = dict([ (n.name(), n) for n in nuke.allNodes('Write')])
		for w in nuke.allNodes('Write'):
			print '\nWriteNode:', w.name()
			for k in ('file', 'file_type'):
				print '\t%s%s' % (k.ljust(20,'.'), w[k].value())


	def set_postage_stamp(self):
		'''Disable postage_stamp on all readNodes with no footage'''
		readnodes = nuke.allNodes('qRead')
		readnodes.extend(nuke.allNodes('Read'))
		for node in readnodes:
			node['postage_stamp'].setValue(node['file'].value()!='')


	def set_root_framerange(self):
		master = self.get_master()
		if not master:
			print Exception('Master not found')
			return
		start, end = master[0]['first'].value(), master[0]['last'].value()
		nuke.root().knob('first_frame').setValue(start)
		nuke.root().knob('last_frame').setValue(end)


	if SET_RENDER_INFO:
		def set_render_info(self):
			if self.render_info_node:
				#prinxt "render_info_node: '%s.%s' (%i)" %(self.render_info_node.name(),self.render_info_node['label'], len(self.version.summary))
				self.render_info_node.knob('label').setValue(self.version.summary)
			else:
				print "MISSING render_info_node: '%s' (%i)" %(self.render_info_node, len(self.version.summary))


	def get_master(self):
		'''Returns the master qReadNode - the *main* render layer.
		(beauty pass for Pelle, animation layer for Solan)'''
		return self.readnodes.get(('main', 'beauty'))
##		if self.projectname=='pelle2':
##			return self.readnodes.get('beauty')
##		else:
##			return self.readnodes.get('animation')



	def get_output_paths(self):
		print '9230: get_output_paths()'
		path_highres = self.highres_output_path \
			or self.projectpaths.get('image_sequence_comp',
				                     version=self.version_name,
				                     format=self.highres_format)

		path_lowres = self.lowres_output_path \
			or self.projectpaths.get('image_sequence_comp',
				                     version=self.version_name,
				                     format=self.lowres_format)
		print '9231: get_output_paths()', path_highres
		print '9232: get_output_paths()', path_lowres
		return path_highres, path_lowres


	def set_writer_paths(self):
		path_highres, path_lowres = self.get_output_paths()

		writenodes = dict((n.name(), n) for n in nuke.allNodes('Write'))
		write_master = writenodes.get('qWrite_master')
		write_lowres = writenodes.get('qWrite_lowres')

		if not (write_master or write_lowres):
			nuke.ask('Must have two writenodes named qWrite_master and qWrite_lowres')

		if self.prnt:
			print "node('%s')['file'].setValue('%s')" % (write_master.name(), path_highres)

		write_master['file'].setValue(path_highres)
		write_master['file_type'].setValue(self.highres_format)
		write_master['beforeRender'].setValue("qnuke.create_output_dir('%s')" % path_highres)

		write_lowres['file'].setValue(path_lowres)
		write_lowres['file_type'].setValue(self.lowres_format)
		if self.lowres_format=='jpeg':
			write_lowres['_jpeg_quality'].setValue(self.jpeg_quality) # yes, this starts with underscore in nuke
		write_lowres['beforeRender'].setValue("qnuke.create_output_dir('%s')" % path_lowres)

		try:
			write_exr = writenodes.get('qWrite_EXR_master')
			write_tiff = writenodes.get('qWrite_Tiff_lowres')
			write_exr['file'].setValue(path_highres.replace('.dpx', '.exr'))
			write_tiff['file'].setValue(path_lowres.replace('.jpeg', '.tiff'))
			write_tiff['file_type'].setValue('tiff')
			write_tiff['datatype'].setValue('16 bit')
			write_tiff['compression'].setValue('LZW')
		except:
			pass
		return path_highres


	def reset(self):
		for node in get_readnodes(as_list=True):
			node['file'].setValue('')
			node['proxy'].setValue('')
			node['label'].setValue('')

			node['first'].setValue(1)
			node['last'].setValue(1)
			node['origfirst'].setValue(1)
			node['origlast'].setValue(1)
			node['q_version'].setValue('')
			node['postage_stamp'].setValue(False)

		nuke.root().knob('first_frame').setValue(1)
		nuke.root().knob('last_frame').setValue(1)

		if SET_RENDER_INFO and self.render_info_node:
			self.render_info_node['label'].setValue('')

		for writeNode in get_writenodes().values():
			writeNode['file'].setValue('')
			writeNode['file_type'].setValue('exr')
			writeNode['beforeRender'].setValue('')


##	def _get_imseq_class(self):
##		if self.projectname=='solan':
##			raise ValueError('Cannot use this class with Solan shots')
##		else:
##			import qshot.projectpaths.projectpaths as projectpaths
##			return projectpaths.GetImageSequence(self.projectname, self.seqname,
##						                         self.shotname, step='light')

	def _get_projectpaths_class(self):
		if self.projectname=='solan':
			raise ValueError('Cannot use this class with Solan shots')
		else:
			import qshot.projectpaths.projectpaths as projectpaths
			return projectpaths.ProjectPaths(self.projectname, self.seqname, self.shotname)


def get_readnodes(as_list=False, by_layer=False, warnings=None, errors=None): # todo: key by passname AND custom; id passes have same passname. key by layer as well?
	'''Get list of qReadNode nodes in scene, arrange them by renderpass'''
	import wing;wing.Ensure()
	warnings = warnings or []
	errors = errors or []
	nodes = {}
	#if disabled:
	readnodes = nuke.allNodes('Read') + nuke.allNodes('qRead') + nuke.allNodes('DeepRead')
##	else:
##		readnodes = [n for n in nuke.allNodes('qRead') \
##		             if not n['disable'].value()]

	nodelist = []
	for n in readnodes:
		if 'q_layer' not in [x.name() for x in n.allKnobs()]:
			warnings.append(('Node %s has no layer/pass knobs, and so will '
			                 'not work with Qread') % n.name())
		else:
			key = (n['q_layer'].value().lower(), n['q_renderpass'].value().lower())
			if by_layer:
				key = n['q_layer'].value().lower()
			nodes.setdefault(key, [])
			nodes[key].append(n)
			nodelist.append(n)
	#nodes = dict([(n['q_renderpass'].value().lower(), n) for n in nodes])
	print '8975: get_readnodes() - readNodes:',nodes.keys()
	if as_list:
		return nodelist
	return nodes


def get_writenodes():
	nodes = nuke.allNodes('Write')
	nodes = dict([(n['name'].value().lower(), n) for n in nodes])
	print '3921: get_writenodes() - readNodes:',nodes.keys()
	return nodes


def get_versions(projectname, shotname, as_list=False):
	import qshot.sql.model as m
	import qshot.sql.helpers as sqh
	query = m.Version.query()\
                        .filter(m.Version.projectname==projectname,
                                m.Version.step=='render',
                                m.or_(~m.Version.status.in_(['purge','purged','omt']),
	                                 m.Version.status==None),
                                m.Version.code.like(shotname+'%'))\
                        .order_by(m.Version.newest)
	print '\n'+'='*80
	sqh.print_query(query)
	versions = query.all()
	versions = sorted(versions, key=lambda v: v.newest)
	print 'SQL RESULT: %s\n%s\n' % (versions, '='*80)

	if as_list:
		return versions

	version_dict = {}
	for v in versions:
		version_dict.setdefault(v.layer, [])
		version_dict[v.layer].append(v)
	return version_dict

# 2014 disabled
##def set_denoise_framerange():
##	print '[qread] - set_denoise_framerange()'
##	if NUKE_SKIP_QREAD:
##		print '[qread] - ABORT set_denoise_framerange()'
##
##	readNode = nuke.allNodes('Read')[0]
##	readNode['first'].setValue(int(os.environ['NUKE_STARTFRAME']))
##	readNode['last'].setValue(int(os.environ['NUKE_ENDFRAME']))
##	print '[qread] - Set framerange: %s-%s' % (os.environ['NUKE_STARTFRAME'], os.environ['NUKE_ENDFRAME'])

def set_focus_locator(seq, shot, warnings=None, errors=None):
	"""Import the camera focus locator/camera data.
	Possibly project specific - this one works with Knutsen"""
	print 'FOKKING NUKE WHORE'
	warnings = warnings or []
	errors = errors or []
	path_axis = ('N:/knutsen/footage/{seq}/anim/cache/{seq}_focus/{shot}/'
                  'focus_loc/l_focus_{shot}.abc').format(**locals())

	path_camera = 'N:/knutsen/footage/{seq}/anim/cache/{seq}_anim/camera_{seq}_anim.fbx'.format(**locals())

	def nodeCheck(nodeType, nodes):
		if not nodes:
			nuke.message('No '+nodeType)
		elif len(nodes)>1:
			nuke.message('Too many '+nodeType)
		else:
			return True

	axisNodes = nuke.allNodes('Axis2')
	if nodeCheck('Axis2', axisNodes):
		axisNodes[0]['file'].setValue(path_axis)

	cameraNodes = nuke.allNodes('Camera2')
	if nodeCheck('Camera2', cameraNodes):
		cameraNodes[0]['file'].setValue(path_camera)
		#try:
		cameraName = shot[7:].replace('_0','')
		cameraNodes[0]['fbx_node_name'].setValue(str(cameraName)+'_cam')
		#except Exception as err



DEEPREAD = """
set cut_paste_input [stack 0]
version 9.0 v4
DeepRead {
   inputs 0
   format "1440 778 0 0 1440 778 1 "
   origset true
   name DeepRead_%(layer)s
   selected true
   xpos %(xpos)s
   ypos %(ypos)s
   addUserKnob {20 User}
   addUserKnob {26 q_divider l "Qshot Path Template"}
   addUserKnob {1 q_layer l layer}
   q_layer "%(layer)s"
   addUserKnob {1 q_renderpass l renderpass}
   q_renderpass beauty
   addUserKnob {1 q_version l version}
   addUserKnob {1 q_custom l Custom}
   addUserKnob {22 q_clear_paths l "Clear Paths" T "\"\"\" \nfor knob in \[kn for kn in nuke.thisNode().allKnobs() \\\nif kn.name().startswith('q_') and kn.name()!='q_custom']:\nknob.setValue('')\n\"\"\"\nnuke.thisNode().knob('file').setValue('')\nnuke.thisNode().knob('proxy').setValue('')\n#nuke.thisNode().knob('q_layer').setValue('')\n#nuke.thisNode().knob('q_version').setValue('')\n#nuke.thisNode().knob('q_footage_loaded').setValue(0)" +STARTLINE}
   addUserKnob {22 ClearTemplatefields l "Clear Template" -STARTLINE T "nuke.thisNode().knob('q_layer').setValue('')\nnuke.thisNode().knob('q_version').setValue('')\nnuke.thisNode().knob('q_custom').setValue('')\nnuke.thisNode().knob('q_renderpass').setValue('')\n#nuke.thisNode().knob('q_footage_loaded').setValue(0)"}
}"""

READ = """
set cut_paste_input [stack 0]
version 9.0 v4
Read {
   inputs 0
   format "1440 778 0 0 1440 778 1 "
   origset true
   name Read_%(layer)s
   selected true
   xpos -604
   ypos -4287
   postage_stamp false
   addUserKnob {20 User}
   addUserKnob {26 q_divider l "Qshot Path Template"}
   addUserKnob {1 q_layer l layer}
   q_layer %(layer)s
   addUserKnob {1 q_renderpass l renderpass}
   q_renderpass beauty
   addUserKnob {1 q_version l version}
   addUserKnob {1 q_custom l Custom}
   addUserKnob {22 q_clear_paths l "Clear Paths" T "\"\"\" \nfor knob in \[kn for kn in nuke.thisNode().allKnobs() \\\nif kn.name().startswith('q_') and kn.name()!='q_custom']:\nknob.setValue('')\n\"\"\"\nnuke.thisNode().knob('file').setValue('')\nnuke.thisNode().knob('proxy').setValue('')\n#nuke.thisNode().knob('q_layer').setValue('')\n#nuke.thisNode().knob('q_version').setValue('')\n#nuke.thisNode().knob('q_footage_loaded').setValue(0)" +STARTLINE}
   addUserKnob {22 ClearTemplatefields l "Clear Template" -STARTLINE T "nuke.thisNode().knob('q_layer').setValue('')\nnuke.thisNode().knob('q_version').setValue('')\nnuke.thisNode().knob('q_custom').setValue('')\nnuke.thisNode().knob('q_renderpass').setValue('')\n#nuke.thisNode().knob('q_footage_loaded').setValue(0)"}
}
"""


if __name__=='__main__':
	qread = Qread(**{'lazy': True, 'seqname': u'q001.0', 'highres_format': '', 'prnt': False,
	                 'shotname': u'q001.0_s001.0', 'highres_output_path': '', 'lowres_output_path': '',
	                 'version': None, 'jpeg_quality': None, 'lowres_format': '', 'version_name': '',
	                 'projectname': PROJECTNAME})
	qread.set_all_reader_paths()
	output_paths = qread.get_output_paths()
	readnodes = qread.get_readnodes()
	writenodes = qread.get_writenodes()
	master = qread.get_master()
	qread.print_all()

	master

##if __name__=='__main__':
##	read = Qread(seqname = 'q036.0',
##		         shotname = 'q036.0_s001.0')
##	read.apply()
##
##	assert read.nodes['background']['file'].value() ==\
##		   'N:/pelle2/footage/q036.0/shots/q036.0_s001.0/output_render/2012-08-10_09.15/q036.0_s001.0-background.#.exr'
##
##	read = Qread(seqname = 'q034.0',
##		         shotname = 'q034.0_s014.0')
##	read.apply()
##
##	assert read.nodes['background']['file'].value() ==\
##		   'N:/pelle2/footage/q036.0/shots/q036.0_s001.0/output_render/2012-08-10_09.15/q036.0_s001.0-background.#.exr'

'''
import nuke


def duplicate_node(node, to_file = None):
    """Slightly convoluted but reliable(?) way duplicate a node, using
    the same functionality as the regular copy and paste.

    Could almost be done tidily by doing:

    for knobname in src_node.knobs():
        value = src_node[knobname].toScript()
        new_node[knobname].fromScript(value)

    ..but this lacks some subtly like handling custom knobs

    to_file can be set to a string, and the node will be written to a
    file instead of duplicated in the tree
    """

    # Store selection
    orig_selection = nuke.selectedNodes()

    # Select only the target node
    [n.setSelected(False) for n in nuke.selectedNodes()]
    node.setSelected(True)

    # If writing to a file, do that, restore the selection and return
    if to_file is not None:
        nuke.nodeCopy(to_file)
        [n.setSelected(False) for n in orig_selection]
        return


    # Copy the selected node and clear selection again
    nuke.nodeCopy("%clipboard%")
    node.setSelected(False)

    if to_file is None:
        # If not writing to a file, call paste function, and the new node
        # becomes the selected
        nuke.nodePaste("%clipboard%")
        new_node = nuke.selectedNode()

    # Restore original selection
    [n.setSelected(False) for n in nuke.selectedNodes()] # Deselect all
    [n.setSelected(True) for n in orig_selection] # Select originally selected

    return new_node


fx_node = [n for n in nuke.allNodes() if n.name()=='DeepRead_fx']
fix_node = [n for n in nuke.allNodes() if n.name()=='DeepRead_fix']
custom_node = [n for n in nuke.allNodes() if n.name()=='DeepRead_fix']

duplicate_node(nuke.selectedNode())
'''