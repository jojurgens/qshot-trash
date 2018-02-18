import os, sys
import csv
csv.register_dialect('Google', delimiter=',', quotechar='"')
CXV_START_LINE = 4
#-------------------------------------------------------------------------------

if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------
from qshot.sql.model import Asset

if __name__=='__main__':
	assets = dict((x.code, x)
		          for x in Asset.find(Asset.projectname=='elias',
		                              Asset.code.notin_(['maaker','marcus','martinus','seilbaater_dame']),
		                              joinedload=['tasks']))
	dbtasks = {}
	for a in assets.values():
		for t in a.tasks:
			if t.code != a.code+'_'+t.step:
				print 'mismatch asset/task name:', a.code, t.code
				#t.code = a.code+'_'+t.step
			assert t.code not in dbtasks
			dbtasks[t.code] = t

	with open(r"S:\Schedule\elias_asset_bid_days.csv", 'rt') as f:
		reader = csv.reader(f, dialect='Google')
		raw_rows = [row for row in reader]
	headers = raw_rows[3]
	headers = ['id','code'] + raw_rows[3][2:]
	taskdata = {}
	for row in raw_rows[4:]:
		dbid = int(row[0])
		code = row[1]
		if code not in assets:
			print 'Missing Asset:',code
			continue
		for i,x in enumerate(row):
			if i > 1:
				if x:
					row[i] = float(x)
				else:
					row[i] = None
		row = dict(zip(headers, row))
		taskdata[code] = row
		row.pop('id')
		row.pop('code')

	for code, row in taskdata.items():
		for step, value in row.items():
			task_code = code+'_'+step
			if task_code not in dbtasks:
				print 'Missing task:',task_code


	for code, row in taskdata.items():
		for step, value in row.items():
			task_code = code+'_'+step
			if task_code in dbtasks:
				task = dbtasks[task_code]
				if value != task.bid_days:
					print '{0:<20}- change {1:<5} to {2}'.format(task.code,task.bid_days, value)
					task.bid_days = value
	Asset.commit()