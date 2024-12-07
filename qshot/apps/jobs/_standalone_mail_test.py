import os, sys
import requests
import json
import socket
import datetime as dt
sys.path.insert(0, r'C:\qvisten_pipeline\qshot\qshot-master')

DATA = {
	'user': os.getenv('USERNAME'),
	'hostname': socket.gethostname(),
	'date': dt.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
}

from qshot.core import credentials
CREDENTIALS = credentials.rest_credentials()

if __name__=='__main__':	
	response = requests.post(
		'https://api.qvisten.no/qapi/v1/email/send/qshotmail',
		headers = {
			'Content-Type': 'application/json',
			'Accept': 'application/json',
			'Accept': 'application/json',
			'Q-App-Name': CREDENTIALS.api_name,
			'Q-Api-Key': CREDENTIALS.api_key
		},
		data = json.dumps({
			'to': DATA['user']+'@qvisten.no',
			'subject': "MAIL TEST - {user}/{hostname}".format(**DATA),
			'body': "Testing Shhmesting {date}".format(**DATA),
			'sender': 'Qshot <qshot@qvisten.no>'
		})
	)
	
	if response.status_code == 200:
		print('Sent mail with QApi {qapi_version}'.format(**response.json()))
	else:
		print('Failed to submit Deadline job:' + response.text)
