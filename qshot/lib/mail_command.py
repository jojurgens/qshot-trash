from qshot import Path
import pprint
from qlib.mail.qmail import send_mail


if __name__=='__main__':
	import sys
	tempfile = sys.argv[1]
	data = Path(tempfile).read(pickle=True)
	print 'Sending bug report mail to %s' % data['recipient']
	#print pprint.pformat(data)
	send_mail(data['recipient'],
	          data['subject'],
	          data['text'])