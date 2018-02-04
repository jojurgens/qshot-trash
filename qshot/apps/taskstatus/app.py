from __future__ import division

import os, sys, imp, time
import datetime as dt
import warnings

# ------------------------------------------------------------------------------
# set sys.path
if __name__=='__main__':
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
# ------------------------------------------------------------------------------

if __name__=='__main__':
	from qshot.qt import QtGui
	qapp = QtGui.QApplication([])

import _qshot_core
import qshot
from qshot import Path
import qshot.icons2 as qicons
from qshot.lib.edl.timecode import time_pretty
import qshot.apps.taskstatus.config as tsconfig
import qshot.apps.taskstatus.gui as gui

# Extracted Reader's snapshot functionality to SnapShotReader. Until some
# more testing is done, we'll keep the old functionality - so at the moment,
# there's a lot of identical code and ugly if/else hacks
SNAPSHOT_READER = True

USE_SNAPSHOT_CACHE = True

# Also big-time refactored ShotStatus. Keeping both versions for a little while
SHOTSTATUS_VERSION = 2
if SHOTSTATUS_VERSION==1:
	import qshot.apps.taskstatus.shot_status as shot_status
elif SHOTSTATUS_VERSION==2:
	import qshot.apps.taskstatus.shot_status2 as shot_status
else:
	import qshot.apps.taskstatus.shot_status3 as shot_status
import qshot.apps.taskstatus.shot_status2 as shot_status2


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
				['Asset', 'kutoppen', 'Kutoppen Assets'], ##, qicons.shotgun.Asset.QIcon],
		        ['Shot',  'kutoppen', 'Kutoppen Seqs'], ##, qicons.shotgun.Shot.QIcon],
				['Asset', 'elias', 'Elias Assets'], ##, qicons.shotgun.Asset.QIcon],
				['Shot',  'elias', 'Elias Seqs']] ##, qicons.shotgun.Shot.QIcon]]

		for i, (entity_type, projectname, label) in enumerate(tabs):
			window.addTab(entity_type, projectname, label)
		window.addSolanWeeklyOutput()

		self.window = window
		window.setWindowTitle(window.windowTitle()+'-v%i' % SHOTSTATUS_VERSION)
		return window


	def get_data(self, entity_type, projectname, snapshot_filename='',
	             forceRefresh=False, ignore=None):
		key = (entity_type, projectname)
		if key not in self._readers:
			self._readers[key] = Reader(entity_type, projectname, self)

		reader = self._readers[key]
		isinstance(reader, Reader)

		if ignore is None:
			ignore = tsconfig.DEFAULT_IGNORE.get(projectname,{}).get(entity_type, {})

		sourcedata, flatdata = reader.get_data(snapshot_filename,
				                               flatten = True,
				                               forceRefresh = forceRefresh,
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

	def weeks(self, projectname):
		#if not self._weeks:
		self._weeks = Weeks('Shot', projectname, self, self.summary_statuses())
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



class Reader(object):
	_log = _loggers.register_logger(_LOGNAME+'.Reader')
	if not SNAPSHOT_READER:
		_SNAPSHOT_CACHE = {'data': {}, 'flattened': {}}

	def __init__(self, entity_type, projectname, app):
		self._cachedData = None
		self._entity_type = entity_type
		self._projectname = projectname
		self._snapshots = {}
		self.APP = app
		if SNAPSHOT_READER and not isinstance(self, SnapshotReader):
			self.snapshot_reader = SnapshotReader(entity_type, projectname, app)
		self.options = {
			'use_current_shitcount': True
		}

	def get_data(self, snapshot_filename, flatten=True,
	             forceRefresh=False, ignore=None, summary_statuses=None):
		self._log.info("get_data = snapshot='%s', flatten=%s" % (snapshot_filename, flatten))
		if snapshot_filename:
			if SNAPSHOT_READER:
				return self.snapshot_reader.load(snapshot_filename, summary_statuses)
			else:
				return self.load_snapshot(snapshot_filename, flatten, summary_statuses)
		else:
			if not self._cachedData or forceRefresh:
				self.get_db_data(ignore, summary_statuses)

			if tsconfig.COUNT_TOTAL_FRAMES:
				self.current_total_frames = self._cachedData['total_frames']

			if flatten:
				flattened = self.flatten(self._cachedData)
				return self._cachedData, flattened
			return self._cachedData

	#@timing
	def get_db_data(self, ignore, summary_statuses):
		self._log.debug('')
		if not ignore:
			raise qshot.ArgumentError('ignore')
		assume_length = None
		data = shot_status.ShotStatus(self._projectname,
				                      ignore=ignore,
		                              summary_statuses=summary_statuses,
				                      assume_length=None)
		self._cachedData = data

	if not SNAPSHOT_READER:
		def load_snapshot(self, snapshot_filename, flatten, summary_statuses, use_cache=True):
			self._log.debug('load_snapshot: %s' % snapshot_filename)

			if USE_SNAPSHOT_CACHE:
				if flatten and snapshot_filename in self._SNAPSHOT_CACHE['flattened']:
					return (self._SNAPSHOT_CACHE['data'][snapshot_filename],
					        self._SNAPSHOT_CACHE['flattened'][snapshot_filename])
				elif not flatten and snapshot_filename in self._SNAPSHOT_CACHE['data']:
					return self._SNAPSHOT_CACHE['data'][snapshot_filename]

			tm = time.time()
			##if isinstance(snapshot, int):
			##	snapshot = tsconfig.DATABASE_SNAPSHOTS[snapshot].split(' ')[-1]

			if self._projectname=='elias':
				cachepath = Path('N:/elias/.config/database_snapshots', snapshot_filename + '.pcl')
			else:
				cachepath = Path('N:/%s/.config/database_snapshots/weekly' % self._projectname,
					             snapshot_filename + '.pcl')

			import cPickle
			with open(cachepath, 'r') as f:
				snapshot = cPickle.load(f)
			self._do_snapshot_combination_statuses(snapshot, summary_statuses)
			self._log.debug('Loaded snapshot in %s seconds' % round(time.time()-tm, 3))

			self._SNAPSHOT_CACHE['data'][snapshot_filename] = snapshot
			if flatten:
				tm = time.time()
				flattened = self.flatten(snapshot)
				self._log.debug('Flattened data in %s seconds' % round(time.time()-tm, 3))

				self._SNAPSHOT_CACHE['flattened'][snapshot_filename] = flattened
				return snapshot, flattened
			return snapshot


	#@timing
	def flatten(self, sourcedata):
		self._log.debug('')

		statusWeights = tsconfig._get_status_weights(self._entity_type)
		import qshot.config_tasks as config_tasks
		step_config = config_tasks.STEPS3[self._entity_type]
		stepcodes = [x.code for x in config_tasks.get_steps3('Shot', self._projectname)
				     if x.code not in ('animatic','editorial')]

		gridData = []
		flattened = []
		#self.total_frames = sourcedata['total_frames']

		for stepcode in stepcodes:

			stepdata = sourcedata['tasks_by_step'].get(stepcode, [])
			if not stepdata and stepcode=='preview':
				# Fixme @29393: Task steps added or removed after project started, so steps vary between snapshots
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

			total_frames = tsconfig.TOTAL_FRAMES[self._projectname]
			for statuscode in statuscodes:
				# The `code` value is {step.weight}_{status.weight} - eg 12_02, 07_11
				# this is just a cheap hack to ensure correct sorting, since Qshot is
				# stupid and always defaults to sorting by the code value
##				code_sort_hack = self._sortcolumn_hack(statuscode, stepcode, statusWeights, step_config),
				row_data = None
				status_entry = statusdata.get(statuscode)
				isinstance(status_entry, shot_status2.StatusEntry)

				if not status_entry:
					flattened.append(PlaceHolderRow(self._entity_type, stepcode, statuscode))
				else:
					status_entry = status_entry.copy()
					percent_frames = 100 * status_entry['status_frames'] / total_frames
					status_entry['status_percent_frames'] = percent_frames

					if '_STATUS' not in status_entry:
						# This is stripped away in pickled snapshots
						status_entry['_STEP'] = stepcode
						status_entry['_STATUS'] = statuscode

					row_data = {
						# The `code` value is {step.weight}_{status.weight} - eg 12_02, 07_11
						# this is just a cheap hack to ensure correct sorting, since Qshot is
						# stupid and always defaults to sorting by the code value
					    'step':           stepcode,
					    'status':         statuscode,
					    'entities':       status_entry['status_entity_count'],
					    ##'percent_shots':  666,#statusdata['_status_entity_count'] / sourcedata['total_entity_count'],
					    'percent_frames': tsconfig._float_to_int(percent_frames),
					    'Shot Ids':       status_entry['status_entity_ids'],
					    'entity_type':    self._entity_type,
					    'bid_days':       round(status_entry['status_bid_days'],1),
					    'days_adjust':    round(status_entry['status_days_adjust'],1),
					    'worked':         round(status_entry['status_worked'],1),
					}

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


	##@timing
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
			displayrows.append(row_data)
		return displayrows


##	def _placeholder_row(self, stepcode, statuscode):
##		##self._log.debug('')
##		row_data = {#'_sortcolumn': code_sort_hack,
##				    '_STATUS': statuscode,
##				    '_STEP': stepcode,
##				    '_PLACEHOLDER': True,
##				    'entities': [],
##				    'entity_type': self._entity_type}
##		return row_data


	if not SNAPSHOT_READER:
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

	if not SNAPSHOT_READER:
		def _do_snapshot_combination_statuses(self, data, summary_statuses):
			self._log.debug('')
			# I don't remember what this is for. Called when loading snapshots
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
									# Not included in pickle - doesn't matter
									continue
								sum_entry[k].extend(entry[k])

					for k in ('_status_seqnames', 'status_seqnames_short'): # 'status_entity_ids',  shouldnt be necessary, but do it later for testing
						sum_entry[k] = sorted(set(sum_entry[k]))

					assert len(sum_entry['status_entity_ids']) == len(set(sum_entry['status_entity_ids']))
					STEP['tasks_by_status'][what] = sum_entry


class SnapshotReader(Reader):
	_SNAPSHOT_CACHE = {'data': {},
	                   'flattened': {}}

	def load(self, snapshot_filename, summary_statuses):
		self._log.debug('load_snapshot: %s' % snapshot_filename)

		if USE_SNAPSHOT_CACHE:
			if flatten and snapshot_filename in self._SNAPSHOT_CACHE['flattened']:
				return (self._SNAPSHOT_CACHE['data'][snapshot_filename],
				        self._SNAPSHOT_CACHE['flattened'][snapshot_filename])
			elif not flatten and snapshot_filename in self._SNAPSHOT_CACHE['data']:
				return self._SNAPSHOT_CACHE['data'][snapshot_filename]

		tm = time.time()
##		if isinstance(snapshot, int):
##			snapshot = tsconfig.DATABASE_SNAPSHOTS[snapshot].split(' ')[-1]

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

		tm = time.time()
		flattened = self.flatten(snapshot)
		self._log.debug('Flattened data in %s seconds' % round(time.time()-tm, 3))

		self._SNAPSHOT_CACHE['flattened'][snapshot_filename] = flattened
		return snapshot, flattened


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
		# I don't remember what this is for. Called when loading snapshots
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
								# Not included in pickle - doesn't matter
								continue
							sum_entry[k].extend(entry[k])

				for k in ('_status_seqnames', 'status_seqnames_short'): # 'status_entity_ids',  shouldnt be necessary, but do it later for testing
					sum_entry[k] = sorted(set(sum_entry[k]))

				assert len(sum_entry['status_entity_ids']) == len(set(sum_entry['status_entity_ids']))
				STEP['tasks_by_status'][what] = sum_entry


class Weeks(object):
	"""
	Collects the per-week status entries in the Details/History panel.
	"""
	_snapshots = tsconfig.DATABASE_SNAPSHOTS_WEEKLY
	_log = _loggers.register_logger(_LOGNAME+'.Weeks')

	def __init__(self, entity_type, projectname, app, summary_statuses):
		self.app = app
		isinstance(app, StatusApp)
		assert projectname
		self.entity_type = entity_type
		self.projectname = projectname
		self.__summary_statuses = summary_statuses
		self.snapshot_reader = SnapshotReader(entity_type, projectname, app)
		self.data = []
		self._get_data()
		self.calculate_progress()

	def _get_data(self):
		# This gets data from the app, at the same time as the app actually
		# instances this class. Should just pass all weeks from App to this
		for weeknum, date, day, snapshot_filename in self._snapshots[self.projectname]:
			if SNAPSHOT_READER:
				load = self.snapshot_reader.load
				data, flattened = load(snapshot_filename,
					                   summary_statuses = self.__summary_statuses)
			else:
				(data, flattened, displaydata) = \
				    self.app.get_data(self.entity_type, self.projectname, snapshot_filename)

			self.data.append({
			    'weeknum': weeknum,
			    'date': date,
			    'day': day,
			    'snapshot': snapshot_filename,
			    'data': data, # needed for `total_frames` in a few places
			    #'total_frames': data['total_frames'],
			    'flattened': flattened,
			    'displaydata': 1})

		# Add current status
##		data, flattened, displaydata = self.get_data(None)
		(data, flattened, displaydata) = \
		    self.app.get_data(self.entity_type, self.projectname)

		self.data.append({'snapshot': None,
		                  'weeknum': 'now',
		                  'date': dt.datetime.now().strftime('%Y-%m-%d'),
		                  'data': data, # needed for `total_frames` in a few places
		                  #'total_frames': data['total_frames'],
		                  'flattened': flattened,
		                  'displaydata': displaydata})
		self.last_data_total_frames = data['total_frames']


##	def get_data(self, snapshot_filename, flattened=True, displaydata=False):
##		# FixMe: Make this standalone
##		# FixMe: bah
##		return self.app.get_data(self.entity_type, self.projectname, snapshot_filename)


	def calculate_progress(self):
		"""Calculate amount done per week for each step. This should probably
		be done  Pandas, but no time to refactor it now."""
		by_step =  {}
		for weekdata in self.data:
			done_statuses = [x for x in weekdata['flattened'] if x['_STATUS']=='DONE']
			for done in done_statuses:
				done['weeknum']       = weekdata['weeknum']
				done['date']          = weekdata['date']

				if done['_STEP'] == 'preview' and not done.get('status_frames'):
					# Fixme @29393: Task steps added or removed after project started, so steps vary between snapshots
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


		#total_frames = self.data[-1]['data']['total_frames']
		#total_frames = self.data[-1]['total_frames']
		#total_frames2 = tsconfig.TOTAL_FRAMES[self.projectname]

		for step, data in by_step.items():
			for i, entry in enumerate(data):
				if i==0:
					entry['change_frames']  = 0
					entry['change_percent'] = 0
					entry['change_percent2'] = 0
				else:
					previous = data[i-1]
					# Fixme @29393: Task steps added or removed after project started, so steps vary between snapshots
					diff_frames = entry.get('status_frames',0) - previous.get('status_frames',0)
					entry['change_frames'] = diff_frames

					# Percent change based on LAST entry in snapshot data
					entry['change_percent'] = 100 * diff_frames / self.last_data_total_frames

					# Percent change based on project default length
					entry['change_percent2'] = 100 * diff_frames / tsconfig.TOTAL_FRAMES[self.projectname]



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
##		self.data['2017-02-28'] = self.get_data(None)[1] # huh?

	def __getattr__(self, key):
		if isinstance(key, (int,long)):
			return self.data[key]
		raise KeyError(str(key))


class PlaceHolderRow(qshot.sdict):
	def __init__(self, entity_type, stepcode, statuscode):
		##self._log.debug('')
		self.__dict__ = {#'_sortcolumn': code_sort_hack,
		                 '_STATUS': statuscode,
		                 '_STEP': stepcode,
		                 '_PLACEHOLDER': True,
		                 'entities': [],
		                 'entity_type': entity_type}

	def __repr__(self):
		return "<PlaceHolderRow for '%s/%s' at %s>" % (self._STEP, self._STATUS, hex(id(self)))


##def get_step(data, step): # step='anim';status='ip'
##	return data['tasks_by_step'].get(step, {})

##def get_status(data, step, status): # step='anim';status='ip'
##	return data['tasks_by_step'].get(step, {}).get('tasks_by_status',{}).get(status)

if __name__=='__main__':
	app = StatusApp()
	app.get_data('Shot','elias')
	tm = time.time()
	weeks = app.weeks('elias')
	weeks.save_csv()
	print round(time.time()-tm, 3)
	weeks