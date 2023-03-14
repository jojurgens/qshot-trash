from __future__ import print_function
import os,sys,time
# ------------------------------------------------------------------------------
if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------
from .gmail import GMail
from .message import Message

from qshot import Path

if __name__=='__main__':
	tm = time.time()
	tempfile = sys.argv[1]
	data = Path(tempfile).read(pickle=True)
	print('\nSending bug report mail to %s' % data['recipient'])
	#print pprint.pformat(data)
	gmail = GMail('Qshot <qshotmail@gmail.com>','Qvisten123')

	from email.mime.text import MIMEText
	text = MIMEText(data['data'], 'plain')


	message = Message(to = data['recipient'],
	                  subject = data['subject'],
	                  text = data['text'],
	                  html = data['text'],
	                  attachments = data['attachments'],
	                  sender = 'Qshot <qshotmail@gmail.com>')
	gmail.send(message)
	print('Sent mail in %s seconds', round(time.time()-tm, 3))
	sys.exit(0)
