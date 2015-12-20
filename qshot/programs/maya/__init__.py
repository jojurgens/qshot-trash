class MayaConnection(object):
	_maya_socket = None
	_maya_port = 56790
	def __init__(self, port=_maya_port):
		if not self._maya_socket or self._maya_port != port:
			import socket
			self._maya_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
			self._maya_socket.connect(("127.0.0.1", port))

	def send(self, action, **kwargs):
		kwargs['action']=action
		print 'Send command:', kwargs
		print self._maya_socket.send(str(kwargs))


# ODD AUDIO:
"""
from qshot.api import find
import pymel.all as p
shots = find('Shot', projectname='odd', seqname='q009.0')
audioNodes = {}
for s in shots:
    print s.code, s.audio, s.audio_offset, s.cut_in
    audioNode = p.importFile(s.audio, returnNewNodes=True)
    audioNode[0].rename(s.code.replace('.0','').replace('.','_'))
    audioNodes[s.code] = [s, audioNode[0]]

for au in audioNodes.values():
    au[1].offset = s.cut_in

    # setSoundDisplay q009_s006 1;
"""