from __future__ import print_function
from qshot.qsix import reload
raise DeprecationWarning('This is the old, deprecated version of QRead!')

"""
Auto load 3d footage into a Nuke template file. Used on Pelle 2, Knutsen,
Kongsberg etc. *Not* used on stop motion.
"""
import os
DEV = os.getenv('USER', os.getenv('USERNAME')) == 'jo'

def wing():
	if DEV:
		from qshot.lib.debug import wing
		wing()

import qshot.loggers as _loggers
debug = _loggers.getLogger('qread').debug

def debug(x):
	print(x)

PROJECTNAME = 666
SET_RENDER_INFO = False

import time
TM = time.time()
import os, sys

import pprint

if 'nuke' in sys.executable.lower():
	import nuke
else:
	from qnuke.startup._nuke_placeholder import nuke

from hacks import get_projectname, get_shotname, get_seqname
from qshot.lib.qpath import Path
# ------------------------------------------------------------------------------

USERNAME = os.environ.get('USER', os.environ.get('USERNAME'))
NUKE_SKIP_QREAD = os.environ.get('NUKE_SKIP_QREAD', USERNAME=='qube')

print('-'*80)
print('[qread] - USERNAME:', USERNAME)
print('[qread] - env var NUKE_SKIP_QREAD:',os.environ.get('NUKE_SKIP_QREAD'))
print('[qread] - NUKE_SKIP_QREAD:', NUKE_SKIP_QREAD)
print('-'*80)
# ------------------------------------------------------------------------------

# Defaults - move to global/project config
HIGHRES_FORMAT = 'exr'
LOWRES_FORMAT  = 'jpg'
JPEG_QUALITY   = 0.95
VERSION_NAME   = 'v001'
HIGHRES_OUTPUT_PATH = ''
LOWRES_OUTPUT_PATH  = ''

# todo: Config for compable steps (render, color2d)
# todo: Template readnodes should include step as well (render, color2d)
#       Maybe we want to load stuff that isnt actually render


class DataLoader(object):
	import qshot.sql.model as m
	import qshot.sql.helpers as sqh

	def get_sequences(self, projectname):
		m = self.m
		return m.Sequence.find(
		    m.Sequence.projectname==projectname,
		    m.Sequence.code.notlike('x%'))

	def get_shots(self, projectname, seqname):
		m, sqh = self.m, self.sqh
		shots = m.Shot.query().filter(m.Shot.projectname==projectname,
		                              m.Shot.status!='omt',
		                              m.Shot.seqname==seqname)
		return shots.all()

	def get_versions(self, projectname, shotname, as_list=False):
		"""Fetch all versions for given shot from database. Return dict with lists
		of versions keyed by layer"""
		m, sqh = self.m, self.sqh
		debug('')
		query = m.Version.query()\
			                .filter(m.Version.projectname==projectname,
			                        m.Version.step.in_(['render','color2d','light']),
			                        m.or_(~m.Version.status.in_(['purge','purged','omt']),
			                               m.Version.status==None),
			                        m.Version.code.like(shotname+'%'))\
			                .order_by(m.Version.newest)
		print('\n'+'='*80)
		sqh.print_query(query)
		versions = query.all()
		versions = sorted(versions, key=lambda v: v.newest)
		print('SQL RESULT: %s\n%s\n' % (versions, '='*80))

		if as_list:
			return versions

		version_dict = {}
		for v in versions:
			version_dict.setdefault(v.layer, [])
			version_dict[v.layer].append(v)
		return version_dict

	def get_versions2(self, projectname, shotname, steps, as_list=False):
		m, sqh = self.m, self.sqh
		debug('')
		shot = m.Shot.find_one(m.Shot.projectname==projectname,
		                       m.Shot.code==shotname)
		query = m.Version.query()\
			                .filter(m.Version.step.in_(steps),
			                        m.or_(~m.Version.status.in_(['purge','purged','omt']),
			                               m.Version.status==None),
			                        m.Version.shot_id==shot.id)\
			                .order_by(m.Version.newest)
		print('\n'+'='*80)
		sqh.print_query(query)
		versions = query.all()
		versions = sorted(versions, key=lambda v: v.newest)
		print('SQL RESULT: %s\n%s\n' % (versions, '='*80))

		if as_list:
			return versions

		version_dict = {}
		for v in versions:
			version_dict.setdefault(v.step, {})
			version_dict[v.step].setdefault(v.layer, [])
			version_dict[v.step][v.layer].append(v)
		return version_dict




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
		debug('')
		args = locals().copy()
		del(args['self'])
		print('\n%s\nQread(**%s)' % ('.'*80, args))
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

		# instance the data loader. This is only used to get the versions
		self.loader = DataLoader()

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
		debug('')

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
			print("WARNING: 'highres_format' is ignored when 'highres_output_path' is passed as well")
		if self.lowres_format and self.lowres_output_path:
			print("WARNING: 'lowres_format' is ignored when 'lowres_output_path' is passed as well")

		#for k, v in values
		print(pprint.pformat(values))
		return values


	def apply(self, quiet=False): # do the magic
		debug('APPLY')
		print('3922: apply()')
		#all_steps = any([x[0].startswith('STEP') for x in get_readnodes(
		all_versions = self.loader.get_versions(self.projectname, self.shotname)
		self.set_all_reader_paths(all_versions, quiet=quiet)
		self.set_root_framerange()
		self.set_writer_paths()
		self.set_postage_stamp()
		self.set_focus_locator()
		if SET_RENDER_INFO:
			self.set_render_info()

		if self.warnings:
			self.warnings = sorted(set(self.warnings))
			print('\n'.join(self.warnings))
			#nuke.message('\n'.join(self.warnings))
		return True


	def set_all_reader_paths(self, versions, quiet=False):
		debug('set_all_reader_paths')
		# match layers to readNodes

		"""
		readnodes - dict keyed by layer/renderpass:

		{('main', 'background'): [<qRead_Background at 0x00000000468F18B0>],
		 ('main', 'color_aov'): [<qRead_Color at 0x00000000468F1750>]
		 ('outline', 'outline'): [<qRead_Outline_Modo at 0x00000000468F1870>]} etc
		 """
		readnodes = get_readnodes(by_layer=False,
		                          warnings=self.warnings,
		                          errors=self.errors)
		custom_readnodes = {}

		if self.projectname=='knerten4':
			def knerten_special_hack():
				# Knerten hack - will be implemented on all
				# Get all versions, so that we can load anim and cache
				all_versions = self.loader.get_versions2(self.projectname, self.shotname,
					                                     ['anim','cache_anim', 'render', 'shoot'])
				# mod readnodes
				readnodes2 = {}
				for key, nodes in readnodes.items():
					if key[0].startswith('STEP'):
						step = key[0].split(':')[1].split('/')[0]
						layer = key[0].split('/')[1]
					else:
						step = 'render'
						layer = key[0]
					readnodes2.setdefault(step, {})
					readnodes2[step].setdefault(layer, {})
					readnodes2[step][layer][key[1]] = nodes

				for step, nodes in readnodes2.items():
					if step=='cache_anim':
						self.set_reader_paths(nodes['main']['beauty'][0], all_versions['cache_anim']['main'], 'beauty')
					elif step=='anim':
						self.set_reader_paths(nodes['main']['beauty'][0], all_versions['anim']['main'], 'beauty')
					elif step=='shoot':
						self.set_reader_paths(nodes['master']['beauty'][0], all_versions['shoot']['master'], 'master')


				import qshot.projects.knerten4.overrides_nuke as overrides
				reload(overrides) # ok
				overrides.onScriptLoad(quiet=True)
			knerten_special_hack()		# versions are lists, keyed by layer
		# Just use the last one in each list - todo: use Master attr
		#layerVersions = []

		# for version, look for corresponding read nodes and try to load them
		# each layer, try to load any existing layer node with each pass
		for (layer, rpass), nodes in readnodes.items():
			# Stupid fix for stupid Knutsen layer/pass system
			if layer in ('fx','fix','custom'):
				readnodes[rpass] = nodes

		layers_w_read = {}
		layers_no_read = []
		for layer, layerVersions in versions.items():
			layer = layer.lower() # eg 'main'
			passes =  layerVersions[-1].passes or ['beauty']
			if 'beauty' not in passes:
				passes = passes[:]
				passes.append('beauty')

			for rpass in passes:
				read = readnodes.get((layer, rpass))
				if read:
					layers_w_read[(layer, rpass)] = [layerVersions, read]
				else:
					layers_no_read.append(layerVersions)
					print("Found no matching read node for layer/pass '%s/%s'" % (layer, rpass))
					self.warnings.append("Found no matching read node for layer/pass '%s/%s'" % (layer, rpass))

		for (layer, rpass), (layerVersions, reads) in layers_w_read.items():
			for read in reads:
				self.set_reader_paths(read, layerVersions, rpass)

##
##			if layer in readnodes:
##				layers_w_read[layer] = [layerVersions, readnodes[layer]]
##			elif layer in readnodes_by_layer.keys():
##				layers_w_read[layer] = [layerVersions, readnodes_by_layer[layer]]
##			else:
##				customRead = self.create_orphan_readnode(layer, layerVersions)
##				if customRead:
##					layers_w_read[layer] = [layerVersions, [customRead]]
##				else:
##					self.warnings.append("Found no matching read node for layer '%s'" % layer)
##
##		for layer, (versions,readnodes_by_layer) in layers_w_read.items():
##			if len(versions)>1:
##				versions
##			#for readNode in readnodes_by_layer
##			self.set_reader_paths(readnodes_by_layer[0], versions, '')
##
##		#self.create_orphan_readnode(layers_no_read)

	customNodesPositions = {
	   'custom': [],
	   'fix': [],
	   'fx': []}

	def create_orphan_readnode(self, layername, versions):
		debug('create_orphan_readnode '+layername)
		customLayer = layername.split('_')[0]
		#tplReads = [node[0] for xy, node in get_readnodes().items() if xy[0]==customLayer]
		templateReadNode = [n for n in nuke.allNodes('DeepRead')\
		                    if n.name()=='template_read_'+customLayer]
		if templateReadNode:
			[n.setSelected(False) for n in nuke.selectedNodes()]
			templateReadNode[0].setSelected(True)

			readNode = duplicate_node(templateReadNode[0])
			readNode['disable'].setValue(0)
			readNode.setName('DeepRead_'+layername)
			readNode['q_renderpass'].setValue('_'.join(layername.split('_')[1:]))
			# position new node
			if not self.customNodesPositions[customLayer]:
				ypos = templateReadNode[0].ypos() + 50
				self.customNodesPositions[customLayer].append(ypos)
			else:
				ypos = self.customNodesPositions[customLayer][-1] + 60
				self.customNodesPositions[customLayer].append(ypos)
			readNode.setXpos(templateReadNode[0].xpos())
			readNode.setYpos(ypos)

			backdropNode = [n for n in nuke.allNodes() if n.name()=='BackdropNode_custom']
			if backdropNode:
				backdropNode[0]['tile_color'].setValue(2107865087)
			return readNode

##		version = versions[-1]a
##		layer_shortname = layername.replace('custom_','').replace('fx_','').replace('fix_','')
##		paste = DEEPREAD % {'layer': layername,
##	                        'xpos': -235.0 -100,
##	                        'ypos': -5206.0 - 100}
##		nukescripts.dropData('text/plain', '''# Result: ''')


	def set_reader_paths(self, node, versions, rpass):#, passname):
		debug("set_reader_paths <%s> '%s' '%s'" % (node.name(), versions[0].code, rpass))
		if node['disable'].value():
			print('Skipping disabled node', node['name'].value())
			return
		print('-'*80)
		print('8791: set_reader_paths()')
		version = versions[-1]

		# let's just assume these fuckers are exr - THIS USES OLD SHIT COCKSUCKER BAAAAAD CODE


		path = version.pathXX(fullres=True).replace('\\','/')
		if path.endswith('.%s'):
			path = path.replace('.%s', '.'+version._filetypes)
		# kongsberg hack hack hack
		path = path.replace('-beauty', '-'+rpass)

		print('    node:    ', node.name())
		print('    path:    ', path)
		print('    version: ', version)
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
			print('         '+k.ljust(10),version[k])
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


	def set_focus_locator(self):
		debug('')
		set_focus_locator(self.projectname, self.seqname, self.shotname)


	def set_postage_stamp(self):
		'''Disable postage_stamp on all readNodes with no footage'''
		debug('')
		readnodes = nuke.allNodes('qRead')
		readnodes.extend(nuke.allNodes('Read'))
		for node in readnodes:
			node['postage_stamp'].setValue(node['file'].value()!='')


	def set_root_framerange(self):
		debug('')
		master = self.get_master()
		if not master:
			print(Exception('Master not found'))
			return
		start, end = master[0]['first'].value(), master[0]['last'].value()
		nuke.root().knob('first_frame').setValue(start)
		nuke.root().knob('last_frame').setValue(end)


	if SET_RENDER_INFO:
		def set_render_info(self):
			debug('')
			if self.render_info_node:
				#prinxt "render_info_node: '%s.%s' (%i)" %(self.render_info_node.name(),self.render_info_node['label'], len(self.version.summary))
				self.render_info_node.knob('label').setValue(self.version.summary)
			else:
				print("MISSING render_info_node: '%s' (%i)" %(self.render_info_node, len(self.version.summary)))


	def get_master(self):
		'''Returns the master qReadNode - the *main* render layer.
		(beauty pass for Pelle, animation layer for Solan)'''
		debug('')
		return self.readnodes.get(('main', 'beauty'))


	def get_output_paths(self):
		debug('')
		print('9230: get_output_paths()')
		path_highres = self.highres_output_path \
			or self.projectpaths.get('image_sequence_comp',
				                     version=self.version_name,
				                     format=self.highres_format)

		path_lowres = self.lowres_output_path \
			or self.projectpaths.get('image_sequence_comp',
				                     version=self.version_name,
				                     format=self.lowres_format)
		print('9231: get_output_paths()', path_highres)
		print('9232: get_output_paths()', path_lowres)
		return path_highres, path_lowres


	def set_writer_paths(self):
		debug('')
		wing()
		path_highres, path_lowres = self.get_output_paths()

		writenodes = dict((n.name(), n) for n in nuke.allNodes('Write'))
		write_master = writenodes.get('qWrite_master')
		write_lowres = writenodes.get('qWrite_lowres')

		if not (write_master or write_lowres):
			nuke.ask('Must have two writenodes named qWrite_master and qWrite_lowres')

		if self.prnt and write_master:
			print("node('%s')['file'].setValue('%s')" % (write_master.name(), path_highres))

		if 'elias' in path_highres:
			# fix stupid name later
			path_highres = path_highres.replace('.dpx','.exr')
		write_master['file'].setValue(path_highres)
		write_master['file_type'].setValue(self.highres_format)
		write_master['beforeRender'].setValue("qnuke.create_output_dir('%s')" % path_highres)

		write_lowres['file'].setValue(path_lowres)
		write_lowres['file_type'].setValue(self.lowres_format)
		if self.lowres_format in ('jpeg','jpg'):
			try:
				write_lowres['_jpeg_quality'].setValue(self.jpeg_quality) # yes, this starts with underscore in nuke
			except:
				pass
		write_lowres['beforeRender'].setValue("qnuke.create_output_dir('%s')" % path_lowres)

		#try:
		#	write_exr = writenodes.get('qWrite_EXR_master')
		#	write_tiff = writenodes.get('qWrite_Tiff_lowres')
		#	write_exr['file'].setValue(path_highres.replace('.dpx', '.exr'))
		#	write_tiff['file'].setValue(path_lowres.replace('.jpeg', '.tiff'))
		#	write_tiff['file_type'].setValue('tiff')
		#	write_tiff['datatype'].setValue('16 bit')
		#	write_tiff['compression'].setValue('LZW')
		#except:
		#	pass
		return path_highres


	def reset(self):
		debug('')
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


	def _get_projectpaths_class(self):
		debug('')
		if self.projectname=='solan':
			raise ValueError('Cannot use this class with Solan shots')
		else:
			import qshot.projectpaths.projectpaths as projectpaths
			return projectpaths.ProjectPaths(self.projectname, self.seqname, self.shotname)


	def print_all(self):
		debug('')
		print('root.first_frame', nuke.root().knob('first_frame').value())
		print('root.last_frame', nuke.root().knob('first_frame').value())

		for n in self.readnodes.values():
			print('\nReadNode', n.name())
			for k in ('name', 'file', 'proxy', 'first', 'last', 'origfirst',
					  'origlast', 'q_renderpass', 'q_version', 'label', 'postage_stamp'):
				print('\t%s%s' % (k.ljust(20,'.'), n[k].value()))

		#writenodes = dict([ (n.name(), n) for n in nuke.allNodes('Write')])
		for w in nuke.allNodes('Write'):
			print('\nWriteNode:', w.name())
			for k in ('file', 'file_type'):
				print('\t%s%s' % (k.ljust(20,'.'), w[k].value()))


def get_readnodes(as_list=False, by_layer=False, warnings=None, errors=None): # todo: key by passname AND custom; id passes have same passname. key by layer as well?
	'''Get list of qReadNode nodes in scene, arrange them by renderpass'''
	debug('')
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
			if 'q_step' in [x.name() for x in n.allKnobs()]:
				step_layer = 'STEP:%s/%s' % (n['q_step'].value().lower(),
				                           n['q_layer'].value().lower())
				key = (step_layer, n['q_renderpass'].value().lower())
				if by_layer:
					raise NotImplemented('step/layer')
			else:
				key = (n['q_layer'].value().lower(), n['q_renderpass'].value().lower())
				if by_layer:
					key = n['q_layer'].value().lower()

			nodes.setdefault(key, [])
			nodes[key].append(n)
			nodelist.append(n)

	#nodes = dict([(n['q_renderpass'].value().lower(), n) for n in nodes])
	print('8975: get_readnodes() - readNodes:',list(nodes.keys()))
	if as_list:
		return nodelist
	return nodes


def get_writenodes():
	debug('')
	nodes = nuke.allNodes('Write')
	nodes = dict([(n['name'].value().lower(), n) for n in nodes])
	print('3921: get_writenodes() - readNodes:',list(nodes.keys()))
	return nodes


def set_focus_locator(projectname, seq, shot, warnings=None, errors=None):
	"""Import the camera focus locator/camera data.
	Possibly project specific - this one works with Knutsen"""
	debug('')
	warnings = warnings or []
	errors = errors or []

##	path_axis = ('N:/knutsen/footage/{seq}/anim/cache/{seq}_focus/{shot}/'
##                  'focus_loc/l_focus_{shot}.abc').format(**locals())
##
##	path_camera = 'N:/knutsen/footage/{seq}/anim/cache/{seq}_anim/camera_{seq}_anim.fbx'.format(**locals())

	# KONGSBERG HACK
	path_axis = ''
	path_camera = 'P:/kongsberg_ics/footage/{seq}/anim/cache/camera_{shot}_anim.fbx'.format(**locals())
	path_camera = 'N:/{projectname}/footage/{seq}/anim/cache/{seq}_anim/{shot}/camera.abc'.format(**locals())
	if not Path(path_camera).exists():
		path_camera = 'P:/{projectname}/footage/{seq}/anim/cache/{seq}_anim/{shot}/camera.abc'.format(**locals())
	if not Path(path_camera).exists():
		print('Could not find camera file: [P-N]%s' % path_camera.split(':')[1])
		return

	def nodeCheck(nodeType, nodes):
		if not nodes:
			nuke.message('No '+nodeType)
		elif len(nodes)>1:
			nuke.message('Too many '+nodeType)
		else:
			return True

	if path_axis:
		axisNodes = [n for n in nuke.allNodes('Axis2') if not n['disable'].value()]
		#if nodeCheck('Axis2', axisNodes):
		axisNodes[-1]['file'].setValue(path_axis)

	cameraNodes = [n for n in nuke.allNodes('Camera2') if not n['disable'].value()]
	if nodeCheck('Camera2', cameraNodes):
		cameraNodes[0]['file'].setValue(path_camera)
		#fbx_node_name = shot[7:].replace('_0','')
		#print 'SET FBX CAMERA', fbx_node_name
		#cameraNodes[0]['fbx_node_name'].setValue(str(fbx_node_name))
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



def duplicate_node(node, to_file = None):
	"""Slightly convoluted but reliable(?) way to eduplicate a node, using
	the same functionality as the regular copy and paste.

	Could almost be done tidily by doing:

	for knobname in src_node.knobs():
	    value = src_node[knobname].toScript()
	    new_node[knobname].fromScript(value)

	..but this lacks some subtly like handling custom knobs

	to_file can be set to a string, and the node will be written to a
	file instead of duplicated in the tree
	"""
	debug('')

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


### ------------------------------------------------------------------------------
### whatever, dude. just get it to work, fix later
##
##def get_projectname():
##	'''Returns project name. Uses environment variable if ``NUKE_PROJECTNAME``
##	is set. Otherwise, extracts name from current Nuke file's path.'''
##	if os.getenv('NUKE_PROJECTNAME'):
##		return os.getenv('NUKE_PROJECTNAME')
##	else:
##		try:
##			return nuke.root()['name'].value().split('/')[1]
##		except:
##			return ''
##
##
##def get_seqname():
##	'''Returns sequence name. Uses environment variable if ``NUKE_SEQNAME``
##	is set. Otherwise, extracts name from current Nuke file's path.'''
##	if os.getenv('NUKE_SEQNAME'):
##		return os.getenv('NUKE_SEQNAME')
##	else:
##		try:
##			pth = nuke.root()['name'].value()
##			filename = os.path.basename(pth)
##			return filename.split('_')[0]
##		except:
##			return ''
##
##
##def get_shotname():
##	'''Returns shot name. Uses environment variable if ``NUKE_SHOTNAME``
##	is set. Otherwise, extracts name from current Nuke file's path.'''
##	if os.getenv('NUKE_SHOTNAME'):
##		return os.getenv('NUKE_SHOTNAME')
##	else:
##		try:
##			pth = nuke.root()['name'].value()
##			filename = os.path.basename(pth)
##			chunks = filename.split('_')
##			return '%s_%s' % (chunks[0], chunks[1])
##		except:
##			return ''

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
