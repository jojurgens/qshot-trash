import os
import requests
import json
import socket
import datetime as dt

DATA = {
	'user': os.getenv('USERNAME'),
	'hostname': socket.gethostname(),
	'date': dt.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
}


if __name__=='__main__':
	job_data = {
		"JobInfo": {
			"Plugin": "CommandLine",
			"Name": "Deadline REST Test {user} {hostname} - {date}".format(**DATA),
			"BatchName": "REST Test",
			"Priority": 99,
			"TaskTimeoutSeconds": 30,
			"Pool": 'win',
		},
		"PluginInfo": {
			"Executable": r"C:\Python27\python.exe",
			"CommandLine": '-c "import ssl, sys; print(\'%s\\n%s\' % (ssl.OPENSSL_VERSION, sys.version)); sys.exit(0)"'
		},
		'AuxFiles': []
	}
	
	
	response = requests.post(
		'http://deadline.qvisten.no:8082/api/jobs',
		headers = {
			'Content-Type': 'application/json',
			'Accept': 'application/json'
		},
		data = json.dumps(job_data)
	)
	
	if response.status_code == 200:
		print('Submitted Deadline Job %s.' % response.json()['_id'])
	else:
		print('Failed to submit Deadline job:' + response.text)
