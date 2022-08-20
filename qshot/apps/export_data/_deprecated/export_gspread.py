"""
Old script by Benjamin that pushes data to a Google sheet

Depends/tested:
gspread >= 3.0.1
oauth2client

Maybe needs:
PyOpenSSL
"""
from __future__ import print_function
from __future__ import division
import sys, time
import types
from qshot.qsix import range2
from qshot.qsix import raw_input

if __name__=='__main__':
	# Add current parent qshotfolder to sys.path, so that this script can be run from anywhere
	import os, imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del x, os, imp

import gspread
from gspread.exceptions import SpreadsheetNotFound, WorksheetNotFound, APIError
import qshot
from qshot.sql.model import Asset

def read_service_account_credentials_from_file(filename):
	"""Reads a JSON file with Google API credentials
	Read how to get it here: https://gspread.readthedocs.io/en/latest/oauth2.html
	"""
	assert(filename.lower().endswith('.json'))
	from oauth2client.service_account import ServiceAccountCredentials
	scope = ['https://spreadsheets.google.com/feeds',
             'https://www.googleapis.com/auth/drive']
	credentials = ServiceAccountCredentials.from_json_keyfile_name(filename, scope)
	return credentials

class SpreadSyncConfig(object):
	credentials_filename = r"C:\qvisten_pipeline\test_export_task_credentials.json"
	spreadsheet_key = '1JoVT4p2M0rwM32ojMRrtQHfYH5LNzVFAcjhStSOpr9I'

	# Private
	_connection = None
	# Read Only
	service_account_email = None

	# Override this for alternative ways to look up things
	def get_credentials(self):
		credentials = read_service_account_credentials_from_file(self.credentials_filename)
		return credentials

	def _authenticate(self):
		if not self._connection:
			credentials = self.get_credentials()
			assert(credentials)
			# Store what we need from credentials. Avoid leaking private keys more than necessary
			self.service_account_email = credentials._service_account_email
			self._connection = gspread.authorize(credentials)
		return self._connection

	def get_spreadsheet(self):
		gc = self._authenticate()
		try:
			# Alternative ways of opening the spreadsheet
			##sheet = gc.open(spreadsheet_title)
			##sheet = gc.open_by_url(url)
			sheet = gc.open_by_key(self.spreadsheet_key)
			##sheet = gc.open("Does not exist")
		except SpreadsheetNotFound:
			print("Spreadsheet not found: %s" % self.spreadsheet_key)
			print("Invite this user to your spreedsheet: %s" % (self.service_account_email))
			raise
		return sheet

class SpreadSync(object):
	sheet = None

	def __init__(self, config):
		self.config = config

	def connect_to_spreadsheet(self):
		assert self.sheet == None, "Can not connect twice"
		print("Authenticate and connect to spreadsheet...")
		self.sheet = self.config.get_spreadsheet()
		try:
			self.sheet.title # This will
		except APIError as response:
			print("Could not get spreadsheet. Try inviting the user %s" % (self.config.service_account_email))
			print(response)
			self.sheet = None
		if self.sheet:
			print("Got spreadsheet.")

	def print_status(self):
		print("Service E-Mail: %r" % (self.config.service_account_email))
		if self.sheet:
			print("Sheet Name: %r" % (self.sheet.title))
		else:
			print("No sheet found")

def format_value(value):
	# God have mercy on us
	def is_norwegian_float(s):
		if not s:
			return False
		first_letter = True
		for c in s:
			if c not in "-0123456789,":
				return False
			if not first_letter and c == "-":
				return False
			first_letter = False
		return True
	if type(value) in types.StringTypes:
		if is_norwegian_float(value):
			value = float(value.replace(",", "."))
	return value

def create_new_worksheet(sheet, title, data_column_names, row_data, order_keys = None):
	"""
	title: title of spreadsheet
	data_column_names: list of tuples with (key, friendly_name, ...)
	row_data: list of dictionaries with keys given in data_column_names
	order_keys: optional list of keys
	"""
	print("Create sheet named %r" % title)
	row_count = len(row_data)
	data_column_count = len(data_column_names)
	friendly_name_map = dict([(col[0], col[1]) for col in data_column_names])

	# Handle order
	if not order_keys:
		# No order specified, use the default column order
		column_keys = [col[0] for col in data_column_names]
	else:
		column_keys = order_keys

	column_count = len(column_keys)
	if data_column_count != column_count:
		print("WARNING: Not all columns are included due to custom order: %d vs %d columns" % (data_column_count, column_count))
	column_count += 1 # For metadata

	# Find existing sheet
	wks = None
	try:
		wks = sheet.worksheet(title)
	except WorksheetNotFound:
		wks = None
	if wks:
		wks.resize(rows=row_count + 1 - 1, cols=column_count - 1)
	else:
		wks = sheet.add_worksheet(title=title, rows=row_count + 1 - 1, cols=column_count - 1) # + 1 because of header
	# Base 1 addressing, this will resize the sheet if larger
	cells = wks.range(1, 1, 1 + row_count, column_count)
	# Header
	for n, key in enumerate(column_keys):
		cells[n].value = friendly_name_map[key] # Friendly name
	cells[column_count-1].value = "Import at %s by %s" % (time.asctime(), qshot.__version__)

	# Grid
	for row_index in range2(row_count):
		y = row_index + 1 # Again, because of the header
		for x, key in enumerate(column_keys):
			idx = y * (column_count) + x
			value = row_data[row_index][key]
			value = format_value(value)
			cells[idx].value = value
	wks.update_cells(cells)
	return wks

class AssetList:
	column_names = (
	    ("id", "id"),
	    ("code", "Name"),
	    ("description", "Description"),
	    ("type", "Type"),
	    ("tagstr", "Tags"),
	    ("path_root", "Root Folder"),
	    ("path_ref", "Master File")
	)


	def __init__(self, project_name):
		assets = Asset.find_by(projectname=project_name)
		row_count = len(assets)
		column_count = len(self.column_names)
		rows = [None] * row_count
		for n, asset in enumerate(assets):
			row = {key: asset[key] for key, name in self.column_names}
			rows[n] = row
		self.row_data = rows

if __name__ == "__main__":
	project_name = 'knutsen2'
	asset_list = AssetList(project_name)

	import time
	import export_tasks
	key = {
	    'jo': '1pzfmRMWNtmKYvJIz60ywEaZZUY-qSqCrcNNYm83sVP0',
	    'benjamin': '1JoVT4p2M0rwM32ojMRrtQHfYH5LNzVFAcjhStSOpr9I', # I assume this is Benjamin's version
	    'production': '17Ni2Wfwdi_ld9m8Z6NXpVZJTMBizSZhwCfVpENKflJY'
	}

	ssc = SpreadSyncConfig()
	ssc.spreadsheet_key = key['production'] # maybe use sys.argv for this

	ss = SpreadSync(ssc)
	ss.connect_to_spreadsheet()
	ss.print_status()

	qdt = export_tasks.QshotDumpTasks('Asset', project_name)
	column_names = qdt.columns
	row_data = qdt.extract_data()

	if ss.sheet:
		print("Update sheets")
		row_count = 0
		start_time = time.time()
		order = [ "id", "step", "code", "assignees", "status", "bid_days", "worked", "remaining" ]
		wks = create_new_worksheet(ss.sheet, "QshotAssetTaskData_Legacy_AUTO", column_names, row_data, order)
		row_count += len(row_data)

		wks = create_new_worksheet(ss.sheet, "QshotAssetTaskData_Direct_AUTO", column_names, row_data, None)
		row_count += len(row_data)

		wks = create_new_worksheet(ss.sheet, "QshotAssets_Direct_AUTO", asset_list.column_names, asset_list.row_data, None)
		row_count += len(asset_list.row_data)

		task_duration = time.time() - start_time

		print("Finished in %.2f seconds (%d rows, %.2f rows/sec)"
		      % (task_duration, row_count, row_count // task_duration))

		raw_input("Press Enter to close this window")