"""
TODO:
 - Separate RenderPass class
 - self.readnodes list, not keys (cant key id passes by passname)
 - Move backgroundPass detection to ProjectPaths
 - Always consider bgPass as a layer?

This whole thing works fine, but I don't understand it.


"""

import time
TM = time.time()
import os, sys

import pprint


if os.name=='posix':
	sys.path.append('/home/joju/Documents/qscripts_jj/qscripts/')
	sys.path.append('/home/joju/Documents/qscripts_jj/qscripts/packages/')
	sys.path.append('/home/joju/Documents/qscripts_jj/qscripts/packages/qpath/')
	sys.path.append('/home/joju/Documents/qscripts_jj/qscripts/packages/qshot/qshot_1_5_2/')

if 'nuke' in sys.executable.lower():
	import nuke
else:
	import dummy_nuke as nuke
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

# move to global/project config
HIGHRES_FORMAT = 'dpx'
LOWRES_FORMAT  = 'jpeg'
JPEG_QUALITY   = 0.95
VERSION_NAME   = 'v001'
HIGHRES_OUTPUT_PATH = ''
LOWRES_OUTPUT_PATH  = ''

class Qread(object):
	def __init__(self, projectname='', seqname='', shotname='',
		         highres_format = '',
		         lowres_format = '',
		         jpeg_quality = None,
		         version = None,
		         version_name = '',
		         highres_output_path = '',
		         lowres_output_path = '',
		         prnt = False,
		         lazy=True):

		self.prnt = prnt
		self.warnings = []
		self.errors = []

		self.highres_format = '' # todo: move to self.config > all of these will be settable tyhrough env var
		self.lowres_format  = ''
		self.jpeg_quality   = ''
		self.version_name   = ''
		self.highres_output_path = ''
		self.lowres_output_path  = ''

		args = locals().copy()
		for k in ('self', 'projectname', 'seqname', 'shotname', 'lazy'):
			del(args[k])
		args = self._get_args(args)
		vars(self).update(args)

		self.projectname = projectname or get_projectname() # todo: test getting from file?
		self.seqname     = seqname     or get_seqname()
		self.shotname    = shotname    or get_shotname()

		# Instance ProjectPaths
		self.projectpaths= self._get_projectpaths_class()
		self.imseqs      = self._get_imseq_class() # todo: accessible from ProjectPaths

		self._version = version
		if not lazy and not version:
			# search on disk for footage belonging to this shot
			self._version = self.imseqs.get_image_sequence()

		# get list of read nodes, *except* id pass nodes
		self.readnodes = self.get_readnodes()
		self.writenodes = self.get_writenodes()

		self.id_nodes = [] # not in use
		self.nodenames = self.readnodes.keys()  # not in use

		self.render_info_node = \
			[n for n in nuke.allNodes('BackdropNode') if n.name()=='Render_Info']

		if self.render_info_node:
			self.render_info_node = self.render_info_node[0]


	def _get_args(self, args):
		keys_defaults = (
			('highres_format', HIGHRES_FORMAT),
			('lowres_format',  LOWRES_FORMAT),
			('jpeg_quality',   JPEG_QUALITY),
			('version_name',   VERSION_NAME),
			('highres_output_path', HIGHRES_OUTPUT_PATH),
			('lowres_output_path',  LOWRES_OUTPUT_PATH))

		values = {}
		for key, default in keys_defaults:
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

		return values


	def apply(self, quiet=False): # do the magic
		self.set_all_reader_paths(quiet=quiet)
		self.set_root_framerange()
		self.set_writer_paths()
		self.set_postage_stamp()
		self.set_render_info()

		if self.warnings:
			print '\n'.join(self.warnings)

	@property
	def version(self):
		if not self._version:
			self._version = self.imseqs.get_image_sequence()
		return self._version


	def get_output_paths(self):
		path_highres = self.highres_output_path \
			or self.projectpaths.get('image_sequence_comp',
				                     version=self.version_name,
				                     format=self.highres_format)

		path_lowres = self.lowres_output_path \
			or self.projectpaths.get('image_sequence_comp',
				                     version=self.version_name,
				                     format=self.lowres_format)
		return path_highres, path_lowres


	def get_readnodes(self): # todo: key by passname AND custom; id passes have same passname. key by layer as well?
		'''Get list of qReadNode nodes in scene, arrange them by renderpass'''
		nodes = nuke.allNodes('qRead')
		return dict([(n['q_renderpass'].value().lower(), n) for n in nodes])


	def get_writenodes(self):
		nodes = nuke.allNodes('Write')
		return dict([(n['name'].value().lower(), n) for n in nodes])


	def set_all_reader_paths(self, quiet=False):
		if not self.version.passes:
			self.reset() # nothing to do here
			if not quiet:
				nuke.message('No footage found')
			#self.errors.append('No footage found')
			return

		for passname, passfiles in self.version.passes.items(): # refactor! - make renderpass class
			if passname=='background':
				try:
					self.set_background_HACK(passfiles.get('exr'), self.version.versionname)
				except Exception as err:
					print 'backgroundPass error', err.__class__.__name__, err
				continue


			passname = passname.lower()
			# todo: refactor so we have RenderPass class

			if passname.lower() not in self.readnodes:
				self.warnings.append("No qRead node exists for renderpass '%s'"+passname)
			else:
				node = self.readnodes[passname]
				self.set_reader_paths(node, passname, passfiles)

		if 'background' not in self.version.passes: # if background is layer
			try:
				self.set_background_HACK()
			except Exception as err:
				print 'backgroundPass error', err.__class__.__name__, err


	def set_reader_paths(self, node, passname, passfiles):
		V = self.version
		# **************************************************************
		exr_tpl, proxy_tpl = '', ''
		if 'exr' in passfiles:
			exr_tpl = passfiles['exr'][0].splitnum('#', join=True)
		else:
			self.warnings.append("No exr footage found for renderpass '%s'" % passname)

		if passname=='beauty': # beauty pass has both png and exr. Other passes only exr; except id passes only png
			if 'png' in passfiles:
				proxy_tpl = passfiles['png'][0].splitnum('#', join=True)
			elif 'jpeg' in passfiles:
				proxy_tpl = passfiles['jpeg'][0].splitnum('#', join=True)
			elif 'jpg' in passfiles:
				proxy_tpl = passfiles['jpg'][0].splitnum('#', join=True)
			#else:
				self.warnings.append("No proxy (png/jpeg) found for renderpass '%s'" % passname)

		# --------------------------------------------------------------
		# get frame range from pass files
		cut_in, cut_out = 1,1
		for ext in ('exr', 'dpx', 'tif', 'tiff', 'png', 'jpeg', 'jpg', 'iff', 'tga'):
			if ext in passfiles.keys():
				cut_in  = int(Path(passfiles[ext][0]).splitnum()[1])
				cut_out = int(Path(passfiles[ext][-1]).splitnum()[1])
				break
		else:
			self.warnings.append("Couldn't figure out frame range for renderpass '%s'" % passname)
			print self.warnings[-1]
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

		# use proxy if no exr
		if not exr_tpl:
			#self.warnings.append("No exr found for renderpass '%s'; using png/jpeg" % passname)
			exr_tpl = proxy_tpl

		if self.prnt:
			print "node('%s')['file'].setValue('%s')" % (node.name(), exr_tpl)

		node['file'].setValue(exr_tpl)
		node['label'].setValue('[value q_version] [value q_renderpass]')

		node['first'].setValue(cut_in)
		node['last'].setValue(cut_out)
		node['origfirst'].setValue(cut_in)
		node['origlast'].setValue(cut_out)

		node['q_layer'].setValue('master') # if not layername blah blah blah
		node['q_version'].setValue(V.versionname)
		node['proxy'].setValue(proxy_tpl)

		if passname == 'beauty':
			# beauty to is pass hackalooba
			self.set_id_passes_HACK(exr_tpl, V.versionname, cut_in, cut_out)

		def get_files(self, pth, match=''):
			return Path(pth).files(match)

	def set_background_HACK(self, passfiles=None, version_name=''): # so fokkin ugly
		#prinxt 'passfiles', passfiles
		node = [n for n in nuke.allNodes('qRead') \
				if n['q_renderpass'].value()=='background'][0]

		if passfiles:
			bgpass = passfiles[0]
			bgpass_exists = True
		else:
			bgpass = ''
			bgpass_exists = False


		#bgpass = pth.replace('#', str(cut_in).zfill(4))
		output_render_HACKETIHOP = self.imseqs.get('image_sequence_render', version='x').parent.parent
		bglayer = Path(output_render_HACKETIHOP, 'backgroundPass')
		bgfiles = None
		if bglayer.exists():
			bgfiles = bglayer.files('*.exr')
			if bgfiles:
				bglayer = bgfiles[0]
		if not bgfiles:
			bglayer = ''

		use_what = ''
		if bglayer:
			if not bgpass:
				print 'bgpass doesnt exist. use bglayer'
				use_what = bglayer
			elif bglayer and bgpass.older(bglayer):
				print 'bgpass older than bglayer. use bglayer'
				use_what = bglayer
			elif bgpass:
				print 'use bgpass'
				use_what = bgpass
			else:
				print 'neither bgpass or bglayer exist'
		elif bgpass:
			use_what = bgpass

		if use_what==bglayer and bgfiles:
			cut_in  = int(bgfiles[0].splitnum()[1])
			cut_out = int(bgfiles[-1].splitnum()[1])
			version_name = ''
			layer = 'backgroundPass'
			label = ('(bg layer)')
		elif passfiles:
			cut_in  = int(passfiles[0].splitnum()[1])
			cut_out = int(passfiles[-1].splitnum()[1])
			layer = ''
			label = ('(bg pass)')
		else:
			raise ValueError('set_background_HACK: bgfiles and/or passfiles not defined')

		if use_what:
			exr_tpl = use_what.splitnum('#', join=True)
			node['file'].setValue(exr_tpl)
			node['label'].setValue('[value q_version] ' + label)
			node['first'].setValue(cut_in)
			node['last'].setValue(cut_out)
			node['origfirst'].setValue(cut_in)
			node['origlast'].setValue(cut_out)
			node['q_version'].setValue(version_name)
			node['q_layer'].setValue(layer)
			node['postage_stamp'].setValue(True)
		else:
			node['postage_stamp'].setValue(False)
			node['label'].setValue('')


	def set_id_passes_HACK(self, exr_tpl, version, cut_in, cut_out):
		idpass_nodes = [n for n in nuke.allNodes('qRead') \
				        if n['q_renderpass'].value()=='id']
		for node in idpass_nodes:
			passname = node['q_custom'].value()
			if not passname:
				self.warnings.append(("Cannot load id pass on '%s' - asset name "
								      "must be set in 'custom' field") % node.name())
				continue
			pth = exr_tpl.replace('.exr', '.'+passname+'.png')

			if pth.replace('#', str(cut_in).zfill(4)).exists():
				node['file'].setValue(pth)
				node['label'].setValue('[value q_custom]')
				node['first'].setValue(cut_in)
				node['last'].setValue(cut_out)
				node['origfirst'].setValue(cut_in)
				node['origlast'].setValue(cut_out)
				node['q_version'].setValue(version)
				node['postage_stamp'].setValue(True)
			else:
				node['postage_stamp'].setValue(False)
				node['label'].setValue('')

			self.id_nodes.append(node)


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
		start, end = master['first'].value(), master['last'].value()
		nuke.root().knob('first_frame').setValue(start)
		nuke.root().knob('last_frame').setValue(end)


	def set_render_info(self):
		if self.render_info_node:
			#prinxt "render_info_node: '%s.%s' (%i)" %(self.render_info_node.name(),self.render_info_node['label'], len(self.version.summary))
			self.render_info_node.knob('label').setValue(self.version.summary)
		else:
			print "MISSING render_info_node: '%s' (%i)" %(self.render_info_node, len(self.version.summary))


	def get_master(self):
		'''Returns the master qReadNode - the *main* render layer.
		(beauty pass for Pelle, animation layer for Solan)'''
		if self.projectname=='pelle2':
			return self.readnodes.get('beauty')
		else:
			return self.readnodes.get('animation')


	def set_writer_paths(self):
		path_highres, path_lowres = self.get_output_paths()

		writenodes = dict([ (n.name(), n) for n in nuke.allNodes('Write')])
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

		return path_highres


	def reset(self):
		for node in nuke.allNodes('qRead'):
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

		if self.render_info_node:
			self.render_info_node['label'].setValue('')

		for writeNode in nuke.allNodes('Write'):
			writeNode['file'].setValue('')
			writeNode['file_type'].setValue('exr')
			writeNode['beforeRender'].setValue('')


	def _get_imseq_class(self):
		if self.projectname=='solan':
			raise ValueError('Cannot use this class with Solan shots')
		else:
			import qshot.projectpaths.projectpaths as projectpaths
			return projectpaths.GetImageSequence(self.projectname, self.seqname,
						                         self.shotname, step='light')

	def _get_projectpaths_class(self):
		if self.projectname=='solan':
			raise ValueError('Cannot use this class with Solan shots')
		else:
			import qshot.projectpaths.projectpaths as projectpaths
			#if projectpaths.CONFIG.reload_scripts: reload(projectpaths)

			return projectpaths.ProjectPaths(self.projectname, self.seqname, self.shotname)


def set_denoise_framerange():
	print '[qread] - set_denoise_framerange()'
	if NUKE_SKIP_QREAD:
		print '[qread] - ABORT set_denoise_framerange()'

	readNode = nuke.allNodes('Read')[0]
	readNode['first'].setValue(int(os.environ['NUKE_STARTFRAME']))
	readNode['last'].setValue(int(os.environ['NUKE_ENDFRAME']))
	print '[qread] - Set framerange: %s-%s' % (os.environ['NUKE_STARTFRAME'], os.environ['NUKE_ENDFRAME'])



if __name__=='__main__':
	read = Qread(seqname = 'q036.0',
		         shotname = 'q036.0_s001.0')
	read.apply()

	assert read.nodes['background']['file'].value() ==\
		   'N:/pelle2/footage/q036.0/shots/q036.0_s001.0/output_render/2012-08-10_09.15/q036.0_s001.0-background.#.exr'

	read = Qread(seqname = 'q034.0',
		         shotname = 'q034.0_s014.0')
	read.apply()

	assert read.nodes['background']['file'].value() ==\
		   'N:/pelle2/footage/q036.0/shots/q036.0_s001.0/output_render/2012-08-10_09.15/q036.0_s001.0-background.#.exr'
