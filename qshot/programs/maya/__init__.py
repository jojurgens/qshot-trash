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