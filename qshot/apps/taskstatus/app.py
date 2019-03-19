# This would probably use 10 times less code - and be even 10 times harder to
# understand - if it was done with Pandas

from __future__ import division

import os, sys, imp, time
import datetime as dt
import warnings

if __name__=='__main__': # Add Qshot to sys.path hack
	_x = os.path.dirname(__file__)
	while os.path.basename(_x) != 'qshot':
		_x = os.path.dirname(_x)
	imp.load_module('startup', *imp.find_module('startup', [_x])).startup()
	del(_x, imp)

if __name__=='__main__':
	from qshot.qt import QtGui
	qapp = QtGui.QApplication([])

import stopwatch
import qshot.core
import qshot
from qshot import Path
import qshot.icons2 as qicons
import qshot.config.tasks as config_tasks
from qshot.lib.edl.timecode import time_pretty
import qshot.apps.taskstatus.config as tsconfig
import qshot.apps.taskstatus.gui as gui
from qshot.apps.taskstatus.config import _DISPLAYCOLUMNS as COL

# Extracted Reader's snapshot functionality to SnapShotReader. Until some
# more testing is done, we'll keep the old functionality - so at the moment,
# there's a lot of identical code and ugly if/else hacks
SNAPSHOT_READER = True

USE_SNAPSHOT_CACHE = True

# Also big-time refactored ShotStatus. Keeping both versions for a little while
SHOTSTATUS_VERSION = 2
import qshot.apps.taskstatus.shot_status as shot_status


import qshot.loggers2 as _loggers
_LOGNAME = _loggers.getLogName(__file__)

class StatusApp(qshot.core.Application):
	id_2018 = ['TaskStatus', qshot.__id2__]
	_log = _loggers.getLogger(_LOGNAME+'.StatusApp')

	def __init__(self, *args, **kwargs):
		super(StatusApp, self).__init__(*args, **kwargs)
		self._log.debug('init %s' % self)
		self._readers = {}
		self._weeks = None
		self._days = None
		self._summary_statuses = None
		self.stopwatch = stopwatch.FakeWatch()

	def load(self, projectname, conform_length=False, get_snapshots=True, stopwatch=True):
		self._log.debug('load %s start' % projectname)
		C = COL.app_load
		if stopwatch:
			import stopwatch
			self.stopwatch = stopwatch.StopWatch()

		with self.stopwatch.timer('main'):
			sourcedata, flatdata, displaydata = self.get_data('Shot', projectname,
			                                                  conform_length=conform_length)
			# Using constants here as an experiment
			result = {C.sourcedata: sourcedata,
			          C.flatdata: flatdata,
			          C.displaydata:displaydata,
			          C.weeks: None}
			if get_snapshots:
				result[C.weeks] = self.weeks(projectname)
		self._log.info('load %s done' % projectname)
		return result

	def build_gui(self, parent=None):
		self._log.debug('')
		window = gui.StatusWindow(parent, app=self,
				                  defaultWidth=700,
				                  defaultHeight=900)
		tabs = [
				['Asset', 'sabeltann', 'Sabeltann Assets', qicons.shotgun.Asset.QIcon],
		        ['Shot',  'sabeltann', 'Sabeltann Seqs', qicons.shotgun.Shot.QIcon],	
		        ['Asset', 'knutsen2', 'Knutsen Assets', qicons.shotgun.Asset.QIcon],
		        ['Shot',  'kutoppen', 'Kutoppen Seqs', qicons.shotgun.Shot.QIcon],
				['Shot',  'elias', 'Elias Seqs', qicons.shotgun.Shot.QIcon]]

		for i, (entity_type, projectname, label, icon) in enumerate(tabs):
			window.addTab(entity_type, projectname, label, icon)
		if tsconfig.SHOW_SOLAN_WEEKLY:
			window.addSolanWeeklyOutput()

		self.window = window
		return window

	def get_data(self, entity_type, projectname, snapshot_filename='',
	             forceRefresh=False, ignore=None, conform_length=False):
		self._log.debug('')
		# Called by StatusWidget.getData()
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
		if conform_length and not snapshot_filename:
			_conform_length(projectname, displaydata)
		return [sourcedata, flatdata, displaydata]

	def weeks(self, projectname):
		self._weeks = Weeks('Shot', projectname, self, self.summary_statuses())
		return self._weeks

	def weekdata(self, projectname, steps, print_=False):
		"""
		Extracts grid data from weekly snapshots to display in the gui.
		Called by StatusWidget.selectionChanged()
		"""
		weeks = self.weeks(projectname)
		return weeks.extract_display_data(steps, print_)

	def days(self, projectname):
		if not self._days:
			self._days = Days('Shot', projectname, self)
		return self._days

	def refresh(self):
		self._log.debug('')
		self._readers = {}
		self._weeks = None
		self._days = None

	def set_summary_statuses(self, args):
		from qshot.sql.model import Config
		dbstatuses = Config.find(Config.category=='task_summary_status')
		dbstatuses = dict((x.code.split('_')[1].upper(), x) for x in dbstatuses)
		if args.get('save'):
			for statuscode, values in args['statuses'].items():
				print '#dl3', statuscode, dbstatuses[statuscode], values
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
	_log = _loggers.getLogger(_LOGNAME+'.Reader')
	if not SNAPSHOT_READER:
		_SNAPSHOT_CACHE = {'data': {}, 'flattened': {}}

	def __init__(self, entity_type, projectname, app):
		self._cachedData = None
		self._entity_type = entity_type
		self._projectname = projectname
		self._snapshots = {}
		self.APP = app  # APP OK 2018-10-27
		if SNAPSHOT_READER and not isinstance(self, SnapshotReader):
			self.snapshot_reader = SnapshotReader(entity_type, projectname, app)
		self.options = {
			'use_current_shitcount': True
		}

	def get_data(self, snapshot_filename, flatten=True,
	             forceRefresh=False, ignore=None, summary_statuses=None):
		self._log.info("get_data -  snapshot='%s', flatten=%s" % (snapshot_filename, flatten))

		sw = self.APP.stopwatch
		with sw.timer('Reader.get_data'):
			if snapshot_filename:
				if SNAPSHOT_READER:
					self._log.debug('Fetch data from snapshot reader')
					return self.snapshot_reader.load(snapshot_filename, summary_statuses)
				else:
					self._log.debug('Fetch cached snapshot')
					return self.__load_snapshot(snapshot_filename, flatten, summary_statuses)
			else:
				if not self._cachedData or forceRefresh:
					with sw.timer('Reader.get_db_data'):
						self._log.debug('Fetch data from database')
						self._cachedData = self.get_db_data(ignore, summary_statuses)

				if tsconfig.COUNT_TOTAL_FRAMES:
					self.current_total_frames = self._cachedData['total_frames']

				if flatten:
					with sw.timer('Reader.flatten'):
						flattened = self.flatten(self._cachedData)
					result = self._cachedData, flattened
				else:
					result = self._cachedData
		#print stopwatch.format_report(sw.get_last_aggregated_report())
		#print 'PISSPUNK'
		return result

	def get_db_data(self, ignore, summary_statuses):
		self._log.debug('')
		data = shot_status.ShotStatus(self._projectname,
				                      ##ignore=ignore,
		                              summary_statuses=summary_statuses)
		return data

	if not SNAPSHOT_READER:
		def __load_snapshot(self, snapshot_filename, flatten, summary_statuses, use_cache=True):
			self._log.debug('__load_snapshot: %s' % snapshot_filename)
			tm = time.time()

			if USE_SNAPSHOT_CACHE:
				if flatten and snapshot_filename in self._SNAPSHOT_CACHE['flattened']:
					return (self._SNAPSHOT_CACHE['data'][snapshot_filename],
					        self._SNAPSHOT_CACHE['flattened'][snapshot_filename])
				elif not flatten and snapshot_filename in self._SNAPSHOT_CACHE['data']:
					return self._SNAPSHOT_CACHE['data'][snapshot_filename]

			if self._projectname=='elias':
				cachepath = Path('N:/elias/.config/database_snapshots', snapshot_filename + '.pcl')
			else:
				cachepath = Path('N:/%s/.config/database_snapshots/weekly' % self._projectname,
					             snapshot_filename + '.pcl')

			import cPickle
			with open(cachepath, 'r') as f:
				snapshot = cPickle.load(f)
			self.__do_snapshot_combination_statuses(snapshot, summary_statuses)
			self._log.debug('Loaded snapshot in %s seconds' % round(time.time()-tm, 3))

			self._SNAPSHOT_CACHE['data'][snapshot_filename] = snapshot
			if flatten:
				tm = time.time()
				flattened = self.flatten(snapshot)
				self._log.debug('Flattened data in %s seconds' % round(time.time()-tm, 3))

				self._SNAPSHOT_CACHE['flattened'][snapshot_filename] = flattened
				return snapshot, flattened
			return snapshot

	def flatten(self, sourcedata):
		"""
		Extract TaskStatus entries from ShotStatus instance and put into
		a single level list for display in gui.
		
		For example, with a hierarchy that looks something like this...
		
		   'tasks_by_step': {
		       'anim': {
		           'tasks_by_status': {
		               'ip': <StatusEntry>,
		               'fin': <StatusEntry>,
		               ...
		           ...
		       'light': {
		           'tasks_by_status': {
		               'WORK': <StatusEntry>,
		               'DONE': <StatusEntry>
		   
		  >>> sourcedata['tasks_by_step']['anim']['tasks_by_status']['ip']
		  <StatusEntry for 'anim/ip' at 0xc35f438L>
		  
		We put all of this into a single list, containing each individual 
		``StatusEntry``, plus ``PlaceHolderRow`` intances for steps/statuses
		where no corresponding ``StatusEntry`` could be found.
		"""	# doc:2019-03
		self._log.debug('')
		statusWeights = tsconfig._get_status_weights(self._entity_type)		
		step_config = config_tasks.STEPS3[self._entity_type]
		stepcodes = [x.code for x in config_tasks.get_steps3('Shot', self._projectname)
				     if x.code not in ('animatic','editorial')]

		flattened = []
		#self.total_frames = sourcedata['total_frames']

		for stepcode in stepcodes:
			stepdata = sourcedata['tasks_by_step'].get(stepcode, [])
			if not stepdata and stepcode=='preview':
				# Fixme @29393: Task steps added or removed after project started, so steps vary between snapshots
				statusdata = {}
			else:
				# Use project's task status config to decide what to show -
				# not just those statuses that are set on the tasks. Otherwise,
				# the number of rows will change whenever one switches between
				# snapshots, which makes the gui harder to read
				status_config = config_tasks.get_statuses('Task', '',  '')
				statuscodes = [x.code for x in config_tasks.get_statuses('Task', self._projectname,  stepcode)]
				statuscodes.extend(['NONE','WORK','DONE'])
				##if stepcode == 'light':
				##	statuscodes.insert(-4, 'wish')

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
				status_entry = statusdata.get(statuscode)
				isinstance(status_entry, shot_status.StatusEntry)

				if not status_entry:
					flattened.append(PlaceHolderRow(self._entity_type, self._projectname, 
					                                stepcode, statuscode))
				else:
					status_entry = status_entry.copy()
					percent_frames = 100 * status_entry['status_frames'] / total_frames
					status_entry['status_percent_frames'] = percent_frames

					if '_STATUS' not in status_entry:
						# This is stripped away in pickled snapshots
						status_entry['_STEP'] = stepcode
						status_entry['_STATUS'] = statuscode
					flattened.append(status_entry)
		return flattened


	def get_display_data(self, flatdata):
		"""
		Takes a list of ``StatusEntry`` instances (extracted from a 
		``ShotStatus`` instance by ``Reader.flatten()``) and builds dict of 
		data for display in gui grid, containing a mix of data taken from each 
		``StatusEntry`` and some extra stuff that is added here. 
		
		For example, if the ``StatusEntry`` looks more or less like this: ::
		
		  <StatusEntry for 'layout/wtg' at 0xc2c4128>
		  {'_STATUS': 'wtg',
		  '_STEP': 'layout',
		  '_status_seqnames': ['q006.0', 'q016.0'...],
		  '_status_sequences': {u'q006.0': <StatusSeqEntry for 'q006.0' at 0xbe7afd0>,
								u'q016.0': <StatusSeqEntry for 'q016.0' at 0xc097cc0>},
		  '_status_shots': [{'cut_duration': 146, 'id': 37108, 'seqname': u'q006.0'}...],
		  'status_bid_days': 5.83,
		  'status_days_adjust': 0,
		  'status_entity_count': 35,
		  'status_entity_ids': [37108, 39176 ...],
		  'status_frames': 1412,
		  'status_percent_frames': 1.2219924014920078,
		  'status_tasks': [{'bid_days': None, 'cut_duration': 146, 'days_adjust': None,
							'entity_id': 37108,  'worked': None}...],
		  'status_worked': 7.1}
		  
		Then the display data will be somethig like this: ::
		
		  {'Duration': '58.8 sec',
		  'Frames': 1412,
		  'Sequences': '6,16...',
		  'Shot Ids': [37108, 39176, ...],
		  'bid_days': 5.8,
		  'code': '000',
		  'days_adjust': 0.0,
		  'entities': 35,
		  'entity_type': 'Shot',
		  'id': 0,
		  'percent_frames': 1.2219924014920078,
		  'projectname': 'sabeltann',
		  'status': 'wtg',
		  'step': 'layout',
		  'worked': 7.1}
 
		""" #  doc:2019-03
		self._log.debug('')
		displayrows = []
		for i, row in enumerate(flatdata):
			try:
				if (row['_STEP'],row['_STATUS'])==('anim', 'ip'): # debug
					row
			except:
				pass
			if isinstance(row, PlaceHolderRow):
				row_data = row.__dict__.copy()
				print('{step}/{status}/{percent_frames}'.format(**row_data))
			else:
				if not row.get('_PLACEHOLDER'):
					row_data = {
					    # The `code` value is {step.weight}_{status.weight} - eg 12_02, 07_11
					    # this is just a cheap hack to ensure correct sorting, since Qshot is
					    # stupid and always defaults to sorting by the code value
					    COL.step:             row['_STEP'],
					    COL.status:           row['_STATUS'],
					    COL.entity_type:      'Task', # entity_type needs to be Task for status icons to work properly
					    COL.link_type:        self._entity_type,
						COL.entity_count:     row['status_entity_count'],
						#COL.entity_ids:       row['status_entity_ids'],
						COL.percent_frames:   tsconfig._float_to_int(row['status_percent_frames']),
						'bid_days':           round(row['status_bid_days'], 1),
						'days_adjust':        round(row['status_days_adjust'], 1),
						'worked':             round(row['status_worked'], 1),
						'projectname':        self._projectname,
						'DISPLAY DATA hello': 'XX31e1dj'
					}
	
					if self._entity_type=='Shot':
						row_data.update({
							COL.frames:    row['status_frames'],
							COL.duration:  time_pretty(row['status_frames']),
							'Sequences': ','.join(row['status_seqnames_short'])})
					else:
						raise NotImplementedError('Asset')

			row_data.update({
			    COL.x21_id: i,
			    COL.x21_code: '%04d' % i
			})		
			displayrows.append(row_data)
			
		for row_data in sorted(displayrows, key=lambda x: x[COL.x21_code]):	
			print('{step}/{status}/{percent_frames}% frames - entity_count: {entity_count}'
			      .format(**row_data))
		return displayrows

	if not SNAPSHOT_READER:
		def __do_snapshot_combination_statuses(self, data, summary_statuses):
			self._log.debug('')
			# I don't remember what this is for. Called when loading snapshots
			# Same code as on ShotStatus. Merge this
			for stepcode, STEP in data['tasks_by_step'].items():
				for what in summary_statuses.keys():
					sum_entry = self.__make_dict('status')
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


	if not SNAPSHOT_READER:
		def __make_dict(self, prefix):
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


class SnapshotReader(Reader):
	_SNAPSHOT_CACHE = {'data': {},
	                   'flattened': {}}

	def load(self, snapshot_filename, summary_statuses, flatten=True):
		self._log.debug('__load_snapshot: %s' % snapshot_filename)

		if USE_SNAPSHOT_CACHE:
			if flatten and snapshot_filename in self._SNAPSHOT_CACHE['flattened']:
				return (self._SNAPSHOT_CACHE['data'][snapshot_filename],
				        self._SNAPSHOT_CACHE['flattened'][snapshot_filename])
			elif not flatten and snapshot_filename in self._SNAPSHOT_CACHE['data']:
				return self._SNAPSHOT_CACHE['data'][snapshot_filename]
		tm = time.time()
		sw = self.APP.stopwatch

		with sw.timer('SnapshotReader.load'):
			if self._projectname=='elias':
				cachepath = Path('N:/elias/.config/database_snapshots', snapshot_filename + '.pcl')
			else:
				cachepath = Path('N:/%s/.config/database_snapshots/weekly' % self._projectname,
					             snapshot_filename + '.pcl')

			with sw.timer('SnapshotReader [read pickle]'):
				import cPickle
				if not Path(cachepath).exists():
					self._log.warn('Missing cache file: %s' % cachepath )
					return [], []
				with open(cachepath, 'r') as f:
					snapshot = cPickle.load(f)
			self._log.debug("Loaded snapshot '%s' in %s seconds from %s" 
			                % (snapshot_filename, round(time.time()-tm, 3), cachepath.parent))

			with sw.timer('SnapshotReader [combination statuses]'):
				self._do_combination_statuses(snapshot, summary_statuses)


			self._SNAPSHOT_CACHE['data'][snapshot_filename] = snapshot

			with sw.timer('SnapshotReader [flatten]'):
				tm = time.time()
				flattened = self.flatten(snapshot)
				self._log.debug('Flattened data in %s seconds' % round(time.time()-tm, 3))

			self._SNAPSHOT_CACHE['flattened'][snapshot_filename] = flattened

		return snapshot, flattened


	def _do_combination_statuses(self, data, summary_statuses):
		self._log.debug('')
		# I don't remember what this is for. Called when loading snapshots.
		# Probably belongs on Weeks class
		# Old 2017 comment:  'Same code as on ShotStatus. Merge this'
		for stepcode, STEP in data['tasks_by_step'].items():
			for what in summary_statuses.keys():
				sum_entry = self._make_dict('status')
				sum_entry.update({'_STEP': stepcode, '_STATUS': what})

				for status in summary_statuses[what]:
					if status in STEP['tasks_by_status']:
						entry = STEP['tasks_by_status'][status]
						for k in ('bid_days', 'days_adjust', 'worked', 'entity_count', 'frames'):
							sum_entry['status_'+k] += entry['status_'+k]
						for k in ('_status_seqnames', '_status_shots',
							      'status_entity_ids', 'status_seqnames_short'):
							if k not in entry and k in ('_status_seqnames', '_status_shots'):
								# Not included in pickle - doesn't matter
								continue
							sum_entry[k].extend(entry[k])

				for k in ('_status_seqnames', 'status_seqnames_short'): # 'status_entity_ids',  shouldnt be necessary, but do it later for testing
					sum_entry[k] = sorted(set(sum_entry[k]))

				assert len(sum_entry['status_entity_ids']) == len(set(sum_entry['status_entity_ids']))
				STEP['tasks_by_status'][what] = sum_entry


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


class Weeks(object):
	"""
	Collects the per-week status entries in the Details/History panel.
	"""
	_snapshots = tsconfig.DATABASE_SNAPSHOTS_WEEKLY
	_log = _loggers.getLogger(_LOGNAME+'.Weeks')

	def __init__(self, entity_type, projectname, app, summary_statuses):
		self.app18 = qshot.connect_app2018(self, app, 'TaskStatus/weeks')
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
				    self.app18.get_data(self.entity_type, self.projectname, snapshot_filename)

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
		    self.app18.get_data(self.entity_type, self.projectname)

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
##		return self.app18.get_data(self.entity_type, self.projectname, snapshot_filename)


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

##		for step, data in by_step.items():
##			if step=='render':
##				print step
##				for entry in data:
##					print '    {date} {status_percent_frames:.1f} {status_frames}'.format(**entry)
##
##		total_frames = self.data[-1]['data']['total_frames']
##		total_frames = self.data[-1]['total_frames']
##		total_frames2 = tsconfig.TOTAL_FRAMES[self.projectname]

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


	def extract_display_data(self, steps, print_=False):
		if isinstance(steps, basestring):
			steps = [steps]
		weekdata = []
		for week in self.data: # week = weeks.data[0]
			# FixMe: Move this to Weeks?
			for step in steps:
				work = [x for x in week['flattened'] if x['_STEP'] == step and x['_STATUS']=='WORK']
				done = [x for x in week['flattened'] if x['_STEP'] == step and x['_STATUS']=='DONE']
				entry = {'weeknum': week['weeknum'],
				         'date': week['date'],
				         COL.w_step: step, 'entity_type': 'Shot',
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
					if print_:
						print week['date'], 'count: %s, frames: %s' % (week['data']['total_entity_count'],
						                                               week['data'].get('total_frames'))
					entry['total_shotcount'] = week['data']['total_entity_count']
					entry['total_frames'] = week['data'].get('total_frames')
				except:
					if print_:
						week['date'], 'count: %s, frames: %s' % (week['data']['total_entity_count'],
						                                         week['data']['total_frames'])
					if week['data']:
						entry['total_shotcount'] = week['data']['total_entity_count']
						entry['total_frames'] = week['data']['total_frames']
					else:
						entry['total_shotcount'], entry['total_frames'] = 0, 0

				weekdata.append(entry)
		return weekdata


class Days(Weeks):
	_snapshots = tsconfig.DATABASE_SNAPSHOTS
	_log = _loggers.getLogger(_LOGNAME+'.Days')

	def __init__(self, entity_type, projectname):
		#self.app = qshot.connect_app2018(self, app, 'TaskStatus/Days')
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
	def __init__(self, link_type, projectname, stepcode, statuscode):
		##self._log.debug('')
		self.__dict__ = {
		    '_STATUS':            statuscode,
		    '_STEP':              stepcode,
		    'status':             statuscode,
		    'step':               stepcode,
		    '_PLACEHOLDER':       True,
		    COL.entity_count:     [],
		    COL.entity_ids:       [],
		    COL.entity_type:      'Task',
		    COL.link_type:        link_type,
		    COL.percent_frames:   0,
		    COL.frames:           0,
		    COL.duration:         '0',
		    'Sequences':          '',
		    'bid_days':           0,
		    'days_adjust':        0,
		    'worked':             0,
		    'projectname':        projectname,
		    'DISPLAY DATA hello': 'XX31e1dj-PlaceHolder'
		    }

	def __repr__(self):
		return "<PlaceHolderRow for '%s/%s' at %s>" % (self._STEP, self._STATUS, hex(id(self)))


def _conform_length(projectname, displaydata):
	"""
	Adjust numbers for shot and framecount and progress percentages so that
	they reflect the total shot/frame numbers in a movie, even when not all
	shots have been created yet.

	This is only done to the final ``displaydata`` values that will be shown in
	the gui. It would be better to change the actual ``TaskStatus`` data, but
	that means having to dig much deeper into the code, so this will have to suffice
	for now."""
	target_frames = tsconfig.TOTAL_FRAMES.get(projectname)
	target_shotcount  = tsconfig.TOTAL_SHOTS.get(projectname)
	STEP, STATUS = COL.step, COL.status

	for entry in displaydata:
		if COL.frames in entry:
			entry[COL.framecount_orig] = entry[COL.frames]
			entry[COL.entcount_orig] = entry[COL.entity_count]
			entry[COL.duration_orig] = entry[COL.duration]
			entry[COL.percent_orig] = entry[COL.percent_frames]

	if not target_frames and not target_shotcount:
		return
	all_statuses = dict((x[STEP], {}) for x in displaydata)
	sum_statuses = dict((x[STEP], {}) for x in displaydata)


	for x in displaydata:
		if x[STATUS] in COL.summary_status_names:
			sum_statuses[x[STEP]][x[STATUS]] = x
		else:
			all_statuses[x[STEP]][x[STATUS]] = x

	# OH BUT WHAT THE FUCK 2018-05
	for step, statuses in all_statuses.items():
		for stausentry in statuses.values():
			stausentry[COL.frames] = 0 # OH BUT WHAT THE FUCK 2018-05
			stausentry[COL.entcount_orig] = 0 # OH BUT WHAT THE FUCK 2018-05
			stausentry[COL.entity_count] = 0 # OH BUT WHAT THE FUCK 2018-05

	(sum_step_framecount, sum_step_shotcount,
     sum_total_framecount, sum_total_shotcount) = {},{},{},{}

	for step in all_statuses.keys():
##		for k in COL.summary_status_names:
##			sum_statuses[step][k][COL.framecount_orig] = sum_statuses[step][k][COL.frames]
##			sum_statuses[step][k][COL.entcount_orig]   = sum_statuses[step][k][COL.entity_count]

		sum_step_framecount[step] = sum([x.get(COL.frames, 0)
	                                     for x in all_statuses[step].values()])
		sum_step_shotcount[step] = sum([len(x.get(COL.entity_ids,[]))
	                                    for x in all_statuses[step].values()])

		sum_total_framecount[step] = sum([x.get(COL.frames, 0)
	                                      for x in sum_statuses[step].values()])
		sum_total_shotcount[step] = sum([len(x.get(COL.entity_ids, []))
	                                     for x in sum_statuses[step].values()])


	# Add none-existent frames to each step's NONE summary status
	for step, framecount in sum_total_framecount.items():
		extra_frames = target_frames - framecount
		if extra_frames > 0:
			sum_statuses[step][COL.none][COL.frames] += extra_frames

	# Add number of none-existent shots to NONE summary status
	if target_shotcount:
		for step, shotcount in sum_total_shotcount.items():
			extra_shots = target_shotcount - shotcount
			#if extra_frames > 0:
			sum_statuses[step][COL.none][COL.entity_count] += extra_shots

	# Add number of none-existent frames to each step's Waiting status
	for step, framecount in sum_step_framecount.items():
		wtg = all_statuses[step]['wtg']
##		wtg[COL.framecount_orig] = wtg[COL.frames]

		extra_frames = target_frames - framecount
		wtg[COL.frames] += extra_frames
		wtg[COL.duration] = time_pretty(wtg[COL.frames])

	# Add number of none-existent shots to each step's Waiting status
	if target_shotcount:
		for step, shotcount in sum_step_shotcount.items():
			wtg = all_statuses[step]['wtg']
			wtg[COL.entcount_orig] = wtg[COL.entity_count]

			extra_shots = target_shotcount - shotcount
			wtg[COL.entity_count] += extra_shots

	# Recaclulate frame percentages
##	for step, stepdata in all_statuses.items():
##		wtg = stepdata['wtg']
##		if COL.frames in wtg: # all status entries should have complete dict, including PlaceHolders
##			percent_frames = int(100 * wtg[COL.frames] / target_frames) # int'ing should be optional
##			wtg[COL.percent_frames] = percent_frames


	for step, stepdata in all_statuses.items():
		for status, statusdata in stepdata.items():
			if COL.percent_frames in statusdata: # all status entries should have complete dict, including PlaceHolders
				percent_frames = round(100 * statusdata[COL.frames] / target_frames, 1) # int'ing should be optional
##				if percent_frames < 1 and percent_frames > 0:
##					statusdata[COL.percent_frames] = round(percent_frames, 1)
##				else:
##					statusdata[COL.percent_frames] = int(percent_frames)
				statusdata[COL.percent_frames] =  tsconfig._float_to_int(percent_frames)
				wtg[COL.duration] = time_pretty(wtg[COL.frames])

##				if percent_frames>0:
##					if percent_frames != statusdata[COL.percent_frames]:
##						print step, status,  statusdata[COL.percent_frames], '>', percent_frames


	for step, stepdata in sum_statuses.items():
		none = stepdata['NONE']
		if COL.frames in none: # all status entries should have complete dict, including PlaceHolders
			percent_frames = 100 * none[COL.frames] / target_frames # int'ing should be optional
			#if percent_frames < 1:
			#	none[COL.percent_frames] = round(percent_frames, 1)
			#else:
			#	none[COL.percent_frames] = int(percent_frames)
			none[COL.percent_frames] = tsconfig._float_to_int(percent_frames)


##			print step, wtg[COL.percent_frames], '>', percent_frames
##		else:
##			print step,'wtg: no frames'


##	for step, stepdata in all_statuses.items():
##		for status, statusdata in stepdata.items():
##			if COL.percent_frames in statusdata: # all status entries should have complete dict, including PlaceHolders
##				percent_frames = int(100 * statusdata[COL.frames] / target_frames) # int'ing should be optional
##				if percent_frames>0:
##					if percent_frames != statusdata[COL.percent_frames]:
##						print step, status,  statusdata[COL.percent_frames], '>', percent_frames


if __name__=='__main__':
	_app = StatusApp()
	_snapshots = False
	_result = _app.load('kutoppen', conform_length=True, get_snapshots=False, stopwatch=False)


	C = COL.app_load
	displaydata, weeks, sourcedata, flatdata \
		    = [_result[x] for x in [C.displaydata, C.weeks, C.sourcedata, C.flatdata]]

	[x.pop('Shot Ids') for x in displaydata]

	del(_result)
	_weekdata = _app.weekdata('kutoppen', ['anim','light','render','comp'])
	print stopwatch.format_report(_app.stopwatch.get_last_aggregated_report())
