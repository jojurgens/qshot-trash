import time
import datetime as dt
print '-'*80
from qshot import Path
current_text = ''
while 1:
	text = Path('c:\qvisten_pipeline\qshot-dev\qshot\programs\dragon\shot.txt').read()
	if text != current_text:
		print '-'*80
		print text
		current_text = text
		time.sleep(0.2)