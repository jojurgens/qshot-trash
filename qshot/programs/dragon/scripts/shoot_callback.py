"""
In Dragonframe, go to the Advanced tab of Preferences
 and choose this file for Action Script.

 Arguments should be obvious, except "Action" which can
 be one of the following:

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

import os, sys, time
import datetime as dt
import argparse
import socket

TM = time.time()
WRITE_LOG = True
HOSTNAME = socket.gethostname()
USERNAME = os.getenv('USERNAME', os.getenv('USER'))

def what_happened(args):
	shotname = '%s_%s' % (args.seq.replace('-', '.'), args.shot.replace('-', '.'))
	take, frame, exposure, image = args.take, args.frame, args.exposure, args.image_path
	image_relpath = image.split('SHOOTING\\')[-1]
	DATA = str({'image': image, 'take': take, 'frame': frame, 'exposure': exposure})
	if args.action=='POSITION':
		sys.exit(0)
	elif args.action=='SHOOT':
		message = 'Shooting          {shotname} {take} - frame {frame}, exposure {exposure} {image_relpath}#{DATA}'
	elif args.action=='CC':
		message = 'Capture Complete: {shotname} {take} - frame {frame}, exposure {exposure}\n\t{image_relpath}#{DATA}'
	elif args.action=='FC':
		message = 'Frame Complete:   {shotname} {take} - frame {frame}, exposure {exposure} {image_relpath}#{DATA}'
	elif args.action=='SAVE':
		message = 'Saved take {image_relpath}#{DATA}'
	elif args.action=='EDIT':
		message = 'Edited take {shotname} {take} - frame {frame}, exposure {exposure} {image_relpath}#{DATA}'
	else:
		message = args.action
	message = message.format(**locals())
	return message


def send_message(message):
	sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

	server_address = ('localhost', 10000)
	print('Connecting to %s port %s' % server_address)
	sock.connect(server_address)

	try:
		sock.sendall(message)
	finally:
		sock.close()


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
	parser.add_argument('-image_path')
	args = parser.parse_args()

	print(sys.argv)
	message = what_happened(args)
	print('Message: ' + message)
	send_message(message)
	print('Finished in %s sec' % (time.time()-TM))

	if WRITE_LOG:
		# Close the error output file and delete it.
		# Since we made it here, we can assume everything worked
		sys.stderr.close()
		os.remove(STDERR)
	##import time
	##time.sleep(5)


