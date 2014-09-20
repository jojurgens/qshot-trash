import time, sys
from qshot import Path
from gmail import GMail
from message import Message

if __name__=='__main__':
	tm = time.time()
	tempfile = sys.argv[1]
	data = Path(tempfile).read(pickle=True)
	print '\nSending bug report mail to %s' % data['recipient']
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
	print 'Done', round(time.time()-tm, 3)
