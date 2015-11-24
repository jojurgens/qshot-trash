import nuke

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

	# When NUKE_EXECUTE_ON_STARTUP is 'solan2_denoise', we will have loaded the
	# denoise template. Load readnodes with given footage and set writenodes
	log(2, '.'*80)
	log(2, 'Nuke/Qube environment variables:')
	for k in ['NUKE_EXECUTE_ON_STARTUP','NUKE_INPUT','NUKE_STARTFRAME',
	          'NUKE_ENDFRAME','NUKE_ROTATE','NUKE_OUTPUT_EXR','NUKE_OUTPUT_JPEG',
	          'NUKE_ENABLE_NODES','NUKE_DISABLE_NODES'):
		log(2, "os.environ['%s'] = '%s'" % (k, locals()[k]))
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