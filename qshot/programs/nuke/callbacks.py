import os, sys
if 'nuke' in sys.executable.lower():
	import nuke
else:
	import qshot.programs.nuke.dummy_nuke as nuke

is_dev = 'jj' in __file__

USERNAME = os.environ.get('USER', os.environ.get('USERNAME'))
NUKE_SKIP_QREAD = os.environ.get('NUKE_SKIP_QREAD', USERNAME=='qube')


'''
Define Nuke callbacks. These are functions that are called automatically when
certain events occur.

http://docs.thefoundry.co.uk/nuke/63/pythondevguide/callbacks.html
'''

def onCreate():
	'''Executed every time a node is created.'''
	nuke.tprint("OnCreate called for "+nuke.thisNode().name())

def onScriptLoad():
	'''Executed whenever a NukeScript file is loaded.'''
	filepath = nuke.root().knob('name').value()
	print 'Opened Nuke file: '+filepath

	if os.environ.get('NUKE_EXECUTE_ON_STARTUP')=='set_denoise_framerange':
		import qread
		qread.set_denoise_framerange()


	if NUKE_SKIP_QREAD is not True:
		if 'template.nk' not in filepath:
			if 'solan' in filepath:
				print '[qread] - callbacks.onScriptLoad() - call  qnuke.qread.set_all_reads(), qnuke.qread.set_all_writes()'
				import qnuke.qread
				if is_dev:
					reload(qnuke.qread)

				qnuke.qread.set_all_reads()
				qnuke.qread.set_all_writes()
			else:
				print 'DO PELLE SHIT'

def install():
	print 'install callbacks'
	#nuke.addOnCreate(onCreate)
	nuke.addOnScriptLoad(onScriptLoad)