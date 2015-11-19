#!/usr/bin/python
# -*- coding: utf-8-*-

import os, sys
if 'nuke' in sys.executable.lower():
	import nuke
else:
	from _debug import nuke

LOG_LEVEL = 39
def log(level, message):
	if level <= LOG_LEVEL:
		f_code = sys._getframe(1).f_code
		linenum = str(f_code.co_firstlineno).rjust(2)
		print ('%s %s: %s' % (__file__, linenum, message))

import qshot.loggers as _loggers
_logname = _loggers.get_logname(__file__)
LOG = _loggers.register_logger(_logname)


"""
os.environ['NUKE_EXECUTE_ON_STARTUP']
NUKE_INPUT         C:/qvisten/solan2/footage/q200.0/shots/q200.0_s004.0/take/q200-0_s004-0.dgn/q200-0_s004-0_Take_anim1-t1/q200-0_s004-0_anim1-t1_X1/q200-0_s004-0_anim1-t1_X1_%04d.cr2
NUKE_STARTFRAME    1
NUKE_ENDFRAME      2251
NUKE_ROTATE        0
NUKE_OUTPUT_EXR    C:/qvisten/solan2/footage/q200.0/shots/q200.0_s004.0/plate/anim1_t1/v001/q200.0_s004.0_anim1_t1_X1.%04d.exr
NUKE_OUTPUT_JPEG   C:/qvisten/solan2/footage/q200.0/shots/q200.0_s004.0/plate/anim1_t1/v001/q200.0_s004.0_anim1_t1_X1.%04d.jpeg
NUKE_ENABLE_NODES  ['TURN']
NUKE_DISABLE_NODES

"""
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

# example:
"""
import callbacks
reload(callbacks)
callbacks.ON_SCRIPT_LOAD.update({
    'NUKE_EXECUTE_ON_STARTUP': 'solan2_pushcrop',
    'NUKE_INPUT': 'C:/qvisten/solan2/footage/q002.0/shots/q002.0_s003.0/plate/anim1_t1/v001/q002.0_s003.0_anim1_t1_X1.%04d.exr',
    'NUKE_STARTFRAME': 1,
    'NUKE_ENDFRAME': 96,
    'NUKE_OUTPUT_EXR':  'C:/qvisten/solan2/footage/q002.0/shots/q002.0_s003.0/output_comp/v000/q002.0_s003.0_comp_v000.%04d.exr',
    'NUKE_OUTPUT_JPEG': 'C:/qvisten/solan2/footage/q002.0/shots/q002.0_s003.0/output_comp/v000/q002.0_s003.0_comp_v000.%04d.jpeg',
    'NUKE_LUT': 'Night'
})
callbacks.onScriptLoad()
"""

def onScriptLoad():
	log(1, 'Executing onScriptLoad() - %s' % __file__.replace('/','\\'))
	LOG.warn('Executing onScriptLoad() - %s' % __file__)
	filepath = nuke.root().knob('name').value()
	log(2, 'Opened Nuke file: '+filepath)

##	# gonna rewrite this and just use dict
##	NUKE_EXECUTE_ON_STARTUP = os.getenv('NUKE_EXECUTE_ON_STARTUP', ON_SCRIPT_LOAD['NUKE_EXECUTE_ON_STARTUP'])
##	NUKE_INPUT              = os.getenv('NUKE_INPUT',         ON_SCRIPT_LOAD['NUKE_INPUT'])
##	NUKE_STARTFRAME         = int(os.getenv('NUKE_STARTFRAME',ON_SCRIPT_LOAD['NUKE_STARTFRAME']))
##	NUKE_ENDFRAME           = int(os.getenv('NUKE_ENDFRAME',  ON_SCRIPT_LOAD['NUKE_ENDFRAME']))
##	NUKE_ROTATE             = os.getenv('NUKE_ROTATE',        ON_SCRIPT_LOAD['NUKE_ROTATE'])
##	NUKE_OUTPUT_EXR         = os.getenv('NUKE_OUTPUT_EXR',    ON_SCRIPT_LOAD['NUKE_OUTPUT_EXR'])
##	NUKE_OUTPUT_JPEG        = os.getenv('NUKE_OUTPUT_JPEG',   ON_SCRIPT_LOAD['NUKE_OUTPUT_JPEG'])
##	NUKE_ENABLE_NODES       = os.getenv('NUKE_ENABLE_NODES',  ON_SCRIPT_LOAD['NUKE_ENABLE_NODES'])
##	NUKE_DISABLE_NODES      = os.getenv('NUKE_DISABLE_NODES', ON_SCRIPT_LOAD['NUKE_DISABLE_NODES'])
##	NUKE_LUT                = os.getenv('NUKE_LUT',           ON_SCRIPT_LOAD['NUKE_LUT'])

	env = dict((k,v) for k,v in os.environ.items() if k.startswith('NUKE_'))
##	ARGS = {
##	    'NUKE_EXECUTE_ON_STARTUP': NUKE_EXECUTE_ON_STARTUP,
##	    'NUKE_INPUT': NUKE_INPUT,
##	    'NUKE_STARTFRAME': NUKE_STARTFRAME,
##	    'NUKE_ENDFRAME': NUKE_ENDFRAME,
##	    'NUKE_ROTATE': NUKE_ROTATE,
##	    'NUKE_OUTPUT_EXR': NUKE_OUTPUT_EXR,
##	    'NUKE_OUTPUT_JPEG': NUKE_OUTPUT_JPEG,
##	    'NUKE_ENABLE_NODES': NUKE_ENABLE_NODES,
##	    'NUKE_DISABLE_NODES': NUKE_DISABLE_NODES,
##	    'NUKE_LUT': NUKE_LUT
##	}
	if env.get('NUKE_EXECUTE_PYTHON'):
		import imp
		from qshot import Path
		module = Path(env['NUKE_EXECUTE_PYTHON'])
		module = imp.load_module(module.stem,
		                         *imp.find_module(module.stem, [module.parent]))
		module.main()
	return

	# If NUKE_EXECUTE_ON_STARTUP is set, it usually means that this script is
	# running in a command line session - usually through Qube - and arguments
	# are set as environment variables (which im sure can be done as arguments
	# to nuke commandline, but no time for that now)
	if NUKE_EXECUTE_ON_STARTUP=='solan2_denoise':
		# When NUKE_EXECUTE_ON_STARTUP is 'solan2_denoise', we will have loaded the
		# denoise template. Load readnodes with given footage and set writenodes
		log(2, '.'*80)
		log(2, 'Nuke/Qube environment variables:')
		for k,v in [('NUKE_EXECUTE_ON_STARTUP', os.getenv('NUKE_EXECUTE_ON_STARTUP')),
		            ('NUKE_INPUT', NUKE_INPUT),   ('NUKE_STARTFRAME', NUKE_STARTFRAME),  ('NUKE_ENDFRAME', NUKE_ENDFRAME),
		            ('NUKE_ROTATE', NUKE_ROTATE),  ('NUKE_OUTPUT_EXR', NUKE_OUTPUT_EXR), ('NUKE_OUTPUT_JPEG', NUKE_OUTPUT_JPEG),
		            ('NUKE_ENABLE_NODES', NUKE_ENABLE_NODES), ('NUKE_DISABLE_NODES', NUKE_DISABLE_NODES)]:
			log(2, "os.environ['%s'] = '%s'" % (k,v))
		log(2, '.'*80)

		if NUKE_ENABLE_NODES:
			NUKE_ENABLE_NODES = NUKE_ENABLE_NODES.split(',')
		if NUKE_DISABLE_NODES:
			NUKE_DISABLE_NODES = NUKE_DISABLE_NODES.split(',')

		# ------------------------------------------------------------------------

		readNodes = [n for n in nuke.allNodes('Read') if n['name'].value() == 'Read_J_Ops']
		if not readNodes:
			raise Exception('Found no node named Read_J_Ops')

		if readNodes:
			readNodes[0]['file'].setValue(NUKE_INPUT)
			readNodes[0]['first'].setValue(NUKE_STARTFRAME)
			readNodes[0]['last'].setValue(NUKE_ENDFRAME)
			log(2, "qshot: readNodes[0]['file'].setValue(%s)" % NUKE_INPUT)
			log(2, "qshot: readNodes[0]['first'].setValue(%s)" % NUKE_STARTFRAME)
			log(2, "qshot: readNodes[0]['last'].setValue(%s)" % NUKE_ENDFRAME)

			writeNode_exr = [n for n in nuke.allNodes('Write') if n['name'].value() == 'WriteEXR']
			writeNode_jpg = [n for n in nuke.allNodes('Write') if n['name'].value() == 'WriteJPEG']
			writeNode_exr[0]['file'].setValue(NUKE_OUTPUT_EXR)
			writeNode_jpg[0]['file'].setValue(NUKE_OUTPUT_JPEG)
			log(2, "qshot: writeNode_exr[0]['file'].setValue(%s)" % NUKE_OUTPUT_EXR)
			log(2, "qshot: writeNode_jpg[0]['file'].setValue(%s)" % NUKE_OUTPUT_JPEG)

			rotateNodes = [n for n in nuke.allNodes() if n.name()=='ROTATE180']
			rotateNodes[0]['disable'].setValue(NUKE_ROTATE=='0')

			if NUKE_ENABLE_NODES:
				for name in NUKE_ENABLE_NODES:
					enable_nodes = [n for n in nuke.allNodes() if n.name()==name]
					log(2, 'enable %s %s' % (name, enable_nodes))
					enable_nodes[0]['disable'].setValue(0)
			if NUKE_DISABLE_NODES:
				log(2, 'DISABLING NODES: %s' % NUKE_DISABLE_NODES)
				for name in NUKE_DISABLE_NODES:
					disable_nodes = [n for n in nuke.allNodes() if n.name()==name]
					log(2, 'enable %s %s' % (name, enable_nodes))
					disable_nodes[0]['disable'].setValue(1)

	elif NUKE_EXECUTE_ON_STARTUP=='solan2_pushcrop':
		# find the main readnode
		load_pushcrop(ARGS)
	elif NUKE_EXECUTE_ON_STARTUP=='solan2_pushcrop_cleanup':
		# find the main readnode
		load_pushcrop_cleanup(ARGS)
	else:
		try:
			load_template_shit()
		except Exception as err:
			print 'Qshot template load failed'
			print repr(err)


def load_pushcrop(args):
	LOG('load_pushcrop()')
	import qshot.apps.sm_nuke.load_footage as load_footage
	reload(load_footage)
	load_footage.load_pushcrop(args)

def load_pushcrop_cleanup(args):
	LOG('load_pushcrop_cleanup()')
	import qshot.apps.sm_nuke.load_footage as load_footage
	reload(load_footage)
	load_footage.load_footage()


def load_template_shit():
	template = [n for n in nuke.allNodes('BackdropNode') if n.name()=='qshot_template']
	if not template:
		template = nuke.allNodes('qshot_template.gizmo') or nuke.allNodes('qshot_template')
	if template:
		if template[0]['q_footage_loaded'].value():
			print 'Qshot template: Footage already loaded'
		else:
			import qshot.apps.sm_nuke.load_footage as load
			reload(load)
			load.load_comp()

def install():
	LOG.debug('install callbacks')
	nuke.addOnScriptLoad(onScriptLoad)
	LOG.info('installed callbacks')

