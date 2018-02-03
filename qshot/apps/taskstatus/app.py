from __future__ import division

"""
movie =  105143
done  = 25567
days_remaining = 72
print ((movie - done) / days_remaining) * 7
"""

import sys, time
import datetime as dt
import warnings
# ------------------------------------------------------------------------------
# set sys.path
import os,sys,imp,time
if __name__=='__main__':
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	startup = imp.load_module('startup', *imp.find_module('startup', [x]))
	startup.startup()
	del(imp, startup)
# ------------------------------------------------------------------------------

if __name__=='__main__':
	from qshot.qt import QtGui
	qapp = QtGui.QApplication([])

import _qshot_core
import qshot
from qshot import Path
import qshot.apps.taskstatus.gui as gui

SHOTSTATUS_VERSION = 2
if SHOTSTATUS_VERSION==1:
	import qshot.apps.taskstatus.shot_status as shot_status
elif SHOTSTATUS_VERSION==2:
	import qshot.apps.taskstatus.shot_status2 as shot_status
else:
	import qshot.apps.taskstatus.shot_status3 as shot_status

import qshot.apps.taskstatus.config as tsconfig
from qshot.lib.edl.timecode import time_pretty

import qshot.loggers as _loggers
_LOGNAME = _loggers.get_logname(__file__)
LOG = _loggers.register_logger(_LOGNAME)

def timing(func):
	def wrapper(*args, **kwargs):
		name = str(func).split(' ')[1]
		tm = time.time()
		result = func(*args, **kwargs)
		msg = '%s: %s seconds' % (name, round(time.time()-tm, 3))
		print msg
		LOG.info(msg)
		return result
	return wrapper


class StatusApp(_qshot_core.Application):
	__id__ = ('qScripts','StatusApp_%s%s' \
		      % (qshot.__version__, ('', '_maya')['maya' in sys.executable]))

	name = 'StatusApp'
	_log = _loggers.register_logger(_LOGNAME+'.StatusApp')

	def __init__(self, *args, **kwargs):
		super(StatusApp, self).__init__(*args, **kwargs)
		self._readers = {}
		self._weeks = None
		self._days = None
		self._summary_statuses = None


	def build_gui(self, parent=None):
		window = gui.StatusWindow(parent, app=self,
				                  defaultWidth=700,
				                  defaultHeight=900)
		tabs = [
				['Asset', 'kutoppen', 'Kutoppen Assets'],
		        ['Shot',  'kutoppen', 'Kutoppen Seqs'],
		        #['Shot',  'kutoppen', 'Kutoppen Seqs'],
		        #['Shot',  'solan', 'Solan Seqs'],
				['Asset', 'elias', 'Elias Assets'],
				['Shot',  'elias', 'Elias Seqs'],
				#['Shot',  'solan3','Solan3 Shots'],
				#['Shot',  'knerten4','Knerten4 Shots'],
				#['Asset', 'odd', 'Odd Assets'],
				#['Shot',  'odd', 'Odd Shots'],
				#['Shot',  'hakkebakke',  'Hakke Shots',
				]

		for i, (entity_type, projectname, label) in enumerate(tabs):
			window.addTab(entity_type, projectname, label)

##		from qshot.qt import QtCore, QtWebKit
##		self.webview = QtWebKit.QWebView(window)
##		self.webview.setUrl(QtCore.QUrl('file:///N:/elias/.config/statistics/qube_pivot.html'))
##		window.tabWidget.insertTab(1, self.webview, 'Elias Render')
		window.addSolanWeeklyOutput()
		#window.addScheduleBoard()

		self.window = window
		window.setWindowTitle(window.windowTitle()+'-v%i' % SHOTSTATUS_VERSION)
		return window

	def get_data(self, entity_type, projectname, snapshot='',
		         forceRefresh=False, ignore=None, insert_snapshot_data=True):
		if (entity_type, projectname) not in self._readers:
			self._readers[(entity_type, projectname)] = Reader(entity_type, projectname, self)
		reader = self._readers[(entity_type, projectname)]
		isinstance(reader, Reader)

		ignore = ignore or self.ignored(entity_type, projectname)

		sourcedata, flatdata = reader.get_data(snapshot,
				                               flatten = True,
				                               forceRefresh = forceRefresh,
				                               insert_snapshot_data = insert_snapshot_data,
		                                       summary_statuses=self.summary_statuses(),
				                               ignore = ignore)
		displaydata = reader.get_display_data(flatdata)
		return sourcedata, flatdata, displaydata

	def get_details(self, projectname, steps):
		if isinstance(steps, basestring):
			steps = [steps]
		weeks = self.weeks(projectname)
		# move this to reader?
		weekdata = []
		for week in weeks.data: # week = weeks.data[0]
			for step in steps:
				work = [x for x in week['flattened'] if x['_STEP'] == step and x['_STATUS']=='WORK']
				done = [x for x in week['flattened'] if x['_STEP'] == step and x['_STATUS']=='DONE']
				entry = {'weeknum': week['weeknum'],
				         'date': week['date'],
					     'step': step, 'entity_type': 'Shot',
					     'done_percent': 0, 'done_shotcount': 0,
					     'work_percent': 0, 'work_shotcount': 0,
					     'change_percent': 0, 'change_frames': 0,
				         'frames_done': 0, 'shot_count': 0}
				if work:
					if 'status_percent_frames' in work[0]:
						entry['work_percent']   = work[0]['status_percent_frames']
						entry['work_shotcount'] = work[0]['status_entity_count']
					else:
						# Fixme @29393: Task steps added or removed after project started,
						# so steps vary between snapshots
						entry['work_percent']   = 0
						entry['work_shotcount'] = 0
				if done:
					entry.update({
					    'change_percent': round(done[0]['change_percent'], 1),
					    'change_frames':  done[0]['change_frames'],
					    'frames_done':    done[0]['frames_done']})

					if 'status_percent_frames' in work[0]:
						entry.update({
							'done_percent':   round(done[0]['status_percent_frames'],1),
							'done_shotcount': done[0]['status_entity_count']})
					else:
						# Fixme @29393: Task steps added or removed after project started,
						# so steps vary between snapshots
						entry.update({'done_percent': 0, 'done_shotcount': 0})

				try:
					print week['date'], 'count: %s, frames: %s' % (week['data']['total_entity_count'],
						                                           week['data'].get('total_frames'))
					entry['total_shotcount'] = week['data']['total_entity_count']
					entry['total_frames'] = week['data'].get('total_frames')
				except:
					print week['date'], 'count: %s, frames: %s' % (week['data']['total_entity_count'],
						                                           week['data']['total_frames'])
					entry['total_shotcount'] = week['data']['total_entity_count']
					entry['total_frames'] = week['data']['total_frames']

				weekdata.append(entry)

##		# ---------------------------------------------------------------------
##		weekdict = {}
##		for week in weeks.data: # week = weeks.data[0]
##			weekdict[week['date']] = week
##			try:
##				print week['date'], 'count: %s, frames: %s' % (week['data']['total_entity_count'],
##			                                                   week['data'].get('total_frames'))
##			except:
##				print week['date'], 'count: %s, frames: %s' % (week['data']['total_entity_count'],
##			                                                   week['data']['total_frames'])
##
####		weeksort = sorted(weekdata, key=lambda x: (x['step'],x['weeknum']))
####		weeksort.reverse()
####		for i, x in enumerate(weeksort):
####			x['code'] = '%03d' % i
		return weekdata

	def ignored(self, entity_type, projectname):
		if hasattr(self.window, '_toolBar'):
			return [item.code for item in ignore]
		else:
			return tsconfig.DEFAULT_IGNORE.get(projectname,{}).get(entity_type, {})

	def weeks(self, projectname):
		#if not self._weeks:
		self._weeks = Weeks('Shot', projectname, self)
		return self._weeks

	def days(self, projectname):
		if not self._days:
			self._days = Days('Shot', projectname, self)
		return self._days

	def refresh(self):
		self._readers = {}
		self._weeks = None
		self._days = None


	def set_summary_statuses(self, args):
		from qshot.sql.model import Config
		dbstatuses = Config.find(Config.category=='task_summary_status')
		dbstatuses = dict((x.code.split('_')[1].upper(), x) for x in dbstatuses)
		if args.get('save'):
			for statuscode, values in args['statuses'].items():
				print statuscode, dbstatuses[statuscode], values
				dbstatuses[statuscode].value = ','.join(values)
			Config.commit()
		self.refresh()
		#for reader in self._readers.values():
		#	reader._cachedData = None
		self._summary_statuses = args['statuses']
		if args.get('widget'):
			args['widget'].refresh()
		return

	def summary_statuses(self):
		if not self._summary_statuses:
			self._summary_statuses = tsconfig.summary_statuses()
		return self._summary_statuses

	def page(self):
		return self.window.page()

	def selectedEntities(self, page=None):
		if not page:
			page = self.window.page()
		return page.selectedEntities()



##		if not self._summary_statuses:
##			statuses = Config.find(Config.category=='task_summary_status')
##			if not statuses:
##				st_none = Config(code='shot_none', category='task_summary_status',
##					             value=','.join(tsconfig.SUMMARY_STATUSES['NONE']))
##				st_work = Config(code='shot_work', category='task_summary_status',
##					             value=','.join(tsconfig.SUMMARY_STATUSES['WORK']))
##				st_done = Config(code='shot_work', category='task_summary_status',
##					             value=','.join(tsconfig.SUMMARY_STATUSES['DONE']))
##				[x.add_to_session() for x in [st_none,st_work,st_done]]
##				Config.commit()
##				statuses = Config.find(Config.category=='task_summary_status')
##
##			self._summary_statuses = dict((x.code.split('_')[1].upper(), x.value.split(','))
##			                              for x in statuses)
##		return self._summary_statuses




class Reader(object):
	_log = _loggers.register_logger(_LOGNAME+'.Reader')

	def __init__(self, entity_type, projectname, app):
		self._cachedData = None
		self._entity_type = entity_type
		self._projectname = projectname
		self._snapshots = {}
		self.APP = app
		self.options = {
			'use_current_shitcount': True
		}

	def get_data(self, snapshot, flatten=True, forceRefresh=False, ignore=None,
		         insert_snapshot_data=True, summary_statuses=None):
		self._log.info("get_data = snapshot='%s', flatten=%s" % (snapshot,flatten))
		if snapshot:
			return self.load_snapshot(snapshot, flatten, summary_statuses)
		else:
			if not self._cachedData or forceRefresh:
				self.get_db_data(ignore, insert_snapshot_data, summary_statuses)

			if tsconfig.COUNT_TOTAL_FRAMES:
				self.current_total_frames = self._cachedData['total_frames']

			if flatten:
				flattened = self.flatten(self._cachedData)
				return self._cachedData, flattened
			return self._cachedData

	@timing
	def get_db_data(self, ignore, insert_snapshot_data, summary_statuses):
		self._log.debug('')
		if not ignore:
			raise qshot.ArgumentError('ignore')
##				#
##				if hasattr(self, '_toolBar'):
##					ignore = [item.code for item in ignore]
##				else:
##					ignore = tsconfig.DEFAULT_IGNORE.get(self._projectname,{}).get(self._entity_type)
		assume_length = None
		data = shot_status.ShotStatus(self._projectname,
				                      ignore=ignore,
		                              summary_statuses=summary_statuses,
				                      assume_length=None)
		self._cachedData = data

		if insert_snapshot_data:
			# deprecate this?
			self._insert_snapshot_data(data, summary_statuses)


	_SNAPSHOT_CACHE = {'data': {},
	                   'flattened': {}}
	@timing
	def load_snapshot(self, snapshot_filename, flatten, summary_statuses, use_cache=True):
		self._log.debug('load_snapshot: %s' % snapshot_filename)

		if use_cache:
			if flatten and snapshot_filename in self._SNAPSHOT_CACHE['flattened']:
				return (self._SNAPSHOT_CACHE['data'][snapshot_filename],
				        self._SNAPSHOT_CACHE['flattened'][snapshot_filename])
			elif not flatten and snapshot_filename in self._SNAPSHOT_CACHE['data']:
				return self._SNAPSHOT_CACHE['data'][snapshot_filename]

		tm = time.time()
##		if isinstance(snapshot, int):
##			snapshot = tsconfig.DATABASE_SNAPSHOTS[snapshot].split(' ')[-1]

		from qshot.apps.taskstatus.shot_status import _DictOfThings, _ListOfThings
		if self._projectname=='elias':
			cachepath = Path('N:/elias/.config/database_snapshots', snapshot_filename + '.pcl')
		else:
			cachepath = Path('N:/%s/.config/database_snapshots/weekly' % self._projectname,
			                 snapshot_filename + '.pcl')

		import cPickle
		with open(cachepath, 'r') as f:
			snapshot = cPickle.load(f)
		self._do_combination_statuses(snapshot, summary_statuses)
		self._log.debug('Loaded snapshot in %s seconds' % round(time.time()-tm, 3))

		self._SNAPSHOT_CACHE['data'][snapshot_filename] = snapshot
		if flatten:
			tm = time.time()
			flattened = self.flatten(snapshot)
			self._log.debug('Flattened data in %s seconds' % round(time.time()-tm, 3))

			self._SNAPSHOT_CACHE['flattened'][snapshot_filename] = flattened
			return snapshot, flattened
		return snapshot

##		self._reduce_cachesize_hack(cachepath, snapshot)
##		return snapshot
##
##	def _reduce_cachesize_hack(self, cachepath, data):
##		if 'tasks' in get_status(data, 'anim', 'ip'):
##			tasks = {}
##			for step, stepdata in data['tasks_by_step'].items():
##				for status, statusdata in stepdata['tasks_by_status'].items():
##					#if 'tasks' in statusdata:
##					tasks[(step,status)] = statusdata.pop('tasks',None)
##		Path(cachepath.replace('taskstatus','reduced')).write(data, pickle=True)
##		Path(cachepath.replace('taskstatus','taskdata')).write(tasks, pickle=True)



	@timing
	def flatten(self, sourcedata):
		self._log.debug('')
		import qshot.config_tasks as config_tasks
		step_config = config_tasks.STEPS3[self._entity_type]

		statusWeights = tsconfig._get_status_weights(self._entity_type)
		gridData = []
		flattened = []
		#self.total_frames = sourcedata['total_frames']

		stepcodes = [x.code for x in config_tasks.get_steps3('Shot', self._projectname)
				     if x.code not in ('animatic','editorial')]

		for stepcode in stepcodes:
			stepdata = sourcedata['tasks_by_step'].get(stepcode, [])
			if not stepdata and stepcode=='preview':
				# Fixme @29393: Task steps added or removed after project started,
				# so steps vary between snapshots
				statusdata = {'pissekule':1}
			else:
				# Use project's task status config to decide what to show - not just
				# those statuses that are set on the tasks. Otherwise, the number
				# of rows will change whenever one switches betweent snapshots, which
				# makes the sourcedata harder to read
				status_config = config_tasks.get_statuses('Task', '',  '')
				statuscodes = [x.code for x in config_tasks.get_statuses('Task', self._projectname,  stepcode)]
				statuscodes.extend(['NONE','WORK','DONE'])
				if stepcode == 'light':
					statuscodes.insert(-4, 'wish')

				statusdata = dict((status, statusdata)
				                    for status, statusdata in stepdata['tasks_by_status'].items())

			for st in statusdata.keys():
				if st not in statuscodes:# and st != 'wish':
					warnings.warn('Unkown status: %s' % st)

##				if tsconfig.COUNT_TOTAL_FRAMES:
##					total_frames = self._cachedData['total_frames']
##				else:
				# Only use movie's current framecount to calculate percentages
##				if self.options['use_current_shitcount']:
##					total_frames = self._cachedData['total_frames']
##				else:
##					# wont work w display data just yet
##					raise Exception("total_frames = sourcedata['total_frames']")

			total_frames = tsconfig.TOTAL_FRAMES[self._projectname]
			for statuscode in statuscodes:
				# The `code` value is {step.weight}_{status.weight} - eg 12_02, 07_11
				# this is just a cheap hack to ensure correct sorting, since Qshot is
				# stupid and always defaults to sorting by the code value
##				code_sort_hack = self._sortcolumn_hack(statuscode, stepcode, statusWeights, step_config),

				status_entry = statusdata.get(statuscode)
				if not status_entry:
					flattened.append(
						self._placeholder_row(stepcode, statuscode))
				else:
					status_entry = status_entry.copy()
##					status_entry['_step'] = stepcode
##					status_entry['_status'] = statuscode
					percent_frames = 100 * status_entry['status_frames'] / total_frames
					status_entry['status_percent_frames'] = percent_frames
##					'_sortcolumn': code_sort_			hack,
##					percent_frames = 100 * status_entry['status_frames'] / self._cachedData['total_frames']
##					status_entry['status_percent_frames'] = percent_frames
##
##					percent_frames2 = 100 * status_entry['status_frames'] / tsconfig.TOTAL_FRAMES[self._projectname]
##					status_entry['status_percent_frames2'] = percent_frames2

					if '_STATUS' not in status_entry:
						# I think this is stripped away in pickled snapshots
						status_entry['_STEP'] = stepcode
						status_entry['_STATUS'] = statuscode

					row_data = {
						# The `code` value is {step.weight}_{status.weight} - eg 12_02, 07_11
						# this is just a cheap hack to ensure correct sorting, since Qshot is
						# stupid and always defaults to sorting by the code value
					    ##'_sortcolumn':     code_sort_hack,
					    'step':           stepcode,
					    'status':         statuscode,
					    'entities':       status_entry['status_entity_count'],
					    #'percent_shots':  666,#statusdata['_status_entity_count'] / sourcedata['total_entity_count'],
					    'percent_frames': tsconfig._float_to_int(percent_frames),
					    'Shot Ids':       status_entry['status_entity_ids'],
					    'entity_type':    self._entity_type,
					    'bid_days':       round(status_entry['status_bid_days'],1),
					    'days_adjust':    round(status_entry['status_days_adjust'],1),
					    'worked':         round(status_entry['status_worked'],1),
					}
##					for week in (7,8):
##						week_entry = status_entry.get('_snapshot_week%i' % week)
##						if week_entry:
##							week_percent = 100 * week_entry['status_frames'] / total_frames
##							row_data['week_%i' % week] = tsconfig._float_to_int(week_percent)

					if self._entity_type=='Shot':
						row_data.update({
							'Frames':    status_entry['status_frames'],
							'Duration':  time_pretty(status_entry['status_frames']),
							'Sequences': ','.join(status_entry['status_seqnames_short'])})
					else:
						raise NotImplementedError('Asset')

					flattened.append(status_entry)
					status_entry['piss'] = row_data

				gridData.append(row_data)
		return flattened


	#@timing
	def get_display_data(self, flatdata):
		self._log.debug('')
		displayrows = []
		for i, row in enumerate(flatdata):
			row_data = {
				# The `code` value is {step.weight}_{status.weight} - eg 12_02, 07_11
				# this is just a cheap hack to ensure correct sorting, since Qshot is
				# stupid and always defaults to sorting by the code value
				'id':             i,
				'code':           '%03d' % i,
				'step':           row['_STEP'],
				'status':         row['_STATUS'],
				'entity_type':    self._entity_type,
			}
			if not row.get('_PLACEHOLDER'):
				row_data.update({
					'entities':       row['status_entity_count'],
					#'percent_shots':  666,#statusdata['_status_entity_count'] / sourcedata['total_entity_count'],
					'percent_frames': tsconfig._float_to_int(row['status_percent_frames']),
					'Shot Ids':       row['status_entity_ids'],
					'bid_days':       round(row['status_bid_days'],1),
					'days_adjust':    round(row['status_days_adjust'],1),
					'worked':         round(row['status_worked'],1),
				})

				if self._entity_type=='Shot':
					row_data.update({
						'Frames':    row['status_frames'],
						'Duration':  time_pretty(row['status_frames']),
						'Sequences': ','.join(row['status_seqnames_short'])})
				else:
					raise NotImplementedError('Asset')

##			for week in (7,8):
##				week_entry = row.get('_snapshot_week%i' % week)
##				if week_entry:
##					#week_percent = 100 * week_entry['status_frames_percent'] / total_frames
##					row_data['week_%i' % week] = tsconfig._float_to_int(week_entry['status_frames_percent'])
##				else:
##					row_data['week_%i' % week] = None
			displayrows.append(row_data)
		return displayrows


	#@timing
	def _insert_snapshot_data(self, currentdata, summary_statuses, weeks=None):
		"""Insert `percent_frames` numbers for previous weeks for which snapshots have been saved"""
		return
		# DEPRECATED
		total_frames = self._cachedData['total_frames']
		if self._projectname=='elias':
			snapshots = dict((x[0], x)
				             for x in tsconfig.DATABASE_SNAPSHOTS[self._projectname] if x[2]=='Tuesday')
		else:
			snapshots = dict((x[0], x)
				             for x in tsconfig.DATABASE_SNAPSHOTS_WEEKLY[self._projectname] if x[2]=='Tuesday')
		weeknums = sorted(snapshots.keys())
		weeknums.reverse()

		for weeknum in (8,7):
			(weeknum, date, label, snapshot_filename) = snapshots[weeknum]

			#snapshot_filename = tsconfig.DATABASE_SNAPSHOTS[weeknum].split(' ')[-1]
			snapshot = self.get_data(snapshot_filename, flatten=False,
			                         summary_statuses=summary_statuses)

			for step, stepdata in snapshot['tasks_by_step'].items():
				for status, snapshot_statusdata in stepdata['tasks_by_status'].items():
					current_status_entry = currentdata['tasks_by_step'][step]['tasks_by_status'].get(status)
					if current_status_entry:
						current_status_entry['_snapshot_week%i' % weeknum] = snapshot_statusdata
						week_percent = 100 * snapshot_statusdata['status_frames'] / total_frames
						snapshot_statusdata['status_frames_percent'] = week_percent

	def _placeholder_row(self, stepcode, statuscode):
		##self._log.debug('')
		row_data = {#'_sortcolumn': code_sort_hack,
				    '_STATUS': statuscode,
				    '_STEP': stepcode,
				    '_PLACEHOLDER': True,
				    'entities': [],
				    'entity_type': self._entity_type}
		return row_data


	def _make_dict(self, prefix):
		# Same code as on ShotStatus. Merge this
		dct = {
	           '_' + prefix + '_shots': [],
	           '_' + prefix + '_sequences': {},
	           '_' + prefix + '_seqnames': [],
	           prefix + '_seqnames_short': [],
	           prefix + '_entity_count': 0,
	           prefix + '_entity_ids': [],
	           prefix + '_bid_days': 0,
	           prefix + '_days_adjust': 0,
	           prefix + '_worked': 0,
	           prefix + '_percent_status': 0,
	           prefix + '_percent_bid': 0,
	           prefix + '_percent_worked': 0,
	           prefix + '_percent_frames': 0,}

		if prefix=='step':
			dct['tasks_by_status'] = {}
			dct['step_frames1'] = 0
			dct['step_frames2'] = 0
		else:
			dct['tasks'] = []
			dct['status_frames'] = 0
		return dct


	def _do_combination_statuses(self, data, summary_statuses):
		self._log.debug('')
		# Same code as on ShotStatus. Merge this
		for stepcode, STEP in data['tasks_by_step'].items():
			for what in summary_statuses.keys():
				statuses = summary_statuses[what]
				sum_entry = self._make_dict('status')
				sum_entry.update({'_STEP': stepcode, '_STATUS': what})

				for status in summary_statuses[what]:
					if status in STEP['tasks_by_status']:
						entry = STEP['tasks_by_status'][status]
						for k in ('bid_days', 'days_adjust', 'worked', 'entity_count', 'frames'):
							sum_entry['status_'+k] += entry['status_'+k]
						for k in ('_status_seqnames', '_status_shots',
							      'status_entity_ids', 'status_seqnames_short'):
							if k not in entry and k in ('_status_seqnames','_status_shots'):
								continue # isnt imcluded in pickle - doesnt matter
							sum_entry[k].extend(entry[k])

				for k in ('_status_seqnames', 'status_seqnames_short'): # 'status_entity_ids',  shouldnt be necessary, but do it later for testing
					sum_entry[k] = sorted(set(sum_entry[k]))

				assert len(sum_entry['status_entity_ids']) == len(set(sum_entry['status_entity_ids']))
				STEP['tasks_by_status'][what] = sum_entry



#import UserList
class Weeks(object):
	_snapshots = tsconfig.DATABASE_SNAPSHOTS_WEEKLY
	_log = _loggers.register_logger(_LOGNAME+'.Weeks')

	def __init__(self, entity_type, projectname, app):
		self.app = app
		isinstance(app, StatusApp)
		assert projectname
		self.entity_type = entity_type
		self.projectname = projectname
		self.data = []
		self._get_data()
		self.calculate_progress()

	def _get_data(self):
		for weeknum, date, day, snapshot in self._snapshots[self.projectname]:
			data, flattened, displaydata = self.get_data(snapshot)
			self.data.append({
			    'weeknum':weeknum,
			    'date':date,
			    'day':day,
			    'snapshot':snapshot,
			    'data':data,
			    'flattened':flattened,
			    'displaydata':displaydata})

		# Add current status
		data, flattened, displaydata = self.get_data(None)
		self.data.append({'snapshot':None,
		                  'weeknum':'now',
		                  'date': dt.datetime.now().strftime('%Y-%m-%d'),
		                  'data':data,
		                  'flattened':flattened,
		                  'displaydata':displaydata})


	def get_data(self, weeknum, flattened=True, displaydata=False,
		         insert_snapshot_data=False): # todo: make this standalone
		return self.app.get_data(self.entity_type, self.projectname, weeknum)


	def calculate_progress(self):
		"""Calculate amount done per week for each step. This ought to be done with Pandas
		or something, but I dont have time to learn it now, so just a cheap hack for now"""
		by_step =  {}
		for weekdata in self.data:
			#for statusdata in weekdata['flattened']:
			done_statuses = [x for x in weekdata['flattened'] if x['_STATUS']=='DONE']
			for done in done_statuses:
				done['weeknum']       = weekdata['weeknum']
				done['date']          = weekdata['date']

				if done['_STEP'] == 'preview' and not done.get('status_frames'):
					# Fixme @29393: Task steps added or removed after project started,
					# so steps vary between snapshots
					done['frames_done']  = 0
				else:
					done['frames_done']  = done['status_frames']

				by_step.setdefault(done['_STEP'], [])
				by_step[done['_STEP']].append(done)

		for step, data in by_step.items():
			if step=='render':
				print step
				for entry in data:
					print '    {date} {status_percent_frames:.1f} {status_frames}'.format(**entry)


		total_frames = self.data[-1]['data']['total_frames']
		total_frames2 = tsconfig.TOTAL_FRAMES[self.projectname]

		for step, data in by_step.items():
			##if step!='render':
			##	entry['change_frames']  = 0
			##	entry['change_percent'] = 0
			##	continue
			for i, entry in enumerate(data):
				if i==0:
					entry['change_frames']  = 0
					entry['change_percent'] = 0
					entry['change_percent2'] = 0
				else:
					previous = data[i-1]
					# Fixme @29393: Task steps added or removed after project started,
					# so steps vary between snapshots
					##diff_frames = entry['status_frames'] - previous['status_frames']
					diff_frames = entry.get('status_frames',0) - previous.get('status_frames',0)
					entry['change_frames'] = diff_frames
					entry['change_percent'] = 100 * diff_frames / total_frames
					entry['change_percent2'] = 100 * diff_frames / total_frames2



class Days(Weeks):
	_snapshots = tsconfig.DATABASE_SNAPSHOTS
	_log = _loggers.register_logger(_LOGNAME+'.Days')

	def __init__(self, entity_type, projectname, app):
		self.app = app
		isinstance(app, StatusApp)
		self.entity_type = entity_type
		self.projectname = projectname
		self.data = {}

		for week, date, label, cachefile in self._snapshots[self._projectname]:
			data, flattened, displaydata = self.get_data(cachefile)
			self.data[date] = flattened
		self.data['2017-02-28'] = self.get_data(None)[1]

	def __getattr__(self, key):
		if isinstance(key, (int,long)):
			return self.data[key]
		raise KeyError(str(key))


def get_step(data, ste): # step='anim';status='ip'
	return data['tasks_by_step'].get(step, {})

def get_status(data, step, status): # step='anim';status='ip'
	return data['tasks_by_step'].get(step, {}).get('tasks_by_status',{}).get(status)

if __name__=='__main__':
	app = StatusApp()
	app.get_data('Shot','elias')
	tm = time.time()
	weeks = app.weeks('elias')
	weeks.save_csv()
	print round(time.time()-tm, 3)
	weeks