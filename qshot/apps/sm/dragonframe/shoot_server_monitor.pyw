import os, sys, socket, time
sys.path.append(r'C:\qvisten_pipeline\qshot\qshot-master')
sys.path.append(r'C:\qvisten_pipeline\qshot\qshot-master\external')

SLEEP = 60
HOSTNAME = socket.gethostname()

def check_connection():
	try:
		tm = time.time()
		sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

		server_address = ('localhost', 10000)
		sock.connect(server_address)
		sock.close()
	except Exception as err:
		print(err)
		return False
	return True

def restart_shootserver():
	os.system(r'start python c:\qvisten_pipeline\qshot\qshot-master\qshot\sm\dragonframe\shoot_server.py')

	# Allow some time for server to start, before showing dalog, so that it
	# isnt hidden underneath command window
	time.sleep(2)

	from PyQt4 import QtGui

	qapp = QtGui.QApplication([])
	MSG = ("It appears that ShootServer wasn't running. I have attempted to"
	       " restart it. Please make sure that it is actually running now")
	dlg = QtGui.QMessageBox.critical(None, 'Pretty serious error!', MSG)

	report_message('Restarted shoot_server on %s' % HOSTNAME, 'warn')


def report_message(text,level='debug'):
	import rollbar
	rollbar.init('effcf5ce96b94d7cab965b6a85da686b', 'shoot_server_watcher') # test
	rollbar.report_message(text, level)


if __name__=='__main__':
	# Sleep for a while, to allow enough time for shootserver to actually start
	time.sleep(30)
	i = 0
	while 1:
		i += 1
		if not check_connection():
			restart_shootserver()
		if i % 10 == 0:
			report_message('Heartbeat from %s' % socket.gethostname(), 'debug')
		time.sleep(SLEEP)

##from __future__ import print_function
##import time
##import zmq
##
##def on_recv(message):
##	if not message:
##		return
##	topic = message[0]
##	# Don't log spammy stuff
##	if topic.startswith("natnet/"):
##		return
##	header = " | %10s" % time.asctime() + " | " + topic.encode("utf8") + " | "
##	print(header)
##	for msg in message[1:]:
##		s = msg.encode("utf8")
##		print(s)
##	print()
##
##def monitor(hosts):
##	ctx = zmq.Context.instance()
##	sck = ctx.socket(zmq.SUB)
##	sck.subscribe("")
##	for host in hosts:
##		cxn_string = "tcp://{}:16000".format(host)
##		print("Monitoring: ", cxn_string)
##		sck.connect(cxn_string)
##	while 1:
##		on_recv(sck.recv_multipart())
##	sck.close()
##
##if __name__ == '__main__':
##	monitor(["kr-sm01", "kr-sm02", "kr-sm03", "kr-sm04"])