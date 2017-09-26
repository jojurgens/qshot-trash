#!/usr/bin/python
# -*- coding: utf-8-*-

import os, sys
import imp

if 'nuke' in sys.executable.lower():
	import nuke
else:
	from _debug import nuke
from qshot.lib.debug import wing

LOG_LEVEL = 39
def log(level, message):
	if level <= LOG_LEVEL:
		f_code = sys._getframe(1).f_code
		linenum = str(f_code.co_firstlineno).rjust(2)
		print ('%s %s: %s' % (__file__, linenum, message))

import qshot
import qshot.loggers as _loggers
from qshot import Path
_logname = _loggers.get_logname(__file__)
LOG = _loggers.register_logger(_logname)

ON_SCRIPT_LOAD = {
    'NUKE_EXECUTE_ON_STARTUP': '',
    'NUKE_INPUT': 'ERROR1',
    'NUKE_STARTFRAME': 666,
    'NUKE_ENDFRAME': 666,
    'NUKE_ROTATE': '0',
    'NUKE_OUTPUT_EXR': 'ERROR2',
    'NUKE_OUTPUT_JPEG': 'ERROR2',
    'NUKE_ENABLE_NODES': '',
    'NUKE_DISABLE_NODES': '',
    'NUKE_LUT': '',
}

def onScriptLoad():
	log(1, 'Executing onScriptLoad() - %s' % __file__.replace('/','\\'))
	LOG.info('Executing onScriptLoad() - %s' % __file__)
	filepath = nuke.root().knob('name').value()
	if filepath=='N:/knerten4/footage/templates/knerten4_comp_template.nk':
		return
	log(2, 'Opened Nuke file: '+filepath)
	if qshot.USERNAME=='jo':
		wing()
	env = dict((k,v) for k,v in os.environ.items()
	           if k.startswith('NUKE_'))

	if env.get('NUKE_EXECUTE_PYTHON'):
		module = Path(env['NUKE_EXECUTE_PYTHON'])
		module = imp.load_module(module.stem,
		                         *imp.find_module(module.stem, [module.parent]))
		module.main()
		return

	elif env.get('NUKE_EXECUTE_ON_STARTUP'):
		"""
		If NUKE_EXECUTE_ON_STARTUP is set, it usually means that this script is
		running in a command line session - usually through Qube - and arguments
		are set as environment variables (which im sure can be done as arguments
		to nuke commandline, but no time for that now)
		"""
		NUKE_EXECUTE_ON_STARTUP = env.get('NUKE_EXECUTE_ON_STARTUP')
		if NUKE_EXECUTE_ON_STARTUP=='solan2_denoise':
			import qshot.sm.nuke.load_take_denoise as load
			load.main(**env)

		if NUKE_EXECUTE_ON_STARTUP=='knerten4_denoise' and 'knerten' in filepath:
			import qshot.projects.knerten4.load_knerten_denoise as load
			reload(load) # ok
			load.main(**env)

		elif NUKE_EXECUTE_ON_STARTUP=='solan2_pushcrop':
			# dont remember how this works
			load_pushcrop(ARGS)

		elif NUKE_EXECUTE_ON_STARTUP=='solan2_pushcrop_cleanup':
			# dont remember how this works
			load_pushcrop_cleanup(ARGS) # else raise exc UNKNOWN COMMAND

##		elif NUKE_EXECUTE_ON_STARTUP=='solan2_pushcrop_cleanup':
##			# dont remember how this works
##			load_pushcrop_cleanup(ARGS) # else raise exc UNKNOWN COMMAND
	else:
##		# See if any callback scripts exist for current project
##		from qshot.projectpaths import resolve_path as res
##		project = res.resolve_path('Project', filepath)
##		overrides_script = Path(qshot.ROOT, 'projects', project, 'overrides_nuke.py')
##		if overrides_script.exists():
##			modules = imp.find_module('overrides_nuke', [overrides_script.parent])
##			overrides = imp.load_module('overrides_nuke', *modules)
##			if hasattr(overrides, 'onScriptLoad'):
##				overrides.onScriptLoad()
		if 'knerten4' in filepath:
			import qshot.projects.knerten4.overrides_nuke as overrides_nuke
			reload(overrides_nuke) # ok
			overrides_nuke.onScriptLoad()
		else:
			load_qshot_template()
		#except Exception as err:
		#	print 'Qshot template load failed'
		#	print repr(err)

def load_pushcrop(args):
	LOG('load_pushcrop()')
	import qshot.apps.sm_nuke.load_footage as load_footage
	reload(load_footage) # ok
	load_footage.load_pushcrop(args)

def load_pushcrop_cleanup(args):
	LOG('load_pushcrop_cleanup()')
	import qshot.apps.sm_nuke.load_footage as load_footage
	reload(load_footage) # ok
	load_footage.load_footage()

@qshot.catch_errors
def load_qshot_template():
	"""Load take footage into the stop motion templates."""
	# Look for a backdrop node called qshot_template, which is what tells us that we should run autoload on current scene (SM only)
	template = [n for n in nuke.allNodes('BackdropNode') if n.name()=='qshot_template']
	if not template:
		template = nuke.allNodes('qshot_template.gizmo') or nuke.allNodes('qshot_template')
	if template:
		if template[0]['q_footage_loaded'].value():
			qWrite_master = [n for n in nuke.allNodes() if n.name()=='qWrite_master']
			if qWrite_master[0]['file'].value().lower().endswith('.dpx'):
				import qshot.projects.hakkebakke.rerender_exr as rerender_exr
				rerender_exr.main()
			# TODO: Replace cleanup_paths w
			print 'Qshot template: Footage already loaded'
		else:
			import qshot.sm.nuke.load_takes_comp as load
			reload(load) # ok
			load.main('solan3')

	# Quick hackfix for Solan3 geotrack comps - just change the output path.
	# We'll do this more properly on the next movie
	scenepath = Path(os.getenv('NUKE_FILENAME', nuke.root().knob('name').value()))
	if 'geotrack' in scenepath and 'solan3' in scenepath:
		qwrites = [n for n in nuke.allNodes() if n.name() in ('qWrite_master', 'qWrite_jpeg')]
		for w in qwrites:
			if 'geotrack' not in w['file'].value():
				shotname = '_'.join(scenepath.name.split('_')[:2])
				seqname = shotname.split('_')[0]
				ext = Path(w['file'].value()).ext
				path = ('G:/solan3/footage/{seqname}/shots/{shotname}/'
				        'output_geotrack/v001/{shotname}_geotrack_v001.%04d{ext}').format(**locals())
				w['file'].setValue(path)
		# Disable EXR write node if it exists
		qWrite_master = [n for n in nuke.allNodes() if n.name()=='qWrite_master']
		if qWrite_master:
			qWrite_master[0]['disable'].setValue(1)


def onScriptSave():
	filepath = nuke.root().knob('name').value()
	from PySide import QtCore, QtGui
	if '_template' in filepath:
		if not nuke.ask('This appears to be a template file.'
		               '\nAre you sure you want to save this'):
			raise Exception('Cancelled save')


def install():
	LOG.debug('install callbacks')
	nuke.addOnScriptLoad(onScriptLoad)
	nuke.addOnScriptSave(onScriptSave)
	LOG.info('installed callbacks')

