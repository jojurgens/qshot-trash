import os
import sys
import time
import datetime as dt
import socket
import requests
import json
import argparse

import qshot
from qshot.api import find
from qshot.sql.model import Job
from qshot.sql.helpers import execute_query, recycle_session
from qshot.api.mail import send_mail
from qshot.apps.jobs.plugins import send_mail


def submit_job(qshot_job_id, job_name, comment):
	"""
	Submits a job to Deadline.

	Args:
	    qshot_job_id (int): The ID of the qshot job.
	    job_name (str): Name of the Deadline job.
	    comment (str): Comment for the Deadline job.

	Returns:
	    dict: Response from the Deadline submission.
	"""
	now = dt.datetime.now()
	minute = (now.minute // 15) * 15
	rounded_time = now.replace(minute=minute, second=0, microsecond=0)

	job_data = {
        "JobInfo": {
            "Plugin": "Python",
            "Name": job_name,
            "Comment": comment,
            "BatchName": "QBash - %s" % rounded_time.strftime('%Y-%m-%d %H:%M'),
            "Priority": 99,
            "TaskTimeoutSeconds": 10,
            "Pool": 'win',
			'OverrideJobFailureDetection':  True,
			'FailureDetectionJobErrors':    10, #  number of errors it takes to trigger a job failure
			'OverrideTaskFailuredetection': True,
			'FailureDetectionTaskErrors':   1,
			'FailureDetectionTaskErrors':   10
            },
        "PluginInfo": {
            "Version": "2.7",
            "ScriptFile": r'\\storage\pipeline\pipeline\qscripts\qshot\qshot-jobs\qshot\apps\jobs\plugins\send_mail.py',
            "Arguments": str(qshot_job_id),
            },
        "AuxFiles": []
    }

	response = requests.post(
        'http://deadline.qvisten.no:8082/api/jobs',
        headers={
            'Content-Type': 'application/json',
            'Accept': 'application/json'
            },
        data=json.dumps(job_data)
    )

	if response.status_code == 200:
		print('Submitted Deadline Job %s.' % response.json()['_id'])
		return response.json()
	else:
		print('Failed to submit Deadline job:' + response.text)
		return {}


def process_qshot_job(qs_job):
	"""
	Processes a job by submitting it to Deadline and updating its status.
	"""
	data = dict(
        code=qs_job['code'],
        id=qs_job['id'],
        date=qs_job['created_at'].strftime('%Y-%m-%d %H:%M:%S'),
        user=os.getenv('USERNAME'),
        host=socket.gethostname()
    )
	execute_query("UPDATE Job SET `status`='queue' WHERE `id`=%s" % qs_job['id'])
	djob_name = 'QsJob {id}: {code}'.format(**data)
	comment = '{date} ({user}, {host})'.format(**data)
	result = submit_job(qs_job['id'], djob_name, comment)

	if result:
		execute_query(
            "UPDATE Job SET"
            " `status`='pend',"
            " execution_id='{deadjob_id}',"
            " submitted='{submitted}'"
            " WHERE `id`={qs_id}".format(
                deadjob_id=result['_id'],
                submitted=dt.datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                qs_id=qs_job['id']
            )
        )
	else:
		execute_query(
            "UPDATE Job SET `status`='wtg', execution_id=''"
            " WHERE `id`=%s" % qs_job['id']
        )


def main():
	parser = argparse.ArgumentParser(
        description="Combined script for managing jobs, submitting to Deadline, and sending emails."
    )

	subparsers = parser.add_subparsers(dest='action', help='Available actions')

	# Parser for creating a job
	send_mail_parser = subparsers.add_parser('send_mail', help='Create a new job')
	send_mail_parser.add_argument('--to', required=True, help='Recipient email address')
	send_mail_parser.add_argument('--subject', required=True, help='Email subject')
	send_mail_parser.add_argument('--body', required=True, help='Email body')
	send_mail_parser.add_argument('--sender', default='Qshot <qshot@qvisten.no>', help='Sender email address')
	send_mail_parser.add_argument('-d', '--deadline', action='store_true', help='Submit job to Deadline')
	send_mail_parser.add_argument('-j', '--job_name', type=str)
##	send_mail_parser.add_argument('-testdb', action='store_true')

	# Parser for running the job runner
	run_parser = subparsers.add_parser('run', help='Run the job runner')
	run_parser.add_argument('-c', '--continous', action='store_true', help='Run continously')
	parser.add_argument('-testdb', action='store_true')

	args = parser.parse_args()

	if args.action == 'send_mail':
		send_mail.create_job(
			deadline=args.deadline,
			job_name=args.job_name,
			to=args.to,
			subject=args.subject,
			body=args.body,
			sender=args.sender
		)
	else:
		parser.print_help()


if __name__ == '__main__':
	# create_job send_mail -d --to jo@qvisten.no --subject foo --body "hello, man"
	# send_mail -d --to jo@qvisten.no,jojurgens@gmail.com --body "Hey, look! BOOBS!" --body "Qshot deadline test"
	# run -c
	main()
