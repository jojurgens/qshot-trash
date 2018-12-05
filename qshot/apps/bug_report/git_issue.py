import json
import requests

# Authentication for user filing issue (must have read/write access to
# repository to add issue to)
USERNAME = 'jojurgens'
PASSWORD = 'Nappetass2'

# The repository to add this issue to
REPO_OWNER = 'qvistenanimation'
REPO_NAME = 'qshot'

def make_github_issue(title, body=None, assignee=None, milestone=None, labels=None):
    '''Create an issue on github.com using the given parameters.'''
    # Our url to create issues via POST
    url = 'https://api.github.com/repos/%s/%s/issues' % (REPO_OWNER, REPO_NAME)
    # Create an authenticated session to create the issue
    session = requests.Session()
    session.auth = (USERNAME, PASSWORD)

    # Create our issue
    issue = {
        'title': title,
        'body': body,
        'assignee': assignee,
        'milestone': milestone,
        'labels': labels
    }
    # Add the issue to our repository
    r = session.post(url, json.dumps(issue))
    if r.status_code == 201:
        print 'Successfully created Issue "%s"' % title
    else:
        print 'Could not create Issue "%s"' % title
        print 'Response:', r.content

if __name__=='__main__':
    while 1:
        title = raw_input('Enter title\n')
        content = raw_input('\nEnter content\n')
        label = raw_input('\nEnter 1 for bug, 2 for minor bug, 3 for wishlist, or nothing\n')
        labels = {'1': ['bug'],
                  '2': ['minor bug'],
                  '3': ['enhancement'],
                  '': []}[label]
        result = make_github_issue(title, content, labels=labels)
        print '-'*100
        import webbrowser
        webbrowser.open_new_tab('https://github.com/qvistenanimation/qshot/issues')
