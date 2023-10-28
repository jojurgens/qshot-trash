"""
Receives a list of stuff from DragonFrame (through a bat file) every time a frame is shot: ::

    python shoot_callback.py -seq q666-0 -shot s001-0 -take main-t1 -action CC -frame 7 -exposure 1 -exposure_name X1 -image_path "C:\qvisten\kardemommeby\SHOOTING\q666-0_s001-0.dgn\q666-0_s001-0_Take_main-t1\q666-0_s001-0_main-t1_X1\q666-0_s001-0_main-t1_X1_0001.cr2"

In Dragonframe, go to the Advanced tab of Preferences and choose the
corresponding bat file in the same folder as this script for Action Script.

Arguments should be obvious, except "Action" which can be one of the following:

 "POSITION" is sent whenever Dragonframe moves to a new frame.
   This is probably what you want to use. After shooting
   frame 10, when Dragonframe is ready to capture frame 11, it
   sends "POSITION 11".

 "SHOOT" happens immediately before shooting.

 "DELETE" happens immediately before deleting.

 "CC" is capture complete. There is an additional argument,
   the file name of the main downloaded image.

 "FC" is frame complete. There is an additional argument,
   the file name of the main downloaded image.

 "TEST" is test shot complete. There is an additional argument,
   the file name of the main downloaded image.

 "EDIT" means a timeline edit (cut/copy/paste frames) is
   complete.

 "CONFORM" means a conform edits is complete.

"""
from __future__ import print_function
import six

# -seq slate -shot 1073 -take NisseMann-t1 -action SAVE -frame 1 -exposure 1 -exposure_name X1 -image_path G:\\My Drive\\Dragonframe\\slate_1073.dgn\\slate_1073_Take_NisseMann-t1\\take.xml
import os, sys, time
import datetime as dt
import argparse
import socket
import json

TM = time.time()
WRITE_LOG = True
HOSTNAME = socket.gethostname()
USERNAME = os.getenv('USERNAME', os.getenv('USER'))

def send_message(message):
	tm = time.time()
	sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

	server_address = ('localhost', 10000)
	print('Connecting to %s port %s' % server_address)
	sock.connect(server_address)
	print('Connected in %s seconds' % (time.time()-tm))
	tm = time.time()
	try:
		sock.sendall(message)
	finally:
		sock.close()
	print('Sent message in %s seconds' % (time.time()-tm))

def send_zmq_message(message):
	import zmq
	ctx = zmq.Context.instance()
	sck = ctx.socket(zmq.PUSH)
	sck.connect("tcp://127.0.0.1:10001")
	sck.send_multipart(["dragon_cb", message])
	sck.close()
	# print("Reply:", sck.recv_multipart())

def report_error(exception):
	sys.path.append(r'C:\qvisten_pipeline\qshot\qshot-master')
	sys.path.append(r'C:\qvisten_pipeline\qshot\qshot-master\external')
	import rollbar
	rollbar.init('effcf5ce96b94d7cab965b6a85da686b', 'shoot_callback') # test
	rollbar.report_exc_info()

if __name__=='__main__':
	if WRITE_LOG:
		LOGDIR = os.path.join(os.path.dirname(__file__), 'logs')
		if not os.path.exists(LOGDIR):
			os.mkdir(LOGDIR)
		NOW = dt.datetime.now().strftime('%Y-%m-%d_%H.%M.%S')

		STDOUT = LOGDIR + '/%s_STDOUT.txt' % NOW
		STDERR = LOGDIR + '/%s_STDERR.txt' % NOW

		sys.stderr = open(STDERR, 'w')
		sys.stdout = open(STDOUT, 'w')

	parser = argparse.ArgumentParser()
	parser.add_argument('-seq')
	parser.add_argument('-shot')
	parser.add_argument('-take')
	parser.add_argument('-action')
	parser.add_argument('-frame')
	parser.add_argument('-exposure')
	parser.add_argument('-exposure_name')
	parser.add_argument('-image_path', nargs=argparse.REMAINDER)

	args = parser.parse_args()
	if args.image_path:
		args.image_path = ' '.join(args.image_path) # Work around for space bug
	print(sys.argv)
	message = json.dumps(vars(args))
	print('Message: ' + message)
	try:
		send_message(message)
	except Exception as err:
		print('Total wrongess')
		report_error(err)
		six.reraise(*sys.exc_info())
	#send_zmq_message(message)

	print('Finished in %s sec' % (time.time()-TM))

	if WRITE_LOG:
		# Close the error output file and delete it.
		# Since we made it here, we can assume everything worked
		sys.stderr.close()
		os.remove(STDERR)
		#-seq slate -shot 1073 -take NisseMann-t1 -action SAVE -frame 1 -exposure 1 -exposure_name X1 -image_path G:\\My Drive\\Dragonframe\\slate_1073.dgn\\slate_1073_Take_NisseMann-t1\\take.xml

