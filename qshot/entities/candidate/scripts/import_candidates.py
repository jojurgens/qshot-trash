# -*- coding: utf-8-*-
"""
pip install httplib2
pip install oauth2client
pip install --upgrade google-api-python-client
conda install google-api-python-client
"""
import os, sys, time
import datetime as dt
import pandas as pd
import httplib2
from apiclient import discovery
from oauth2client import client
from oauth2client import tools
from oauth2client.file import Storage

print 'Python: %s' % sys.executable
print 'Script: %s' % __file__

if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)

from qshot import api, Path, ROOT_PACKAGE
import qshot.lib.helpers as h

"""
# Somehow this made Jupyter lay an egg
try:
    import argparse
    flags = argparse.ArgumentParser(parents=[tools.argparser]).parse_args()
except ImportError:
    flags = None
"""
flags = None

# If modifying these scopes, delete your previously saved credentials
# at ~/.credentials/sheets.googleapis.com-python-quickstart.json
SCOPES = 'https://www.googleapis.com/auth/spreadsheets.readonly'
CLIENT_SECRET_FILE = r"C:\qvisten_pipeline\qshot_cred.json"
APPLICATION_NAME = 'Qshot Balooba'

def get_credentials():
	"""Gets valid user credentials from storage.

	If nothing has been stored, or if the stored credentials are invalid,
	the OAuth2 flow is completed to obtain the new credentials.

	Returns:
	    Credentials, the obtained credential.
	"""
	home_dir = os.path.expanduser('~')
	credential_dir = os.path.join(home_dir, '.credentials')
	if not os.path.exists(credential_dir):
		os.makedirs(credential_dir)
	credential_path = os.path.join(credential_dir,
                                   'sheets.googleapis.com-python-quickstart.json')

	store = Storage(credential_path)
	credentials = store.get()
	if not credentials or credentials.invalid:
		flow = client.flow_from_clientsecrets(CLIENT_SECRET_FILE, SCOPES)
		flow.user_agent = APPLICATION_NAME
		if flags:
			credentials = tools.run_flow(flow, store, flags)
		else: # Needed only for compatibility with Python 2.6
			try:
				credentials = tools.run(flow, store)
			except:
				credentials = tools.run_flow(flow, store)

		print('Storing credentials to ' + credential_path)
	return credentials

def read_goog():
	"""Shows basic usage of the Sheets API.

	Creates a Sheets API service object and prints the names and majors of
	students in a sample spreadsheet:
	https://docs.google.com/spreadsheets/d/1BxiMVs0XRA5nFMdKvBdBZjgmUUqptlbs74OgvE2upms/edit
	"""
	credentials = get_credentials()
	http = credentials.authorize(httplib2.Http())
	discoveryUrl = ('https://sheets.googleapis.com/$discovery/rest?'
                    'version=v4')
	service = discovery.build('sheets', 'v4', http=http,
                              discoveryServiceUrl=discoveryUrl)

	spreadsheetId = '12v8VR6Do6q4ipHc7P1b5Bl0falkd2oAL9nc6Ioy6kGE'
	rangeName = 'Skjemasvar 1!A1:O'

	values = service.spreadsheets().values()
	result = values.get(spreadsheetId=spreadsheetId,
                        range=rangeName).execute()
	values = result.get('values', [])

	if values:
		#convert values into dataframe
		import pandas as pd
		df = pd.DataFrame(values)

		#replace all non trailing blank values created by Google Sheets API
		#with null values
		df = df.replace([''], [''])

		#convert back to list to insert into Redshift
		#processed_dataset = df_replace.values.tolist()
		return df
	return []

# ------------------------------------------------------------------------------
def get_google_candidates():
	df = read_goog()
	df.columns = df.iloc[0]
	df.reindex(df.index.drop(0))
	df.columns = [u'submitted', u'email', u'name', u'from_when', u'job_ad',
                  u'url_cv', u'url_showreel', u'main_text', u'additional_info', u'nationality', u'city',
                      u'strengths', u'phone', u'how_find', u'showreel_password']
	googdata = df.to_dict('records')[1:]

	# Figure out how to do the following with Pandas. Not that it HAS to, but would be nice'n all
	for i, entry in enumerate(googdata):
		entry['email'] = entry['email'].lower()
		if entry['nationality']:
			entry['nationality'] =  entry['nationality'].capitalize()
			if 'India' in entry['nationality']:
				entry['category'] = 'Outside Europe'

		entry['code'] = h.str_safe(entry['name'].strip()).lower()
		for k in ('submitted','from_when'):
			if entry[k]:
				# Should include time here, not just date.
				# Google format is '07.12.2016 kl. 14.52.21'
				x = dt.datetime.strptime(entry[k].split(' ')[0], '%d.%m.%Y').date()
				entry[k] = x
			else:
				entry[k] = None
		for k in entry.keys():
			if entry[k] is None and k not in ('submitted','from_when'):
				entry[k] = ''

	return df, googdata # fucking indentation error here!

# ------------------------------------------------------------------------------
def get_qshot_candidates():
	candidates = api.find('Candidate', [['id','is_not',299]])
	candidates = candidates.to_dict2('email', use_list=True, lowercase=True)
	for mail, cands in candidates.items():
		to_dict = {}
		for c in cands:
			datestr = c['submitted'].strftime('%Y-%m-%d') if c['submitted'] else '1970-01-01'
			to_dict[datestr] = c
		candidates[mail] = to_dict
	return candidates

# ------------------------------------------------------------------------------


def main(show_input=False):
	if show_input:
		print('Fetching Google data...')
	df, googdata = get_google_candidates()
	if show_input:
		print('Found %i hopefuls.\nFetching Qshot data...' % len(googdata))

	candidates = get_qshot_candidates()

	new_bastards = []
	for i, x in enumerate(googdata):
		email = x['email'].lower()
		datestr = x['submitted'].strftime('%Y-%m-%d') if x['submitted'] else '1970-01-01'
		if email in candidates:
			if datestr not in candidates[email]:
				new_bastards.append(x)
		else:
			new_bastards.append(x)

	if not new_bastards:
		if show_input:
			print('No new candidates found')
	else:
		bastardframe = pd.DataFrame.from_dict(new_bastards)
		if show_input:
			print('\nFound %i new monkeys:' % len(new_bastards))
		print bastardframe[['email','submitted', 'name']]
		if show_input:
			inp = raw_input('\nDo you want to add these candidates? Y/N\n')
			if inp.lower()!='y':
				print('Okay, bye')
				time.sleep(1)
				sys.exit(0)

		from qshot.sql.model import Candidate
		records = []
		for monkey in new_bastards:
			cand = Candidate(**monkey)
			cand.add_to_session()
			records.append(cand)
		Candidate.commit()
		if show_input:
			print '-'*80
			print '\n'.join(map(str, records))
			print '-'*80
			raw_input('\nDone')

if __name__=='__main__':
	main(True)
