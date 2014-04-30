import os, sys
import pprint
import nuke
from qnuke.main import get_projectname, get_shotname, get_seqname
import qshot
from qshot.lib.qpath import Path

# ------------------------------------------------------------------------------
# temp hack for importing qshot
try:
	import qshot
except:
	import sys
	if 'jj' in __file__:
		sys.path.append(r'S:\pipeline\qscripts\qscripts_jj\qscripts\packages\qshot\qshot_1_5_2')
	else:
		sys.path.append(r'S:\pipeline\qscripts\qscripts_beta\qscripts\packages\qshot\qshot_1_5')

	import qshot
	print qshot

# ------------------------------------------------------------------------------

USERNAME = os.environ.get('USER', os.environ.get('USERNAME'))
NUKE_SKIP_QREAD = os.environ.get('NUKE_SKIP_QREAD', USERNAME=='qube')

print '-'*80
print '[qread] - USERNAME:', USERNAME
print '[qread] - NUKE_SKIP_QREAD: %s (%s)' % (NUKE_SKIP_QREAD, os.environ.get('NUKE_SKIP_QREAD'))
print '-'*80
# ------------------------------------------------------------------------------


def get_qknobs(node):
	knobs = {} # [(kn.name(), kn.getValue()) for kn in node.allKnobs()]
	for knob in [kn for kn in node.allKnobs() \
		         if kn.name().startswith('q_') and kn.value() is not '']:
		# and kn.name() not in ignore_knobs]:
		knobs[knob.name().replace('q_', '') ] = knob.value()

	if knobs.get('custom'):
		try:
			knobs.update(eval(knobs['custom']))
			#del(knobs['custom'])
		except:
			raise Exception(('Failed to execute code in the q_custom field. '
						     'Make sure it\'s empty or a correctly formatted Python dict'))

	return knobs


def get_layer(qReadNode, **kwargs):
	print '[qread] - get_layer(%s, **%s)' % (qReadNode.name(), kwargs)
	if NUKE_SKIP_QREAD:
		print '[qread] - ABORT get_layer()'
		return

	knobs = get_qknobs(qReadNode)
	knobs.update(kwargs)

	project = knobs.pop('projectname', get_projectname())
	shotname = knobs.pop('shotname', get_shotname())

	if not all([x in shotname for x in ('q','s','.')]):
		print ("WARNING: Improperly formatted shot name: '%s'" % shotname)

	if knobs['footage_loaded']:
		return 'footage_loaded'

	for k in ('footage_loaded', 'qreadVersion', 'refresh'):
		knobs.pop(k,'')

	import qshot.solan.solan_projectpaths as solan_paths
	reload(solan_paths)
	print "solan_paths.SolanProjectPaths().get_layer(shotname='%s', **%s)" % (shotname, knobs)

	prp = solan_paths.SolanProjectPaths()
	pth = prp.get_layer(shotname=shotname, **knobs)

	return pth



def set_reader_paths(qReadNode):
	print '[qread] - set_reader_paths(%s)' % qReadNode.name()
	if NUKE_SKIP_QREAD:
		print '[qread] - ABORT set_reader_paths() - Abort qRead'
		return

	if qReadNode['q_footage_loaded'].value():
		print '%s: Footage already loaded' % qReadNode.name()
		return

	pth = get_layer(qReadNode)

	if pth.status=='ok':
		print '[qread] - found footage: ',pth
	else:
		print '[qread] - no footage, or errors:', pth

	if pth.status=='missing':
		qReadNode['file'].setValue('')
		qReadNode['proxy'].setValue('')
		qReadNode['label'].setValue('[value q_layer] [value q_version]')
		ppth = pth.str.replace('t666','[take]').replace('v777','[version]')
		print '[qread] - %s - No footage found: %s' % (qReadNode.name(), ppth)
		return
	else:
		print '[qread] - %s - Found footage: %s' % (qReadNode.name(), pth)

	qReadNode['file'].setValue(pth)
	layer_proxy = get_layer(qReadNode, format='jpegNoCrop')
	qReadNode['proxy'].setValue(layer_proxy)

	qReadNode['q_footage_loaded'].setValue(1)
	qReadNode['q_version'].setValue(str(pth.version))
	qReadNode['label'].setValue('[value q_layer] [value q_version]\n%s' % pth.name)

	# set frame ranges to first and last file in image sequence
	qReadNode['first'].setValue(pth.framerange[0])
	qReadNode['last'].setValue(pth.framerange[1])
	qReadNode['origfirst'].setValue(pth.framerange[0])
	qReadNode['origlast'].setValue(pth.framerange[1])

	# if solan, update custom
	custom_args = eval(qReadNode['q_custom'].value())
	custom_args['take'] = pth.take
	qReadNode['q_custom'].setValue(str(custom_args))


	# if master layer, also set project in/out
	if pth.layer == 'animation': # is_master()
		nuke.root().knob('first_frame').setValue(pth.framerange[0])
		nuke.root().knob('last_frame').setValue(pth.framerange[1])

	return pth


def set_writer_paths(writeNode):
	print '[qread] - set_writer_paths(%s)' % writeNode.name()
##	if NUKE_SKIP_QREAD:
##		prinxt '[qread] - ABORT set_writer_paths() - Abort qRead'
##		return

	projectname = writeNode.knob('q_projectname').value() or get_projectname()
	rootdir = writeNode.knob('q_rootdir').value() or 'N:/%s/footage' % projectname
	seqname = writeNode.knob('q_seqname').value() or get_seqname()
	shotname = writeNode.knob('q_shotname').value() or get_shotname()
	file_type = writeNode.knob('file_type').value() or 'dpx'

	path_template = writeNode.knob('q_path_template').value()\
	    or ('%(rootdir)s/%(seqname)s/shots/%(shotname)s/output_comp/v001/'
	        '%(shotname)s_comp_v001.%%0[value q_padding]d.%(file_type)s')

	pth = path_template % locals()
	pth = os.path.normpath(pth).replace('\\', '/')

	# set jpeg path
	jpegNodes = [n for n in nuke.allNodes('Write') \
	             if n.name()==writeNode.name().replace('master', 'jpeg')]
	[jpn['file'].setValue(pth.replace('.exr','.jpeg').replace('.dpx','.jpeg')) for jpn in jpegNodes]

##	if 'jpeg' in writeNode.name():
##		mainNode = [n for n in nuke.allNodes('Write') \
##		            if n.name()==writeNode.name().replace('jpeg', 'exr')\
##		            or n.name()==writeNode.name().replace('jpeg', 'dpx')]
##
##jpegNodes =
##[jpn['file'].setValue('') for jpn in jpegNodes]
##
##
##		jpeg = pth.replace('_exr', '_jpeg').replace('_dpx', '_jpeg')
##		writeNode['file'].setValue(jpeg)
##	else:

	writeNode['file'].setValue(pth)
	writeNode['file_type'].setValue(file_type)
	writeNode['q_path_preview'].setValue(nuke.filename(nuke.thisNode()))

	#writeNode['proxy'].setValue(pth + 'png')
	return pth


def set_all_reads():
	print '[qread] - set_all_reads()'
	if NUKE_SKIP_QREAD:
		print '[qread] - ABORT set_all_reads()'
		return

	qreaders = nuke.allNodes('qRead')
	if qreaders:
		for n in qreaders:
			set_reader_paths(n)
		print '[qread] - Executed qRead script on %i qRead nodes' % len(qreaders)
	else:
		print '[qread] - Found no qRead nodes'

def set_all_writes():
	print '[qread] - set_all_writes()'
	if NUKE_SKIP_QREAD:
		print '[qread] - ABORT set_all_writes()'
		return

	qwriters = [w for w in nuke.allNodes('Write') \
	            if w.name().lower().startswith('qwrite') \
	            and 'master' in w.name().lower()]
	if qwriters:
		for n in qwriters:
			set_writer_paths(n)
		print '[qread] - Executed qWrite script on %i qWrite nodes' % len(qwriters)
	else:
		print '[qread] - Found no qWrite nodes'

"""
os.environ.update({
    'NUKE_INPUT': 'skdjkdj',
    'NUKE_OUTPUT_EXR': 'skdjkdj',
    'NUKE_OUTPUT_JPEG': 'skdjkdj',
    'NUKE_STARTFRAME': '39',
    'NUKE_ENDFRAME': '121',
})
"""


def set_denoise_framerange():
	print '[qread] - set_denoise_framerange()'
	readNode = nuke.allNodes('Read')[0]
	readNode['first'].setValue(int(os.environ['NUKE_STARTFRAME']))
	readNode['last'].setValue(int(os.environ['NUKE_ENDFRAME']))
	print '[qread] - Set framerange: %s-%s' % (os.environ['NUKE_STARTFRAME'], os.environ['NUKE_ENDFRAME'])
	#readNode['first'].setValue(os.environ['NUKE_STARTFRAME'])
	#readNode['last'].setValue(os.environ['NUKE_ENDFRAME'])



"""
if __name__=='__main__':
    def demo():
        import pprint
        qreaders = {}
        for qread in nuke.allNodes('qRead'):
            print 'reader:', qread.name()
            print pprint.pformat(get_qknobs(qread))

        print get_layer(qread)
        print pprint.pformat(qreaders)


    demo()


project, seq, shot = get_projectname(), get_seq(), get_shotname()
knobs = get_qknobs(qread)
from qshot.solan.solan_projectpaths import SolanProjectPaths
args = dict([(k.replace('q_', ''), v) for k,v in knobs.items()])
args.pop('footage_loaded')
args.pop('custom')
print args
SolanProjectPaths().get_layer(seq, shot, **args)

"""






