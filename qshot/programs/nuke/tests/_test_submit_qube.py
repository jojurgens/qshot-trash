"""
NUKE PACKAGE PLACEHOLDER FOR UNITTESTING

qRead/Qube submit updates:

- Numerous bug fixes. More helpful warnings from qRead when something is wrong.

- Refuses to render if Proxy Mode is on.

- Refuses to render if read or write nodes contain local paths. Disable the
  nodes in question or fix the path.

- Refuses to render if any write nodes are missing the output path. Disable the
  nodes in question or fix the path.

- Automatically detects Sapphire and NeatVideo nodes and sets Qube group
  accordingly. (This ignores disabled nodes, so if you just want to render
  something and not have to wait forever for the Sapphire license to become
  available, just disable any Sapphire nodes in Nuke.)

- NeatVideo license errors will now cause Qube jobs to fail rather than render
  with watermark.

  If you still get watermarks, tell me which job in Qube had errors.
  Qube parses the output text looking for errors, but needs to be told *what*
  text should be recognized as errors (for example "'OFXcom.absoft.neatvideo_v2':
  unknown command")

- Automatically detects if you're using the correct Nuke version - Nuke 6.3v8
  for Pelle; Nuke 7 for everything else. It then asks you if you want to use
  the correct version. If you click Cancel, the job will be submitted to
  whichever version you're currently running. If you click Ok, the correct
  version is used - so no need to restart to submit a job correctly.
"""

'''
import qrender.submit.submit_nuke as sub
reload(sub)
sub.submit_from_nuke(gui=True, submitted_from='skurkefitta')
'''
import qshot.programs.nuke.dummy_nuke as dummy_nuke
nuke = dummy_nuke.DummyNuke()

def get_dummy_nodes(nodetype):
	nodeclass = dummy_nuke.Write
	if nodetype.lower() == 'read':
		nodeclass = dummy_nuke.Read

	return [nodeclass(nodetype.capitalize()+'1', [('file', '/render/shot1/shot1.%04d.exr')]),
            nodeclass(nodetype.capitalize()+'2', [('file', '/render/shot1/shot1.%04d.jpeg')])]

def assert_values(data, values):
	for key, expect in values:
		if data[key] != expect:
			raise AssertionError("%s is '%s'; expected '%s'" %(key, data[key], expect))

def teardown():
	import qshot.programs.nuke.submit_qube as sub

	nuke._VALUES['nodes']['Write'] = get_dummy_nodes('write')
	nuke._VALUES['nodes']['Read']  = get_dummy_nodes('read')
	nuke._VALUES['messages']  = []
	nuke._VALUES['proxy'] = ''
	nuke._VALUES['plugins']['sapphire'] = False
	nuke._VALUES['plugins']['neatvideo'] = False


def test():
	import qshot.programs.nuke.submit_qube as sub
	sub1 = sub.submit_from_nuke('/myProject/myNukeComp.nk', UNITTEST=True)
	assert_values(sub1['env'], [
		('FOUNDRY_LICENSE_FILE', r'\\QLICENSE\license\foundry_client.lic')])


	assert_values(sub1, [('groups', 'nuke'),
		                  ('priority', 40),
		                  ('reservations', 'host.processors=1+,global.nuke=1')])

def test_plugins():
	import qshot.programs.nuke.submit_qube as sub
	sapphire_job = [('groups', 'nuke_sapphire'),
		            ('priority', 40),
		            ('reservations', 'host.processors=1+,global.nuke=1,global.sapphire=1')]
	neatvideo_job = [('groups', 'nuke_neatvideo'),
		             ('priority', 39),
		             ('reservations', 'host.processors=1+,global.nuke=1,global.neatvideo=1')]
	sapphire_and_neatvideo_job = [('groups', 'nuke_sapphire'),
		                          ('priority', 40),
		                          ('reservations', 'host.processors=1+,global.nuke=1,global.sapphire=1,global.neatvideo=1')]

	sub1 = sub.submit_from_nuke('/myProject/myNukeComp.nk', sapphire=True, UNITTEST=True)
	assert_values(sub1, sapphire_job)

	#nuke._enablePlugins('neatvideo', True)
	sub2 = sub.submit_from_nuke('/myProject/myNukeComp.nk', neatvideo=True, UNITTEST=True)
	assert_values(sub2, neatvideo_job)

	sub2 = sub.submit_from_nuke('/myProject/myNukeComp.nk', sapphire=True, neatvideo=True, UNITTEST=True)
	assert_values(sub2, sapphire_and_neatvideo_job)

	"""
	sapphire on all nuke machines?
		nuke._VALUES['plugins']['sapphire'] = True
		sub3 = sub.submit_from_nuke('/myProject/myNukeComp.nk', UNITTEST=True)
		assert_values(sub3, sapphire_job)
	"""
	"""
	neatvideo on all nuke machines?
	nuke._VALUES['plugins']['sapphire'] = False
	nuke._VALUES['plugins']['neatvideo'] = True
	sub4 = sub.submit_from_nuke('/myProject/myNukeComp.nk', UNITTEST=True)
	assert_values(sub4, neatvideo_job)


	nuke._VALUES['plugins']['sapphire'] = True
	nuke._VALUES['plugins']['neatvideo'] = True
	sub4 = sub.submit_from_nuke('/myProject/myNukeComp.nk', UNITTEST=True)
	assert_values(sub4, neatvideo_job)
	"""
	sub5 = sub.submit_from_nuke('/myProject/myNukeComp.nk', neatvideo=False, UNITTEST=True)
	assert_values(sub5, [('groups', 'nuke'),
		                  ('priority', 40)])

	teardown()



##def test_has_local_paths():
##	import qshot.programs.nuke.submit_qube as sub
##
##	nuke._VALUES['proxy'] = 'c:/lalala'
##	sub_proxy = sub.submit_from_nuke('xxx', UNITTEST=True)
##	assert sub_proxy is None
##	assert nuke._VALUES['messages'] == ["Can't submit to the renderfarm when Proxy is on."]
##	teardown()
##
### only testing this for write nodes right now, dont know if there are any checks for readnodes
####	for nodetype in ('write', 'read'):
##	nodetype = 'write'
##	if 1:
##		# Test submit with NO writenodes
##		Nodetype = nodetype.capitalize()
##		nuke._VALUES['nodes'][Nodetype] = []
##		sub_no_writenodes = sub.submit_from_nuke('xxx', UNITTEST=True)
##		assert sub_no_writenodes is None
##		assert nuke._VALUES['messages'] == ['No enabled Write nodes found']#%Nodetype]
##		teardown()
##
##		#---------------------------------------------------------------------------
##
##		# test happy after teardown
##		sub_ok = sub.submit_from_nuke('xxx', UNITTEST=True)
##		assert sub_ok is not None


##	writenodes = nuke._VALUES['nodes']['Write']
##	writenodes[0]._knobs['file']._value = 'c:/localShit'
##	sub_local_writepath = sub.submit_from_nuke('xxx', UNITTEST=True)
##	assert sub_local_writepath is None
##	assert nuke._VALUES['messages'] == [("Can't submit to the renderfarm. "
##                                        "%s1 has local output path.\nPlease fix, or disable the node" % Nodetype)]
# teardown()

def test_enabled_writenodes():
	# Test submit with no ENABLED writenodes
	# setup
	import qshot.programs.nuke.submit_qube as sub
	writenodes = nuke._VALUES['nodes']['Write']
	nuke.allNodes('Write')
	writenodes[0]._knobs['disable']._value = True
	writenodes[1]._knobs['disable']._value = True

	sub_no_writenodes = sub.submit_from_nuke('xxx', UNITTEST=True)
	assert sub_no_writenodes is None
	assert nuke._VALUES['messages'] == ['No enabled Write nodes found']
	teardown()

def main():
	test_plugins()
	test()
##	test_has_local_paths()
	test_enabled_writenodes()

if __name__=='__main__':
	main()




"""
##if __name__=='__main__':
##    from qshot.solan.solan_projectpaths import SolanProjectPaths
##
##    SEQ, SHOT = ('q002.0', 'q005.0_s001.0')
##    args = {'layer': 'animation', 'version': '', 'take':''}
##
##    prp = SolanProjectPaths()
##    pth_source = prp.get_layer('q002.0', 'q002.0_s001.0',
##                               layer='animation',
##                               take=1,
##                               location='grExports')
##    pth_dest = prp.get_layer('q002.0', 'q002.0_s001.0',
##                             #version = 1,
##                             layer='animation',
##                             take=1)
##    pth_dest_jpeg = pth_dest.replace('.exr', '.jpeg').replace('.dpx', '.jpeg')
##
##    import time
##    TM = time.time()
##    jobs = 10
##    for i in range(jobs):
##        tm = time.time()
##        qube_submit(pth_source, pth_dest, pth_dest_jpeg, pth_source.framerange, 'day')
##        print '%s\nSubmit %i in  %s seconds\n%s' % (('-'*80), i, round(time.time()-tm, 4), ('-'*80))
##    print 'Submitted all in %s seconds' % round(time.time()-TM, 4)
"""
# S:/pipeline/qscripts/qScripts_current/qscripts/apps/nuke
# S:/pipeline/qscripts/qScripts_jj/qscripts/apps/nuke_pelle2


