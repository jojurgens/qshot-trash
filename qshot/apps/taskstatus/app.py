import sys
if __name__=='__main__':
	from qshot.qt import QtGui
	qapp = QtGui.QApplication([])
import _qshot_core
import qshot
from qshot import Path
import gui
import shot_status
import config as tsconfig
from qshot.lib.edl.timecode import time_pretty

class StatusApp(_qshot_core.Application):
	__id__ = ('qScripts','StatusApp_%s%s' \
	           % (qshot.__version__, ('', '_maya')['maya' in sys.executable]))

	name = 'StatusApp'
	def __init__(self, *args, **kwargs):
		super(StatusApp, self).__init__(*args, **kwargs)
		self.readers = {}


	def build_gui(self, parent=None):
		window = gui.StatusWindow(parent, app=self,
		                          defaultWidth=600,
		                          defaultHeight=800)
		tabs = [['Asset', 'elias', 'Elias Assets'],
		        ['Shot',  'elias', 'Elias Shots'],
		        #['Shot',  'solan3','Solan3 Shots'],
		        #['Shot',  'knerten4','Knerten4 Shots'],
		        #['Asset', 'odd', 'Odd Assets'],
		        #['Shot',  'odd', 'Odd Shots'],
		        #['Shot',  'hakkebakke',  'Hakke Shots',
		        ]

		for i, (entity_type, projectname, label) in enumerate(tabs):
			window.addTab(entity_type, projectname, label)
		window.addSolanWeeklyOutput()
		window.addScheduleBoard()

		self.window = window
		return window

	def get_data(self, entity_type, projectname, snapshot='',
	             forceRefresh=False, ignore=None):
		if (entity_type, projectname) not in self.readers:
			self.readers[(entity_type, projectname)] = Reader(entity_type, projectname, self)
		reader = self.readers[(entity_type, projectname)]

		sourcedata, flatdata = reader.get_data(snapshot,
		                                       flatten=True,
		                                       forceRefresh=forceRefresh,
		                                       ignore=ignore)
		displaydata = reader.get_display_data(flatdata)
		return sourcedata, flatdata, displaydata

	def ignored(self, projectname, entity_type):
		if hasattr(self.window, '_toolBar'):
			return [item.code for item in ignore]
		else:
			tsconfig.DEFAULT_IGNORE.get(projectname,{}).get(entity_type)




class Reader(object):
	def __init__(self, entity_type, projectname, app):
		self._cachedData = None
		self._entity_type = entity_type
		self._projectname = projectname
		self.APP = app
		self.options = {
		    'use_current_shitcount': True
		    }

	def get_data(self, snapshot, flatten=True, forceRefresh=False, ignore=None, insert_snapshot_data=True):
		if snapshot:
			from qshot.apps.taskstatus.shot_status import _DictOfThings
			cache = ('N:/elias/.config/database_snapshots'
			         '/taskstatus_qshot4_%s.pcl') % snapshot
			if not Path(cache).exists():
				cache = ('N:/elias/.config/database_snapshots'
					     '/taskstatus_weekly_qshot4_%s.pcl') % snapshot
			import cPickle
			with open(cache, 'r') as f:
				snapshot = cPickle.load(f)
			if flatten:
				flattened = self.flatten(snapshot)
				return snapshot, flattened
			return snapshot
		else:
			if not self._cachedData or forceRefresh:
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
				                              assume_length=None)
				self._cachedData = data

				if insert_snapshot_data:
					self._insert_snapshot_data(data)

			self.current_total_frames = self._cachedData['total_frames']
			if flatten:
				flattened = self.flatten(self._cachedData)
				return self._cachedData, flattened
			return self._cachedData


	def flatten(self, sourcedata):
		import qshot.config_tasks as config_tasks
		step_config = config_tasks.STEPS3[self._entity_type]

		statusWeights = tsconfig._get_status_weights(self._entity_type)
		gridData = []
		flattened = []
		#self.total_frames = sourcedata['total_frames']

		stepcodes = [x.code for x in config_tasks.get_steps3('Shot', 'elias')
		             if x.code not in ('animatic','editorial')]

		for stepcode in stepcodes:
			stepdata = sourcedata['tasks_by_step'][stepcode]
			# Use project's task status config to decide what to show - not just
			# those statuses that are set on the tasks. Otherwise, the number
			# of rows will change whenever one switches betweent snapshots, which
			# makes the sourcedata harder to read
			status_config = config_tasks.get_statuses('Task', '',  '')
			statuscodes = [x.code for x in config_tasks.get_statuses('Task', 'elias',  stepcode)]
			statuscodes.extend(['NONE','WORK','DONE'])
			if stepcode == 'light':
				statuscodes.insert(-4, 'wish')

			statusdata = dict((status, statusdata)
			                  for status, statusdata in stepdata['tasks_by_status'].items())
			for st in statusdata.keys():
				if st not in statuscodes:# and st != 'wish':
					raise Exception('Unkown status: %s' % st)

				if self.options['use_current_shitcount']:
					total_frames = self._cachedData['total_frames']
				else:
					# wont work w display data just yet
					raise Exception("total_frames = sourcedata['total_frames']")

			for statuscode in statuscodes:
				# The `code` value is {step.weight}_{status.weight} - eg 12_02, 07_11
				# this is just a cheap hack to ensure correct sorting, since Qshot is
				# stupid and always defaults to sorting by the code value
				code_sort_hack = tsconfig._getShotRowCode(statuscode, stepcode, statusWeights, step_config),

				status_entry = statusdata.get(statuscode)
				if not status_entry:
					flattened.append(
					    self._placeholder_row(code_sort_hack, stepcode, statuscode))
				else:
					status_entry = status_entry.copy()
					#status_entry['_step'] = stepcode
					#status_entry['_status'] = statuscode
					percent_frames = 100 * status_entry['status_frames'] / total_frames
					status_entry.update({
					    'status_percent_frames': percent_frames,
					    '_sortcolumn': code_sort_hack,
					})

					if '_STATUS' not in status_entry:
						# I think this is stripped away in pickled snapshots
						status_entry['_STEP'] = stepcode
						status_entry['_STATUS'] = statuscode

					row_data = {
						# The `code` value is {step.weight}_{status.weight} - eg 12_02, 07_11
						# this is just a cheap hack to ensure correct sorting, since Qshot is
						# stupid and always defaults to sorting by the code value
						'_sortcolumn':     code_sort_hack,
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
					for week in (7,8):
						week_entry = status_entry.get('_snapshot_week%i' % week)
						if week_entry:
							week_percent = 100 * week_entry['status_frames'] / total_frames
							row_data['week_%i' % week] = tsconfig._float_to_int(week_percent)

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

	def get_display_data(self, flatdata):
		displayrows = []
		for i, row in enumerate(flatdata):
			row_data = {
	            # The `code` value is {step.weight}_{status.weight} - eg 12_02, 07_11
	            # this is just a cheap hack to ensure correct sorting, since Qshot is
	            # stupid and always defaults to sorting by the code value
	            'id':             i,
	            'code':           row['_sortcolumn'],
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

			for week in (7,8):
				week_entry = row.get('_snapshot_week%i' % week)
				if week_entry:
					#week_percent = 100 * week_entry['status_frames_percent'] / total_frames
					row_data['week_%i' % week] = tsconfig._float_to_int(week_entry['status_frames_percent'])
				else:
					row_data['week_%i' % week] = None
			displayrows.append(row_data)
		return displayrows



	def _insert_snapshot_data(self, currentdata, weeks=None):
		"""Insert `percent_frames` numbers for previous weeks for which snapshots have been saved"""
		total_frames = self._cachedData['total_frames']
		weeks = sorted(tsconfig.DATABASE_SNAPSHOTS.keys())
		weeks.reverse()
		for weeknum in (8,7):
			snapshot_filename = tsconfig.DATABASE_SNAPSHOTS[weeknum].split(' ')[-1]
			snapshot = self.get_data(snapshot_filename, flatten=False)
			for step, stepdata in snapshot['tasks_by_step'].items():
				for status, snapshot_statusdata in stepdata['tasks_by_status'].items():
					current_status_entry = currentdata['tasks_by_step'][step]['tasks_by_status'].get(status)
					if current_status_entry:
						current_status_entry['_snapshot_week%i' % weeknum] = snapshot_statusdata
						week_percent = 100 * snapshot_statusdata['status_frames'] / total_frames
						snapshot_statusdata['status_frames_percent'] = week_percent

	def _placeholder_row(self, code_sort_hack, stepcode, statuscode):
			row_data = {'_sortcolumn': code_sort_hack,
			            '_STATUS': statuscode,
			            '_STEP': stepcode,
			            '_PLACEHOLDER': True,
			            'entities': [],
			            'entity_type': self._entity_type}
			return row_data


if __name__=='__main__':
	app = StatusApp()
	app.exec_()