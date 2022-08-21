from __future__ import print_function
import sys, time, json
from qshot.qsix import raw_input
try:
	import requests
except:
	sys.path.append(r'C:\qvisten_pipeline\python')
	import requests

# The repository to add this issue to
REPO_OWNER = 'qvistenanimation'
REPO_NAME = 'qshot'
URL = 'https://api.github.com/repos/%s/%s/issues' % (REPO_OWNER, REPO_NAME)

def make_github_issue(title, body=None, assignee=None, milestone=None, labels=None, username='', password=''):
	'''Create an issue on github.com using the given parameters.'''
	# Create an authenticated session to create the issue

	# Our url to create issues via POST
	session = requests.Session()
	session.auth = (username, password)

	# Create our issue
	issue = {
        'title': title,
        'body': body,
        'assignee': assignee,
        'milestone': milestone,
        'labels': labels
    }
	# Add the issue to our repository
	r = session.post(URL, json.dumps(issue))
	if r.status_code == 201:
		print('Successfully created Issue "%s"' % title)
		return True
	else:
		print('Could not create Issue "%s"' % title)
		print('Response:', r.content)
		return False

if __name__=='__main__':
	import getpass
	USERNAME = raw_input('Enter your GitHub user name: ')
	PASSWORD = getpass.getpass('Enter your GitHub password: ')

	while 1:
		result = False
		title = raw_input('Enter title\n')
		content = raw_input('\nEnter content\n')
		label = raw_input('\nEnter 1 for bug, 2 for minor bug, 3 for wishlist, or nothing\n')
		labels = {'1': ['bug'],
                  '2': ['minor bug'],
                  '3': ['enhancement'],
                  '': []}[label]

		while result is False:
			result = make_github_issue(title, content, labels=labels,
			                           username=USERNAME, password=PASSWORD)
			if not result:
				print('-' * 100)
				print('Wrong username and/or password. Try again\n')
				time.sleep(0.3)
				USERNAME = raw_input('Enter your GitHub user name: ')
				PASSWORD = getpass.getpass('Enter your GitHub password: ')

		print('-'*100)
		import webbrowser
		webbrowser.open_new_tab('https://github.com/qvistenanimation/qshot/issues')
		print('Create a new issue or close this window:\n')
