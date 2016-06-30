##class MayaConnection(object):
##	_maya_socket = None
##	_maya_port = 56790
##	def __init__(self, port=_maya_port):
##		if not self._maya_socket or self._maya_port != port:
##			import socket
##			self._maya_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
##			self._maya_socket.connect(("127.0.0.1", port))
##
##	def send(self, action, **kwargs):
##		kwargs['action']=action
##		print 'Send command:', kwargs
##		print self._maya_socket.send(str(kwargs))




##from qshot.api import find
##import pymel.all as p
##shots = find('Shot', projectname='odd', seqname='q009.0')
##audioNodes = {}
##for s in shots:
##    print s.code, s.audio, s.audio_offset, s.cut_in
##    audioNode = p.importFile(s.audio, returnNewNodes=True)
##    audioNode[0].rename(s.code.replace('.0','').replace('.','_'))
##    audioNodes[s.code] = [s, audioNode[0]]
##
##for au in audioNodes.values():
##    au[1].offset = s.cut_in
##
##    # setSoundDisplay q009_s006 1;

##import pymel.all as p
##import qshot.programs.maya.commands as qmc
##import qshot.programs.maya.sequencer_setup as sequencer_setup
##from qshot import Path
##
##try:
##	# Pqshot 3
##	from qshot.api import find
##	import pymel.all as p
##	db_shots = find('Shot', projectname='odd', seqname='q009.0')
##except:
##	# qshot 2.4a
##	from qshot.api.find import find
##	db_shots = find('Shot', projectname='odd', seqname='q009.0').execute()
##db_shots = dict((s.code,s) for s in db_shots)
##
### make dict of shotNode, dbShot, audio (set to None by default)
##shotNodes = qmc.getShotNodes()
##shots = {}
##for node in shotNodes: #
##	shotname = node.shotName.get()
##	shots[shotname] = [node, db_shots[shotname], None]
##
### import the audio files and link them to the shots
##
##try:
##	# delete previous imported audios while testing
##	p.delete(shotAudioNodes)
##except:
##	pass
##
##shotAudioNodes = []
##for shotname, (shotNode, dbShot, audioNode) in shots.items():
##	if Path(dbShot.audio).exists():
##		audioNode = p.importFile(dbShot.audio, returnNewNodes=True)
##		if not audioNode:
##			# pobabkly exists in scene alreay, deal with it later
##			continue
##		audioNode
##		audioNode.rename(dbShot.code.replace('.0','').replace('.','_')+'_audio')
##		shots[shotname][2] = audioNode
##		#def connectAudio(shotNode, audioNode, audioType='Sequence', setOffset=False):
##		sequencer_setup.connectAudio(shotNode, audioNode, 'Shot', setOffset=True)
##		shotAudioNodes.append(audioNode)
##
##
##nodesData = {}
##
##
##p.select(au[1])
##
##p.sceneName().parent.startfile()
##
##import qshot.programs.maya.commands as qmc
##for node in qmc.getShotNodes():