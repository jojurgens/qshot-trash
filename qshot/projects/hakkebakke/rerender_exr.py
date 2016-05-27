# -*- coding: utf-8-*-
import os
import nuke
import qshot
from qshot import Path
import qshot.api as api
import qshot.programs.dragon.paths as take_paths

"""
default is good
16 bit half zip1
rgb
an linear
and
"""

def main(force=False):
	if os.getenv('Q_HAKKEBAKKE_EXR_FIX') in ('0','False'):
		print 'Q_HAKKEBAKKE_EXR_FIX: Dont do it', __file__
		return
	qWrite_master = [n for n in nuke.allNodes() if 'qWrite_master' in n.name()]
	qWrite_jpeg   = [n for n in nuke.allNodes() if 'qWrite_jpeg' in n.name()]

	if len(qWrite_master) != 1:
		raise Exception('File does not contain exactly ONE qWrite_master node. Cannot perform dpx/exr fix')
	if len(qWrite_jpeg) != 1:
		raise Exception('File does not contain exactly ONE qWrite_jpeg node. Cannot perform dpx/exr fix')

	qWrite_master, qWrite_jpeg = qWrite_master[0], qWrite_jpeg[0]
	if qWrite_master['disable'].value():
		raise Exception('qWrite_master is disabled. Cannot perform dpx/exr fix')
	if qWrite_jpeg['disable'].value():
		raise Exception('qWrite_jpeg is disabled. Cannot perform dpx/exr fix')

	output = qWrite_master['file'].value()
	if output.lower().endswith('.dpx') or force:
		new_output = output.replace('.dpx', '.exr')
		qWrite_master['file'].setValue(new_output)
		qWrite_master['file_type'].setValue('exr')
		print "QSHOT: Replaced dpx with exr on writeNode '%s'" % qWrite_master.name()

		
		if os.getenv('Q_CREATE_NEW_VERSION') in ('0','False'):
			print 'Q_CREATE_NEW_VERSION: Dont do it', __file__
			return
			
		#if os.getenv('NUKE_NEW_VERSION') in ('1','True') or force:
		for wr in [qWrite_master, qWrite_jpeg]:
			output = wr['file'].value()
			for i in (10,9,8,7,6,5,4,3,2,1):
				new_output = output.replace('v%03d' % i,  'v%03d' % (i+1))
			print '\nQSHOT: Change version on %s\nQSHOT: from %s\nQSHOT: to   %s' % (wr.name(), output, new_output)
			Path(new_outpu).parent.mkdir()
			wr['file'].setValue(new_output)




##import qshot
##import menus.qMenu
##import qshot.programs.nuke.submit_qube as sub
##import qshot
##print qshot.__version__
##print qshot.__detailed_version__
##print menus.qMenu
##print sub
##
##import init;print init
##import wing
##reload(wing)
##
##import qshot
##print qshot
##print qshot.__detailed_version__
##
##qshot.__version__
##import qshot.programs.nuke.gui.load_shot as qload
##reload(qload)
##qload.QreadGui()
##
##menus.qMenu.load_qread()
##
##import qshot
##qnuke
##reload(wing)
##reload(qnuke)
##from _debug import wing
##nuke.message('sldksjkdsj')
##"""
##nukescripts.update_plugin_menu("All plugins")
##
##
##import qshot.programs.nuke as qnuke
##gör att det breaker
##print '\n'.join(sorted(sys.path))
##wing()
##import qshot.gui.main
##pang = nukescripts.registerWidgetAsPanel('qshot.gui.main.QshotWindow', 'QshotWindow2', 'uk.co.thefoundry.NukeTestWindow' )
##nuke.message('lsdklsdk')
##import qmenu2
##template = (nuke.allNodes('qshot_template.gizmo')
##    or [n for n in nuke.allNodes() if n.name()=='qshot_template'])
##
##if template:
##    if template[0]['q_footage_loaded'].value():
##        print 'Qshot template: Footage already loaded'
##else:
##"""\
##
##wing()
##import init
##
##import qshot.sm.nuke.load_takes_comp as load
##reload(load)
##load.main('hakkebakke', 'q008.7_s056.0', force=True)
##os.getenv('Q_LOCAL_ELEMENTS')
##print os.getenv('Q_ELEMENTS')
##import qshot
##qshotgui = qshot.qshot()
##qshotgui.show()
##import qshot
##
##import qmenu
##print qmenu
##
##nuke.message('Lick my banana')
##import wing
##
##
##
##
##
##import qshot.projects.hakkebakke.rerender_exr as rrxr
##reload(rrxr)
##rrxr.main()




