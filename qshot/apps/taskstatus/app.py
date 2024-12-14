# This would probably use 10 times less code - and be even 10 times harder to
# understand - if it was done with Pandas

from __future__ import division
from __future__ import print_function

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
from qshot import loggers
from qshot import constants as c
from qshot import api
import qshot.icons2 as qicons
import qshot.config.tasks as config_tasks
from qshot.lib.edl.timecode import time_pretty
import qshot.apps.taskstatus.config as tsconfig
import qshot.apps.taskstatus.gui as gui
import qshot.apps.taskstatus.stopwatch as stopwatch
from qshot.apps.taskstatus.config import _DISPLAYCOLUMNS as COL

import qshot.apps.taskstatus.shot_status as shot_status

if qshot.TYPE_CHECKING:
	from typing import Optional as op

class StatusApp(qshot.core.Application):
	id_2018 = ['TaskStatus', qshot.__id2__]
	_log = loggers.getLogger(__name__+'.StatusApp')

	def __init__(self, *args, **kwargs):
		super(StatusApp, self).__init__(*args, **kwargs)
		self._log.debug('init %s' % self)
		self._readers = {}
		self._summary_statuses = None
		self.stopwatch = stopwatch.FakeWatch()

	def load(self, projectname, conform_length=False, get_snapshots=True, stopwatch=True):
		self._log.debug('load %s start' % projectname)
		sourcedata, flatdata, displaydata = self.get_data(
			'Shot', projectname, conform_length=conform_length
		)
		# Using constants here as an experiment
		result = {
			COL.app_load.sourcedata: sourcedata,
			COL.app_load.flatdata: flatdata,
			COL.app_load.displaydata:displaydata,
			#C.weeks: None
		}
		self._log.info('load %s done' % projectname)
		return result

	def build_gui(self, parent=None):
		self._log.debug('')
		window = gui.StatusWindow(parent, app=self, defaultWidth=700, defaultHeight=900)
		projects_assets = api.execute_query(
			"SELECT code FROM Project"
			" WHERE properties LIKE '%show_taskStatusGui_asset%'"
			" ORDER BY code"
		)
		projects_assets = [pr['code'] for pr in projects_assets]
		projects_seq = ['fullgass', 'julenissen'] if qshot.DEBUGMODE else []
		#projects_seq = api.execute_query("SELECT code FROM Project"
		#								 " WHERE properties LIKE '%show_taskStatusGui_seq%'"
		#								 " ORDER BY code")
		#projects_seq = [pr['code'] for pr in projects_seq]
		projects_seq = ['sabeltann2', 'fullgass']# if qshot.DEBUGMODE else []

		tabs = []
		for prj in sorted(set(projects_assets + projects_seq)):
			if prj in projects_assets:
				tabs.append(['Asset', prj, prj.capitalize() + '\n Assets', qicons.shotgun.Asset.QIcon])
			if prj in projects_seq:
				tabs.append(['Shot', prj, prj.capitalize() + '\nSeqs', qicons.shotgun.Asset.QIcon])

		for i, (entity_type, projectname, label, icon) in enumerate(tabs):
			window.addTab(entity_type, projectname, label, icon)

		self.window = window
		window.tabWidget.setCurrentIndex(3)
		return window

	def get_data(
		    self,
			entity_type, # type: str
			projectname, # type: str
			snapshot_filename='',
			forceRefresh=False,
			ignore=None, # type: op[list[str]]
			conform_length=False
		):
		self._log.debug('')
		# Called by StatusWidget.getData()
		key = (entity_type, projectname)
		if key not in self._readers:
			self._readers[key] = Reader(entity_type, projectname, self)

		reader = self._readers[key] # type: Reader

		if ignore is None:
			ignore = tsconfig.DEFAULT_IGNORE.get(projectname,{}).get(entity_type, {})

		sourcedata, flatdata = reader.get_data(
			forceRefresh = forceRefresh,
			summary_statuses=self.summary_statuses(),
			ignore = ignore
		)
		displaydata = reader.get_display_data(flatdata)
		if conform_length and not snapshot_filename:
			_conform_length(projectname, displaydata)
		return [sourcedata, flatdata, displaydata]

	def refresh(self):
		self._log.debug('')
		self._readers = {}

	def set_summary_statuses(self, args):
		from qshot.sql.model import Config
		dbstatuses = Config.find(Config.category=='task_summary_status')
		dbstatuses = dict((x.code.split('_')[1].upper(), x) for x in dbstatuses)
		if args.get('save'):
			for statuscode, values in args['statuses'].items():
				print('#dl3 %s %s %s' % (statuscode, dbstatuses[statuscode], values))
				dbstatuses[statuscode].value = ','.join(values)
			Config.commit()
		self.refresh()

		self._summary_statuses = args['statuses']
		if args.get('widget'):
			args['widget'].refresh()
		return

	def summary_statuses(self, return_strings=True):
		if return_strings and not self._summary_statuses:
			self._summary_statuses = tsconfig.summary_statuses(return_strings=True)
			return self._summary_statuses
		else:
			return tsconfig.summary_statuses(return_strings=False)

	def page(self):
		return self.window.page()

	def selectedEntities(self, page=None):
		if not page:
			page = self.window.page()
		return page._pageSelectedEntities()



class Reader(object):
	_log = loggers.getLogger(__name__+'.Reader')

	def __init__(self, entity_type, projectname, app):
		self._cachedData = None # type: shot_status.ShotStatus
		self._entity_type = entity_type
		self.projectname = projectname
		#self.APP = app  # APP OK 2018-10-27
		self.options = {
			'use_current_shitcount': True
		}

	def get_data(
		    self,
		    forceRefresh=False,
		    ignore=None, # type: op[list[str]]
		    summary_statuses=None
		):
		# type: (...) -> list | tuple[shot_status.ShotStatus, list[dict]]
		self._log.info("get_data -  forceRefresh=%s" % forceRefresh)
		if not self._cachedData or forceRefresh:
			self._log.debug('Fetch data from database')
			self._cachedData = shot_status.ShotStatus(
				self.projectname, summary_statuses=summary_statuses
			)
		if tsconfig.COUNT_TOTAL_FRAMES:
			self.current_total_frames = self._cachedData['total_frames']

		flattened = self.flatten(self._cachedData)
		##print(stopwatch.format_report(sw.get_last_aggregated_report()))
		return self._cachedData, flattened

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
		"""
		stepcodes = [
			x.code for x in config_tasks.get_steps('Shot', self.projectname)
			if x.code not in ('animatic','editorial')
		]

		flattened = []

		for stepcode in stepcodes:
			def booger():
				statuscodes = []
				stepdata = sourcedata['tasks_by_step'].get(stepcode, {})
				if not stepdata and stepcode=='preview':
					# Fixme @29393: Task steps added or removed after project started, so steps vary between snapshots
					statusdata = {}
				elif stepdata:
					# Use project's task status config to decide what to show -
					# not just those statuses that are set on the tasks. Otherwise,
					# the number of rows will change whenever one switches between
					# snapshots, which makes the gui harder to read
					statuscodes = [x.code for x in config_tasks.get_statuses('Task', self.projectname,  stepcode)]
					statuscodes.extend(['NONE','WORK','DONE'])

					statusdata = dict(
						(status, statusdata)
						for status, statusdata in stepdata['tasks_by_status'].items()
					)
				else:
					statusdata = {}
					statuscodes = [] # knerten, damnit

				for st in statusdata.keys():
					if st not in statuscodes:# and st != 'wish':
						warnings.warn('Unkown status: %s' % st)
				return statusdata, statuscodes
			statusdata, statuscodes = booger()

			total_frames = tsconfig.TOTAL_FRAMES.get(self.projectname, 666)
			for statuscode in statuscodes:
				status_entry = statusdata.get(statuscode) # type: shot_status.StatusEntry

				if not status_entry:
					flattened.append(
						shot_status.StatusEntryPlaceholder(
							status = statuscode,
							step = stepcode,
						)
					)
				else:
					status_entry = status_entry.copy()
					percent_frames = (100 * status_entry.status_frames) / total_frames
					status_entry.status_percent_frames = tsconfig._float_to_int(percent_frames, 1)

					if '_STATUS' not in status_entry:
						# This is stripped away in pickled snapshots
						status_entry['_STEP'] = stepcode
						status_entry['_STATUS'] = statuscode
					flattened.append(status_entry)
		return flattened


	def get_display_data(self, flatdata):
		self._log.debug('')
		displayrows = []
		for i, row in enumerate(flatdata):
			#print(row.status, row.status_frames)
			row = row # type: shot_status.StatusEntry
			row_data = {
				# The `code` value is {step.weight}_{status.weight} - eg 12_02, 07_11
				# this is just a cheap hack to ensure correct sorting, since Qshot is
				# stupid and always defaults to sorting by the code value
				COL.step: row._STEP,
				COL.status: row._STATUS,
				COL.entity_type: 'Task', # entity_type needs to be Task for status icons to work properly
				COL.link_type: self._entity_type,
				#COL.entity_count: row.status_entity_count,
				#COL.percent_frames: tsconfig._float_to_int(row.status_percent_frames),
				'projectname': self.projectname,
				'DISPLAY DATA hello': 'XX31e1dj'
			}

			row_data.update({
				COL.frames:    row.status_frames,
				COL.duration:  time_pretty(row.status_frames, hours=False),
				'Sequences': ','.join(row.status_seqnames_short)
			})

			row_data.update({
			    COL.x21_id: i,
			    COL.x21_code: '%04d' % i
			})
			for k, v in row_data.items():
				if k not in row:
					row[k] = v
			displayrows.append(row)

		#for row_data in sorted(displayrows, key=lambda x: x[COL.x21_code]):
		#	print('{step}/{status}/{percent_frames}% frames - entities: {entities}'
		#	      .format(**row_data))
		return displayrows

def _conform_length(projectname, displaydata):
	"""
	Adjust numbers for shot and framecount and progress percentages so that
	they reflect the total shot/frame numbers in a movie, even when not all
	shots have been created yet.

	This is only done to the final ``displaydata`` values that will be shown in
	the gui. It would be better to change the actual ``TaskStatus`` data, but
	that means having to dig much deeper into the code, so this will have to suffice
	for now."""
	return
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
			status_entry = sum_statuses[step][COL.none] # type: shot_status.StatusEntry
			try:
				status_entry[COL.entity_count] += extra_shots
			except:
				pass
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


	del(_result)
	_weekdata = _app.weekdata('kutoppen', ['anim','light','render','comp'])
	print(stopwatch.format_report(_app.stopwatch.get_last_aggregated_report()))
