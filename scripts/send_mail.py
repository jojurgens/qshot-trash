from __future__ import print_function
import os, sys, time

# sys.path.insert(1, '../') - why doesnt this work?
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from qshot.lib.gmail.gmail import GMail
from email.mime.text import MIMEText
from qshot.lib.gmail.message import Message

from qshot import Path

if __name__=='__main__':
	import argparse
	parser = argparse.ArgumentParser()
	parser.add_argument('to')
	parser.add_argument('subject')
	parser.add_argument('message')
	args = parser.parse_args()

	gmail = GMail('Qshot <qshotmail@gmail.com>', 'Qvisten123')

	text = MIMEText(args.message, 'plain')

	message = Message(to = args.to,
	                  subject = args.subject,
	                  text = args.message,
	                  html = args.message,
	                  sender = 'Qshot <qshotmail@gmail.com>')
	gmail.send(message)
