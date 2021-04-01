from __future__ import print_function
import nuke

def log(level, message, prefix='', prnt=True, linenumber=True):
	if linenumber:
		import inspect
		stack = inspect.stack()
		frameinfo = inspect.getframeinfo(stack[1][0])
		filename = frameinfo.filename.replace('\\','/')
##		if 'qshot' in filename:
##			filename = 'qshot/' + filename.split('/qshot/')[-1]
##		elif 'maya/startup/' in filename:
##			filename = filename.split('maya/startup/')[-1]
##		elif 'qload' in filename:
##			filename = 'qload/' + filename.split('/qload/')[-1]
##		elif 'qscripts_beta' in filename:
##			filename = 'qscripts_beta/' + filename.split('qscripts_beta/qscripts/')[-1]
##		elif 'qscripts_current' in filename:
##			filename = 'qscripts_current/' + filename.split('qscripts_current/qscripts/')[-1]
		message = '%s, line %i  - %s' % (filename, frameinfo.lineno, message)

	if prnt:
		if prefix:
			print(prefix+': ',message)
		else:
			print(message)
	return

"""

nuke.scriptOpen('G:/hakkebakke/footage/templates/hakkebakke_denoise_template_J_OPS_v002.nk')
import qshot.sm.nuke.load_take_denoise as load_take_denoise
load_take_denoise.main(NUKE_INPUT = 'G:/hakkebakke/footage/q200.0/shots/q200.0_s016.0/take/q200-0_s016-0.dgn/q200-0_s016-0_Take_anim1-t4/q200-0_s016-0_anim1-    t4_X1/q200-0_s016-0_anim1-t4_X1_%04d.cr2',
                       NUKE_STARTFRAME = 1,
                       NUKE_ENDFRAME = 1900,
                       NUKE_ROTATE = 90,
                       NUKE_OUTPUT_EXR = 'G:/hakkebakke/footage/q200.0/shots/q200.0_s016.0/plate/anim1_t4/v001/q200.0_s016.0_anim1_t4_X1.%04d.exr',
                       NUKE_OUTPUT_JPEG = 'G:/hakkebakke/footage/q200.0/shots/q200.0_s016.0/plate/anim1_t4/v001/q200.0_s016.0_anim1_t4_X1.%04d.jpeg',
                       NUKE_ENABLE_NODES = '',
                       NUKE_DISABLE_NODES = '')
"""

def main(NUKE_EXECUTE_ON_STARTUP = '',
         NUKE_INPUT = 'ERROR1',
         NUKE_STARTFRAME = 666,
         NUKE_ENDFRAME = 666,
         NUKE_ROTATE = '0',
         NUKE_OUTPUT_EXR = 'ERROR2',
         NUKE_OUTPUT_JPEG = 'ERROR2',
         NUKE_ENABLE_NODES = '',
         NUKE_DISABLE_NODES = '',
         NUKE_LUT = '',
         **swallow):

	# When NUKE_EXECUTE_ON_STARTUP is 'solan2_denoise' OR sm_denoise we will have loaded the
	# denoise template. Load readnodes with given footage and set writenodes
	for k in ['NUKE_EXECUTE_ON_STARTUP','NUKE_INPUT','NUKE_STARTFRAME',
	          'NUKE_ENDFRAME','NUKE_ROTATE','NUKE_OUTPUT_EXR','NUKE_OUTPUT_JPEG',
	          'NUKE_ENABLE_NODES','NUKE_DISABLE_NODES']:
		log(2, "os.environ['%s'] = '%s'" % (k, locals()[k]))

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
		readNodes[0]['first'].setValue(int(NUKE_STARTFRAME))
		readNodes[0]['last'].setValue(int(NUKE_ENDFRAME))
		log(2, "qshot: readNodes[0]['file'].setValue(%s)" % NUKE_INPUT)
		log(2, "qshot: readNodes[0]['first'].setValue(%s)" % NUKE_STARTFRAME)
		log(2, "qshot: readNodes[0]['last'].setValue(%s)" % NUKE_ENDFRAME)

		writeNode_exr = [n for n in nuke.allNodes('Write') if n['name'].value() == 'WriteEXR']
		writeNode_jpg = [n for n in nuke.allNodes('Write') if n['name'].value() == 'WriteJPEG']
		writeNode_exr[0]['file'].setValue(NUKE_OUTPUT_EXR)
		writeNode_jpg[0]['file'].setValue(NUKE_OUTPUT_JPEG)
		log(2, "qshot: writeNode_exr[0]['file'].setValue(%s)" % NUKE_OUTPUT_EXR)
		log(2, "qshot: writeNode_jpg[0]['file'].setValue(%s)" % NUKE_OUTPUT_JPEG)

		if NUKE_ROTATE not in ('0','',0,None):
			rotateNodes = [n for n in nuke.allNodes() if n.name()=='ROTATE180']
			rotateNodes[0]['disable'].setValue(False)
			turnNodes = [n for n in nuke.allNodes() if n.name()=='TURN']
			turnNodes[0]['disable'].setValue(False)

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

	print('.'*80)
	print("""
#To load the footage manually, execute the code below in the script editor:

import nuke
import qshot.sm.nuke.load_take_denoise as load_take_denoise

nuke.scriptOpen('G:/hakkebakke/footage/templates/hakkebakke_denoise_template_J_OPS_v002.nk')
load_take_denoise.main(NUKE_INPUT = '{NUKE_INPUT}',
                       NUKE_STARTFRAME = {NUKE_STARTFRAME},
                       NUKE_ENDFRAME = {NUKE_ENDFRAME},
                       NUKE_ROTATE = {NUKE_ROTATE},
                       NUKE_OUTPUT_EXR = '{NUKE_OUTPUT_EXR}',
                       NUKE_OUTPUT_JPEG = '{NUKE_OUTPUT_JPEG}',
                       NUKE_ENABLE_NODES = '{NUKE_ENABLE_NODES}',
                       NUKE_DISABLE_NODES = '{NUKE_DISABLE_NODES}')""".format(**locals()))

	print('.'*80)

##	print('.'*80)
##	print('To load the footage manually, execute the code below in the script editor.')
##	for k in ['NUKE_EXECUTE_ON_STARTUP','NUKE_INPUT','NUKE_STARTFRAME',
##	          'NUKE_ENDFRAME','NUKE_ROTATE','NUKE_OUTPUT_EXR','NUKE_OUTPUT_JPEG',
##	          'NUKE_ENABLE_NODES','NUKE_DISABLE_NODES']:
##		print("os.environ['%s'] = '%s'" % (k, locals()[k]))
##	print "nuke.scriptOpen('G:/hakkebakke/footage/templates/hakkebakke_denoise_template_J_OPS_v002.nk')"
##	print('.'*80)
