"""
Some script from March 2017. Dont't really remember what this does, but keep it for a while in case it's useful

Sequence,Seq Length,Shot,Seq/Shotcount,Shot Length,Step,Artist,Status,Bid,Adjust,Worked,Remaining,Summary
q001.0,1884,q001.0_s001.0,1,1884,anim,Mads,fin,26.17,0,29.67,-3.5,False
q001.0,1884,q001.0_s001.0,1,1884,anim,Mads,3 Done,26.17,0,29.67,-3.5,True
q001.0,1884,q001.0_s001.0,1,1884,layout,Mads,fin,1.96,0,2.6,-0.64,False
q001.0,1884,q001.0_s001.0,1,1884,layout,Mads,3 Done,1.96,0,2.6,-0.64,True
q002.0,1175,q002.0_s001.0,7,51,anim,,omt,16.3194,0,0,16.3194,False
q002.0,1175,q002.0_s001.0,7,51,anim,,omt,16.3194,0,0,16.3194,True
q002.0,1175,q002.0_s001.0,7,51,layout,,omt,1.22396,0,0,1.22396,False
q002.0,1175,q002.0_s001.0,7,51,layout,,omt,1.22396,0,0,1.22396,True
q002.0,1175,q002.0_s002.0,7,599,anim,,omt,16.3194,0,0,16.3194,False
q002.0,1175,q002.0_s002.0,7,599,anim,,omt,16.3194,0,0,16.3194,True
q002.0,1175,q002.0_s002.0,7,599,layout,,omt,1.22396,0,0,1.22396,False
q002.0,1175,q002.0_s002.0,7,599,layout,,omt,1.22396,0,0,1.22396,True
q002.0,1175,q002.0_s003.0,7,75,anim,,omt,16.3194,0,0,16.3194,False
q002.0,1175,q002.0_s003.0,7,75,anim,,omt,16.3194,0,0,16.3194,True
q002.0,1175,q002.0_s003.0,7,75,layout,,omt,1.22396,0,0,1.22396,False
q002.0,1175,q002.0_s003.0,7,75,layout,,omt,1.22396,0,0,1.22396,True
q002.0,1175,q002.0_s004.0,7,57,anim,,omt,16.3194,0,0,16.3194,False
q002.0,1175,q002.0_s004.0,7,57,anim,,omt,16.3194,0,0,16.3194,True
q002.0,1175,q002.0_s004.0,7,57,layout,,omt,1.22396,0,0,1.22396,False
q002.0,1175,q002.0_s004.0,7,57,layout,,omt,1.22396,0,0,1.22396,True
q002.0,1175,q002.0_s005.0,7,48,anim,,omt,16.3194,0,0,16.3194,False
q002.0,1175,q002.0_s005.0,7,48,anim,,omt,16.3194,0,0,16.3194,True
q002.0,1175,q002.0_s005.0,7,48,layout,,omt,1.22396,0,0,1.22396,False
q002.0,1175,q002.0_s005.0,7,48,layout,,omt,1.22396,0,0,1.22396,True
q002.0,1175,q002.0_s006.0,7,234,anim,,omt,16.3194,0,0,16.3194,False
q002.0,1175,q002.0_s006.0,7,234,anim,,omt,16.3194,0,0,16.3194,True
q002.0,1175,q002.0_s006.0,7,234,layout,,omt,1.22396,0,0,1.22396,False
q002.0,1175,q002.0_s006.0,7,234,layout,,omt,1.22396,0,0,1.22396,True
q002.0,1175,q002.0_s007.0,7,111,anim,,omt,16.3194,0,0,16.3194,False
q002.0,1175,q002.0_s007.0,7,111,anim,,omt,16.3194,0,0,16.3194,True
q002.0,1175,q002.0_s007.0,7,111,layout,,omt,1.22396,0,0,1.22396,False
q002.0,1175,q002.0_s007.0,7,111,layout,,omt,1.22396,0,0,1.22396,True
q005.0,2999,q005.0_s001.0,34,83,anim,William,fin,33.9911,0,35.23,-9.2389,False
q005.0,2999,q005.0_s001.0,34,83,anim,William,3 Done,33.9911,0,35.23,-9.2389,True
q005.0,2999,q005.0_s001.0,34,83,layout,William,fin,3.12,0,6.7,-3.58,False
q005.0,2999,q005.0_s001.0,34,83,layout,William,3 Done,3.12,0,6.7,-3.58,True
q005.0,2999,q005.0_s003.0,34,154,anim,William,fin,33.9911,0,35.23,-9.2389,False
q005.0,2999,q005.0_s003.0,34,154,anim,William,3 Done,33.9911,0,35.23,-9.2389,True
q005.0,2999,q005.0_s003.0,34,154,layout,William,fin,3.12,0,6.7,-3.58,False
q005.0,2999,q005.0_s003.0,34,154,layout,William,3 Done,3.12,0,6.7,-3.58,True
q005.0,2999,q005.0_s005.0,34,249,anim,William,fin,33.9911,0,35.23,-9.2389,False
q005.0,2999,q005.0_s005.0,34,249,anim,William,3 Done,33.9911,0,35.23,-9.2389,True
q005.0,2999,q005.0_s005.0,34,249,layout,William,fin,3.12,0,6.7,-3.58,False
q005.0,2999,q005.0_s005.0,34,249,layout,William,3 Done,3.12,0,6.7,-3.58,True
q005.0,2999,q005.0_s006.5,34,81,anim,William,fin,33.9911,0,35.23,-9.2389,False
q005.0,2999,q005.0_s006.5,34,81,anim,William,3 Done,33.9911,0,35.23,-9.2389,True
q005.0,2999,q005.0_s006.5,34,81,layout,,fin,3.12,0,6.7,-3.58,False
q005.0,2999,q005.0_s006.5,34,81,layout,,3 Done,3.12,0,6.7,-3.58,True
q005.0,2999,q005.0_s007.5,34,45,anim,William,fin,33.9911,0,35.23,-9.2389,False
q005.0,2999,q005.0_s007.5,34,45,anim,William,3 Done,33.9911,0,35.23,-9.2389,True
q005.0,2999,q005.0_s007.5,34,45,layout,,fin,3.12,0,6.7,-3.58,False
"""
# -*- coding: utf-8-*-
from __future__ import division
import os,sys
# ------------------------------------------------------------------------------
if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------

import time
import datetime
import qshot
qshot._QGRID_ENTITY = True
from qshot import Path
import qshot.api as api
import qshot.api.db as db
import qshot.sql.model as m
#import qshot.sql.events
#qshot.sql.events.NO_EVENTS2 = True

SEPARATOR = ','

class TaskPivot(object):
	def __init__(self):
		self.fetch()

	def fetch(self):
		tm = time.time()
		import qshot.apps.schedule.tripletex as triptrap
		triptrap.set_seq_length('sabeltann')

		SEQS = api.find('Sequence', [['status','is_not','omt'],
				                     #['code','is','q007.0'],
				                     ['projectname','is','sabeltann'],
				                     ['code','is_not',['q501.0','q504.0','q505.0','q901.0','q902.0','q903.0']]])
		SHOTS = SEQS.shots#api.find('Shot', projectname='elias')
		isinstance(SHOTS, api.ShotList)
		TASKS = SHOTS.fetch_tasks(step=['layout','anim'])
		self.seqs, self.shots, self.tasks = SEQS, SHOTS, TASKS
		print 'Fetched data in %s sec' % round(time.time()-tm, 3)
		return SEQS, SHOTS, TASKS

	def update_bid(self):
		"""Temp method to convert seq to shot days"""
		tm = time.time()
		SEQS, SHOTS, TASKS = self.seqs, self.shots, self.tasks
		##shotsbyseq = {}
		##for s in SHOTS:
		##	shotsbyseq.setdefault(s.seqname, [])
		##	shotsbyseq[s.seqname].append(s)

		from qshot.lib.prettytable import PrettyTable

		headers = ['seqlength',
				   'shotname', 'shotcount', 'shotlength',
				   'taskname', 'percent',
				   'bid','bid2',
				   'adj','adj2',
				   'work', 'work2',
				   'remain','remain2']
		x = PrettyTable(headers)
		x.sortby = 'shotname'

		for k in headers:
			if k in ['shotname', 'taskname']:
				x.align[k] = 'l'
			else:
				x.align[k] = 'r'

		#SHOTS = SHOTS.to_dict('seqname')
		for shot in SHOTS:
			for t in shot.tasks:
				isinstance(t, api.TaskEntity)
				#print shot.sequence.code, shot.code, t.code, shot
				bid_days    = t.bid_days or 0
				days_adjust = t.days_adjust or 0
				worked      = t.worked or 0
				remaining   = t.remaining or t.remaining
				if not shot.cut_duration or not shot.sequence.cut_duration:
					continue
				percent = (shot.cut_duration / shot.sequence.cut_duration) * 100
				if not percent:
					print 'no percent', shot.code
					continue
				data = {"seq": shot.sequence,
						"seqlength": shot.sequence.cut_duration,
						"shot":shot.code,
						"shotname":shot.code,
						'shotcount': len(shot.sequence.shots),
						'shotlength': shot.cut_duration,
						'task': t,
						'taskname': t.code,
						'bid': bid_days,
						'adj': days_adjust,
						'work': worked,
						'remain': remaining,
						'percent': percent,
						'bid2':    (bid_days * percent) / 100   if bid_days else 0,
						'adj2':    (days_adjust * percent) / 100 if days_adjust else 0,
						'work2':   (worked * percent) / 100      if worked else 0,
						'remain2': (remaining * percent) / 100   if remaining else 0,
						}
				printdata = data.copy()
				for k in ('percent','bid2', 'adj2', 'work2', 'remain2'):
					printdata[k] = round(printdata[k], 2)
				x.add_row([printdata[k] for k in headers])

##				t.setattr('bid2',        data['bid2'],    compare=True, float_precision=3)
##				t.setattr('bid_adjust2', data['adj2'],    compare=True, float_precision=3)
##				t.setattr('worked2',     data['work2'],   compare=True, float_precision=3)
##				t.setattr('remaining2',  data['remain2'], compare=True, float_precision=3)
		#print(x)
		print 'Commit changes on %i tasks' % len(t._UPDATES)
		t.commit(events=False)
		print 'Updated tasks in %s sec' % round(time.time()-tm, 3)


	def export_csv(self):
		tm = time.time()
		SEQS, SHOTS, TASKS = self.seqs, self.shots, self.tasks

		headers = ['Sequence',
				   'Seq Length',
				   'Shot',
				   'Seq/Shotcount',
				   'Shot Length',
				   'Step',
				   'Artist',
				   'Status',
				   'Bid',
				   'Adjust',
				   'Worked',
				   'Remaining',
				   'Summary']
		data = []
		data = []

		for shot in SHOTS:
			for t in shot.tasks:
				isinstance(t, m.Task)
				entry = {'Sequence': shot.sequence.code,
						 'Seq Length': shot.sequence.cut_duration,
						 'Shot': shot.code,
						 'Seq/Shotcount': len(shot.sequence.shots),
						 'Shot Length': shot.cut_duration,
						 'Step': t.step,
						 'Artist': t.usernames,
						 'Status': t.status,
						 'Bid': t.bid_days or 0,
						 'Adjust': t.days_adjust or 0,
						 'Worked': t.worked or 0,
						 'Remaining': t.remaining or 0,
						 'Summary': False}
				if ',' in entry['Artist']:
					entry['Artist'] = entry['Artist'].replace(',',';')
				#entry = dict(zip(headers, entry))
				data.append(SEPARATOR.join(map(str, [entry[k] for k in headers])))

				summary = entry.copy()
				if t.status in ('wtg','rdy'):
					summary['Status'] = '1 None'
				elif t.status in ('ip','rej','tchk','tfix','hld'):
					summary['Status'] = '2 Work'
				elif t.status in ('apr','wish','fin','rev','view'):
					summary['Status'] = '3 Done'
				elif t.status != 'omt':
					summary['Status'] = '4 Unknown',
				summary['Summary'] = True
				data.append(SEPARATOR.join(map(str, [summary[k] for k in headers])))

		text = (SEPARATOR.join(headers) + '\n' + '\n'.join(data))
		if Path(r'c:\qvisten_pipeline\qshot-dev').exists():
			f = Path(r'c:\qvisten_pipeline\qshot-dev\qshot\sql\_maintenance\task_status.csv')
			f.write(text)
			print f
		f = Path(r'C:\qvisten_pipeline\qshot_dump\elias_task_status.csv').append_date(now=True)
		f.write(text)
		print f

		print 'Parsed data in %s sec' % round(time.time()-tm, 3)
		return text



if __name__=='__main__':
	tm = time.time()
	tits = TaskPivot()
	tits.update_bid()
	tits.export_csv()
	print 'Total time', round(time.time()-tm, 3)