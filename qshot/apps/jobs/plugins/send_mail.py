import os, sys
import json
import datetime as dt
os.environ['QSHOT_TEST_DB'] = '1'

from qshot.api.mail import send_mail
from qshot.sql.helpers import execute_query
from qshot.sql.model import Job

def create_job(
	to='',
	subject='',
	body='',
	sender='Qshot <qshot@qvisten.no>',
	job_name='',
	deadline=True,
	print_=True,
	commit=True
):
	"""
	Action handler for creating a new job.

	Args:
	    command (str): Command to execute (e.g., send_mail).
	    deadline (bool): Flag to submit the job to Deadline.
	    to (str): Recipient email address.
	    subject (str): Subject of the email.
	    body (str): Body of the email.
	    sender (str): Sender email address (default: 'Qshot <qshot@qvisten.no>').
	"""
	job = Job(
		code = 'send_mail %s' % (job_name or to),
        command='send_mail',
        deadline=deadline,
        payload={
            'to': to,
            'subject': subject,
            'body': body,
            'sender': sender,
        }
    )
	if commit:
		job.add_to_session(commit=True)
	if print_:
		print("Job created with ID: %s" % job.id)
	return job


def run(qshot_job_id):
	jobs = execute_query("SELECT * FROM Job WHERE `id`=%s" % qshot_job_id)
	if not jobs:
		raise RuntimeError('Job %s not found' % qshot_job_id)
	job = jobs[0]
	execute_query("UPDATE Job SET `status`='run', started='%s' WHERE `id`=%s" % (
		dt.datetime.now().strftime('%Y-%m-%d %H:%M:%S'), qshot_job_id
	))
	payload = json.loads(job['payload'])
	#payload['subject'] += dt.datetime.now().strftime(' %H:%M:%S')
	try:
		send_mail(**payload)
		print("Email sent successfully.")
		execute_query("UPDATE Job SET `status`='fin' WHERE `id`=%s" % qshot_job_id)
	except Exception as err:
		print("Error sending email: %s" % repr(err))
		execute_query("UPDATE Job SET `status`='error' WHERE `id`=%s" % qshot_job_id)
		sys.exit(666)



if __name__=='__main__':
	print(sys.argv)
	run(int(sys.argv[1]))
	sys.exit(0)