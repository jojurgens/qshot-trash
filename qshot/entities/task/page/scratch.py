import datetime as dt
import os
import qshot.icons2 as qicons2
##import qshot.icons2 as qicons
##
##def set_date(self):
##	reloax(timedate)
##	data = self._rowSourceData.get(self._columnConfig.code)
##	self.value = data and data or ''
##	self.value_sort = self.value
##	if self.value:
##		self.value_display = '%s\n%s' %\
##		    (self.value.strftime('%B %d'), timedate.pretty_day(self.value))
##		if self.value == dt.date.today():
##			self.pixmap = qicons.icons.calendar12.getQPixmap()
##		elif self.value < dt.date.today():
##			self.pixmap = qicons.arrow.thin_left_8.getQPixmap()
##		else:
##			self.pixmap = qicons.arrow.thin_right_8.getQPixmap()
##
##	else:
##		self.value_display = ''
##
##	return self.value_display
##

from random import randint
import qshot
from qshot.qt import QtGui, Qt, QtCore
import qshot.config as CONFIG
import qshot.configg.gui as CONFIG2
import qshot.qgrid.config as QGRID_CONFIG2
COLORS = QGRID_CONFIG2.colors
from qshot.entities.task.page.task_cell import pretty_date
import qshot.lib.timedate as timedate
THIS_WEEK = timedate.get_days_in_week()
NEXT_WEEK = timedate.get_days_in_week(offset=1)

DURATION_STR = True
DONT_CREATE_IF_NO_TASK = False

"""
asset actions refactor

def _show_error(parent, text):
	QtGui.QMessageBox.critical(parent, 'Error', text, QtGui.QMessageBox.Ok)

from qshot import Path
def create_shitbang(parent, rows, create_rootdir=False):
	import qshot.projectpaths.assetpath as assetpath
	if CONFIG.IS_DEV:
		reload(assetpath)
	assetdirs = []
	if len(rows)>1:
		_show_error(parent, 'Please only select only one row')
		return

	asset = rows[0].sourcedata

	if asset['entity_type']=='Task':
		from qshot.sql.model import Asset
		asset = Asset.find_one(Asset.id==asset['asset_id'])
		asset = asset.extract()
		task = rows[0].sourcedata
		step = task['step']
	else:
		task = rows[0].celldata.value
		step = rows[0].columnConfig.step

	valid = create_shitbang_validate(parent, asset, step, task, rows[0].treeItemx)
	if not valid:
		return

	for row in rows:
		assetdirs.append(assetpath.assetdir(asset['project_id'], asset['id'], step))
# dont create sculpt folder
##		if task['step']=='model':
##			folderpath = assetpath.assetdir(task['projectname'], asset['id'], 'sculpt')
##			assetdirs.append(assetpath.assetdir(task['projectname'], asset['id'], 'sculpt'))
	files_create = []
	files_exist = []
	files_create = []
	files_exist = []
	for ass in assetdirs:
		all_files_dirs = ass.default_files() + ass.default_dirs()
		for f in all_files_dirs:
			if f.exists():
				files_exist.append(f)
			else:
				files_create.append(f)


	# --------------------------------------------------------------------------
	# Error warning, return
	if not files_create and not files_exist:
		_show_error(parent, 'Couldn\'t figure out what needs to be created. Please complain to Jo')
		return

	# All files exist, return
	if not files_create:
		message = 'All default files already exist. Nothing to do here.'
		if parent:
			QtGui.QMessageBox.warning(parent, 'Warning', message, QtGui.QMessageBox.Ok)
		else:
			raise Exception(message)
		return

	message = ''
	if task:
		if task['status'] in ('',None,'wtg'):
			message += ('<font color=yellow>The selected task has not started yet. '
				       'Please double check that you\'ve selected the '
				       'right asset and step.</font><br><br>')
		elif task['status'] == ('omt'):
			message += ('<font color=yellow>The selected task is set to Omit. '
				       'Please double check that you\'ve selected the '
				       'right asset and step.</font><br><br>')

	space = 6
	message += 'The following files and/or folders will be created:<br><br><font color="white">'+(' '*space)
	message += ('<br>'+' '*space).join(sorted(files_create))

	if parent:
		reply = QtGui.QMessageBox.question(parent,
                        'Create Files & Folders', message+'<br><br></font>Do you wanna party?',
	                    QtGui.QMessageBox.No | QtGui.QMessageBox.Yes,
                        QtGui.QMessageBox.Yes)
	# --------------------------------------------------------------------------

	#reply = QtGui.QMessageBox.Yes
	if not parent or reply == QtGui.QMessageBox.Yes:
##		shortest = min(files_create, key=len)
##		if '.ma' in shortest or '.mb' in shortest or 'xgen'shortest.isfile():
##			shortest = shortest.parent
		#if '.ma' in shortest or '.mb' in shortest or '.xgen' in shortest or '.py' in shortsshortest.isfile():

		create_shitbang_folders(assetdirs[0], files_create)

		# Hacky: pretend stuff was selected in order to refresh subtabs,
		# in case FileBrowser is showing
		if parent:
			parent._emit_AFTER_selectionChanged()

def create_shitbang_folders(rootdir, files_create, force_svn_add=False):
	svn_add = []
	for entry in files_create:
		print entry.create()
		#if row.sourcedata['step'] != 'design':
		if force_svn_add \
		   or entry.split('.')[-1] in ('ma','mb', 'xgen','yaml', 'py'):
			svn_add.append(entry)

	if svn_add:
		if 'XX' in __file__:
			import qsvn.svn as qsvn
			client = qsvn.Client()
			client.add_commit(svn_add, 'qShot')
			client.commit(svn_add, 'qShot')
			Path(str(shortest)).startfile()
		else:
			import qshot.programs.subversion as qsvn
			svnpath = Path(qsvn.__file__).parent / 'svn.py'
			#svn = qshot.rootdir +  r"/packages/qsvn/svn.py"
			cmd = 'start "" "%s"\n' % rootdir
			cmd += '%s "Qshot add" %s' % (Path(qsvn.__file__).parent / 'svn.py', ' '.join(svn_add))

			clipboard = QtGui.QApplication.clipboard()
			clipboard.setText(cmd)

			bat = Path().tempfile(suffix='.bat').write(cmd)
			print bat
			print cmd
			bat.startfile()
	else:
		rootdir.startfile()


def create_shitbang_validate(parent, asset, step, task, item):

	if not task and DONT_CREATE_IF_NO_TASK:
		_show_error(parent, "Some of the selected assets don't have tasks "
		            "on the selected step. Can't continue.")
		return False

	if not asset['type']:
		if not asset['path_root']:
			_show_error(parent, ("Asset type has not been set. "
			                     "Can't figure out path to asset folder."))
			return False
	elif 'subasset' in asset['type'].lower():
		_show_error(parent, "The selected assets is a SubAssets. "
		     "These do not have their own files; they are simply part of the "
		     "main asset. Please only select real assets")

		return False

	if asset['path_root']:
		illegal = [x for x in asset['path_root']\
		           if x in ('<','>','"','|','?','*')]
		if illegal:
			item.cell('path_root').highlightCell(parent.model(), (200,1,1), 4000)
			_show_error(parent, "The Root Folder that has been defined in qShot for\n"
			           "this  asset contains one of the following illegal characters:\n"
			           "< > : \" | ? *\n\n"
			           "Please correct the Root Folder path, then try again.")
			return False

	#step = task['step']
	if step == 'setdress':
		_show_error(parent, "The SetDress step has not been implemented. Can't continue.")
		return False

	if step == 'proxy':
		_show_error(parent, "The Proxy step is simply the first "
		            "part of the model workflow, so there are no separate proxy files. "
		            "Create files on the Model step if they don't exist. "
		            "Please deselect all Proxy tasks before continuing")
		return False

	if step == 'sim':
		_show_error(parent, "The Sim step does not have it's own files and folders. "
		           "Create files on the Rig step if they don't exist. "
		           "Please deselect all Sim tasks before continuing")
		return False

	if step == 'setdress':
		_show_error(parent, "The SetDress step has not been implemented. "
		           "Please deselect all SetDress tasks before continuing")
		return False

	return True

"""
def is_this_week(date):
	if not date:
		return False
	try:
		return date >= THIS_WEEK[0] and date <= THIS_WEEK[1]
	except:
		# TASK DATETIME SCHEMA
		return (date >= dt.datetime.combine(THIS_WEEK[0], dt.datetime.min.time())\
		       and date <= dt.datetime.combine(THIS_WEEK[1], dt.datetime.min.time()))
"""
hege says ALWAYS SHOW

Always show task dates (hege request)
def show_dates(status, start_date, due_date):
	'''Returns True task is in progress OR given start and/or due dates are
	no later than the week after the current one.'''
	if status in ('ip','rev','apr'):
		return True
	elif status=='fin':
		return False
	else:
		if (start_date, due_date) == (None, None):
			return False
		elif start_date is None:
			return due_date <= NEXT_WEEK[1]
		elif due_date is None:
			start_date <= NEXT_WEEK[1]
		else:
			return start_date <= NEXT_WEEK[1] or due_date <= NEXT_WEEK[1]
"""
# hege says ALWAYS SHOW
def show_dates(status, start_date, due_date):
	if status in (None, '', 'ip','rev','apr'):
		return 1
	elif status in 'fin':
		return 0
	else:
		if (start_date, due_date) == (None, None):
			return 0
		return 1




if 1:
	PAINT_DATES = False
	PAINT_DAYS_REMAINING = True

	def paint(self, painter, option, index, task_display_options):
		data = index.internalPointer().itemData[index.column()]
		r = option.rect
		task = data.value
		entity_type = data._rowSourceData['entity_type']

		if not task:
			self.paintEmptyCell(painter, option, index)
			if CONFIG.IS_DEV or os.getenv('USER', os.getenv('USERNAME')) in ('jo','joju','georg'):
				painter.setPen(QtGui.QColor(32,95,66).toRgb())
				painter.drawText(r.x() + 5,
					                 r.y() + 2,
					                 r.width() - 30,
					                 r.height() - 2,
					                 Qt.AlignLeft | Qt.AlignTop,
					                 'None')
			return

		if data['isGroupingRow']:
			return self.paintGroupRow(painter, option, index, data)

		self.paintBackground(painter, option, index)

		if CONFIG.IS_DEV:
			has_data = False
			for k in ('duration_str', 'start_date', 'due_date',
			          'usernames', 'status', 'worked'):
				if task[k]:
					has_data = True
					break

			if not has_data:
				painter.setPen(QtGui.QColor(122,122,1).toRgb())
				painter.drawText(r.x() + 5,
					                 r.y() + 2,
					                 r.width() - 30,
					                 r.height() - 2,
					                 Qt.AlignLeft | Qt.AlignTop,
					                 str(data['value']['id']))
				return


		#painter.save()
		due = task.get('due_date')
		status = task.get('status')

		if PAINT_DATES or entity_type=='Asset':
			if DURATION_STR:
				duration = task.get('duration_str')
			else:
				duration = task.get('duration')

			if not task_display_options['show_time_range']:
				show_time_range = True
			else:
				show_time_range = show_dates(status, task.get('start_date'), due)


		if not task_display_options['show_all_tasks']:
			if not show_time_range and status == 'wtg':
				if not (task_display_options['show_assigned_waiting']\
					    and data['value']['usernames'])\
				   or (not task_display_options['show_unassigned_waiting']\
					   and not data['value']['usernames']):
					self.drawGrid(painter, option, index)
					return
			elif not show_time_range and status == 'omt':
				if not (task_display_options['show_assigned_omit']\
					    and data['value']['usernames'])\
				   or (not task_display_options['show_unassigned_omit']\
					   and not data['value']['usernames']):
					self.drawGrid(painter, option, index)
					return

		if data.get('pixmap'):
			if r.width() > 30:
				painter.drawPixmap((option.rect.left() + 2),
					               option.rect.y()+2, data['pixmap'])
			else:
				# draw icon centered
				painter.drawPixmap((option.rect.left() + 6),
					               option.rect.y()+2, data['pixmap'])

		fontColor = QtGui.QColor(*COLORS['text'][1])
		painter.setPen(fontColor.toRgb())

		name_offset = 18
		notes_new_line = 1230
		bold = False
		grey = QtGui.QColor(120,120,120)

		GREY = {
			'default': (166,166,166),
			'blue': (99,99,99),
			'blueSelected':  (155,155,155),
		}

		if data._rowSourceData['projectname'] == 'solan2':
			GREY = {
			    'default': (188,188,188),
			    'blue': (200,200,200),
			    'blueSelected': (200,200,200)
			}

		scheme = 'default'
##		if CONFIG2.PRETTY_BLUE:
##			scheme = 'blue'
##			if (option.state & QtGui.QStyle.State_Selected):
##				scheme = 'blueSelected'

		if data.highlighted:
			grey = QtGui.QColor(66,66,66)

		if r.width() > 30:
			if status in ('fin','omt'):
				fontColor = QtGui.QColor(*GREY[scheme])
				#if data._rowSourceData['projectname'] == 'solan2'
				painter.setPen(fontColor.toRgb())
			else:
				GREY_WTG = False
				try:
					if status in ('wtg','rdy', '', None) and due != THIS_WEEK[1]:
						fontColor = QtGui.QColor(*GREY[scheme])
						GREY_WTG = True
				except:
					# TASK DATETIME SCHEMA
					if due and status =='wtg' \
				       and due >= dt.datetime.combine(THIS_WEEK[1], dt.datetime.min.time()):
						fontColor = QtGui.QColor(*GREY[scheme])
						GREY_WTG = True

				if not GREY_WTG:
					font = QtGui.QFont()
					font.setBold(True)
					painter.setFont(font)
					bold = True
					fontColor = QtGui.QColor(*COLORS['text'][1])
				painter.setPen(fontColor.toRgb())

			has_notes = True if task['note_count'] else False
			if data['value']['step'] == 'shoot'\
				 and data['value']['usernames']\
			     and r.height() > 30:
				splat = data['value']['usernames'].split(', ')
				painter.drawText(r.x() + name_offset,
				                 r.y() + 2,
				                 r.width() - [2,30][has_notes],
				                 r.y() + 20,
				                 Qt.AlignLeft | Qt.AlignTop,
				                 splat[0])
				if len(splat)>1:
					painter.drawText(r.x() + name_offset,
				                 r.y() + 22,
				                 r.width() - 2,
				                 r.y() + 40,
				                 Qt.AlignLeft | Qt.AlignTop,
				                 splat[1])
			elif r.height() < notes_new_line and has_notes:
				painter.drawText(r.x() + name_offset,
				                 r.y() + 2,
				                 r.width() - 30,
				                 r.height() - 2,
				                 Qt.AlignLeft | Qt.AlignTop,
				                 data['value']['usernames'])
			else:
				painter.drawText(r.x() + name_offset,
				                 r.y() + 2,
				                 r.width() - 6,
				                 r.height() - 2,
				                 Qt.AlignLeft | Qt.AlignTop,
				                 data['value']['usernames'])

		if bold: # restore none-bold font
			font = QtGui.QFont()
			painter.setFont(font)

		# draw the date
		#if (due or duration) and status not in ('fin','omt'):
		if (PAINT_DATES or entity_type=='Asset')\
		   and task.get('step') == 'block' \
				        and task['projectname']=='knutsen'\
				        and status not in ('wtg','omt','fin',''):
			if r.width() > 30 and show_time_range or not task_display_options['show_time_range']:
				_paint_dates(self, painter, option, index, r,
				             task.get('step'), duration, status, due, data)
		elif PAINT_DAYS_REMAINING:
			_paint_days_remaining(self, painter, option, task, r)

		#painter.restore()
		self.drawGrid(painter, option, index)
		#return True

		if task['note_count']:
			#count = randint(1,10)
			#fontColor = QtGui.QColor('grey')
			#painter.setPen(fontColor.toRgb())
			if task['note_count']['open']:
				if task['note_count']['open_todo']:
					note_icon = qicons2.qshot.note_yellow_10.getQPixmap()
				else:
					note_icon = qicons2.qshot.note_10.getQPixmap()


				if r.height() < notes_new_line:
					painter.drawPixmap((r.x()+option.rect.width() - 9),
						               option.rect.y()+3, note_icon)

	##
	##				painter.drawText(r.x(),
	##					             r.y() + 2,
	##					             r.width() - 1,
	##					             r.height() - 2,
	##					             Qt.AlignRight | Qt.AlignTop,
	##					             str(task['note_count']))
				else:
					painter.drawPixmap((r.x()+5),
						               option.rect.y()+23, note_icon)
					painter.drawText(r.x()+name_offset,
						             r.y() + 20,
						             r.width() - 1,
						             r.height() - 2,
						             Qt.AlignLeft | Qt.AlignTop,
						             '2/'+str(task['note_count'])+' notes')


def _paint_days_remaining(self, painter, option, task, r):
	if task['worked'] and task['duration']:
		value = task['duration'] - task['worked']
		what = 'left'
	elif task['duration']:
		value = task['duration']
		what = 'assigned'
	elif task['worked']:
		value = task['worked']
		what = 'worked'
	else:
		return
	value = round(value, 1)

	fontColor = QtGui.QColor(150,150,150)
	painter.setPen(fontColor.toRgb())

	painter.drawText(r.x()+4, r.y() + 18, r.width() - 1, r.height() - 2,
                 Qt.AlignLeft | Qt.AlignTop, '%sd %s' % (value, what))


def _paint_dates(self, painter, option, index, r, step, duration, status, due, data=None):
	#text = ''
##	if not DURATION_STR:
##		if duration:
##			if duration < 1:
##				duration = '%ih' % (duration * 8.0)
##			else:
##				duration = str(round(duration, 1)) + 'd'
##				if duration.endswith('.0d'):
##					duration = str(int(duration))+'d'
##		else:
##			duration = ''
##			##			if '.' in duration:
##			##				duration = str(round(duration,

	datestr, icon = pretty_date(due, '%b %d')
	if due:
		date, date_pretty = datestr.split('\n')
	else:
		date, date_pretty = '', ''

##	if DURATION_STR:
##		if duration:
##			#text = '%sd' % round(data.value['duration'], 1)
##			if date:
##				date = '%s - %s' % (date, duration)
##			else:
##				date = '%s' % duration
##
##	else:
##		if duration:
##			#text = '%sd' % round(data.value['duration'], 1)
##			if date:
##				date = '%s - %s' % (duration, date)
##			else:
##				date = '%s' % duration

	#else:
	#	text = ''

	#date = text + ' - ' + date
	line_height = 18

	date_color = None
	DUE_BEFORE = {
	    'default': (255,76,76),
	    'blue': (255,76,76),
	    'blueSelected': (255,111,111),
	}
	DUE_NOW = {
	    'default': (249,227,107),
	    'blue': (249,227,107),
	    'blueSelected': (255,255,1)
	}

	scheme = 'default'
	DATE_RED = (255,76,76)
	if CONFIG2.PRETTY_BLUE:
		scheme = 'blue'
		if (option.state & QtGui.QStyle.State_Selected):
			scheme = 'blueSelected'

	if due and status not in ('omt','fin','cmpt'):
		try:
			if due < THIS_WEEK[0]:
				# due before this week
				date_color = DUE_BEFORE[scheme]
			elif is_this_week(due):
				date_color = DUE_NOW[scheme]
		except:
			# TASK DATETIME SCHEMA
			if due < dt.datetime.combine(THIS_WEEK[0], dt.datetime.min.time()):
				# due before this week
				date_color = DUE_BEFORE[scheme]
			elif is_this_week(due):
				date_color = DUE_NOW[scheme]
	elif due:
		date_color

	if not date_color or step=='breakdown':
		if status in ('',None,'wtg'):
			date_color = (100,100,100)
		else:
			date_color = (160,160,160)


##			if due < dt.date.today()\
##			   and data.value['status'] not in ('',None,'omt','fin','cmpt','wtg'):
##				fontColor = QtGui.QColor(255,76,76)
##				painter.setPen(fontColor.toRgb())
##			else:
	fontColor = QtGui.QColor(*date_color)
	painter.setPen(fontColor.toRgb())

##			painter.drawPixmap((r.x()+5),
##				               option.rect.y()+line_height+2, icon.getQPixmap())

	painter.drawText(r.x()+2, r.y() + line_height, r.width() - 1, r.height() - 2,
                     Qt.AlignLeft | Qt.AlignTop, date)
	painter.drawText(r.x()+2, r.y() + (line_height*2), r.width() - 1, r.height() - 2,
                     Qt.AlignLeft | Qt.AlignTop, date_pretty)
	#sourcedata = data.sourceData

##	if data.value['link_type'] == 'Sequence':
##		painter.drawText(r.x()+40, r.y() + line_height, r.width() - 1, r.height() - 2,
##			             Qt.AlignLeft | Qt.AlignTop, data.value['_metadata'])


##def paintTooltip(self, option, index, task):
##	try:
##		r = option.widget.rect
##		pos = option.widget.mapToGlobal(QtCore.QPoint(r.x(), r.y()))
##		QtGui.QToolTip.showText(pos, task, self.parent())
##	except Exception as err:
##		prinxt err

##def set_breakdown_date(rows):
##	import datetime.datetime as dt
##	self.signal_set_task_multiple_values.emit(values)

import qshot.ui.icons.qrc

def task_summary_tooltip(self, task):
	if 'metadata' not in task:
		if task['_metadata']:
			task['metadata'] = eval(task['_metadata']) # security risk, woohoo
		else:
			task['metadata'] = None

	data = task.copy()

	if data['start_date']:
		datestr, icon = pretty_date(data['start_date'], '%b %d')
		datestr = datestr.replace('\n', '<br>')
		data['start_date_pretty'] = datestr
	else:
		data['start_date_pretty'] = ''

	if data['due_date']:
		datestr, icon = pretty_date(data['due_date'], '%b %d')
		datestr = datestr.replace('\n', '<br>')
		data['due_date_pretty'] = datestr

	else:
		data['due_date_pretty'] = ''

	data['duration_str'] = data['duration_str'] or ''

	import qshot.qgrid.delegates_scratch as delegates_scratch
	data.update(delegates_scratch.TAGS)

	from qshot.config_tasks import STATUSES
	data['status_icon'] = '<img src=":/status/%s">' % data['status']
	data['status_name'] = STATUSES.get(data['status']).name
	#data['updated_by_str'] = data['updated_by_str'].capitalize()

	if data['projectname'] == 'solan2':
		html = u'''
        <table border="0">
                <tr>{tdr}{f}Status: {/f}</td><td> {status_icon} {status_name} </td></tr></table>
		'''
	elif data['projectname'] == 'knutsen':
		if data['step'] in ('anim', 'light','comp'):
		    html = _happy_knutsen_tooltip(task, data, delegates_scratch)
		else:
		    html = u"""
	        <table border="0">
	                <tr>{tdr}{f}Status: {/f}</td><td> {status_icon} {status_name} </td></tr>
	                <!-- xxx -->
	                <tr>{tdr}{f}Artist: {/f}</td><td> {usernames}</td></tr>
			</table>"""
 	else:
		# standard tooltip
		html = u'''
	        <table border="0">
	                <tr>{tdr}{f}Status: {/f}</td><td> {status_icon} {status_name} </td></tr>
	                <!-- xxx -->
	                <tr>{tdr}{f}Artist: {/f}</td><td> {usernames}</td></tr>
	                <tr>{tdr}{f}Start Date: {/f}</td><td> {start_date_pretty}</td></tr>
	                <tr>{tdr}{f}Due Date: {/f}</td><td> {due_date_pretty}</td></tr>
	                <tr>{tdr}{f}Duration: {/f}</td><td> {duration} days{/td}</tr>
	                <tr>{tdr}{f}Bid Days: {/f}</td><td> {bid_days}</td></tr>
	        </table>
	    '''


	#  <tr>{tdr}{f}Last Update: {/f}</td><td> {updated_by_str} / {updated_at}</td></tr>
	#from qshot.lib.helpers import str_plural
##	if CONFIG.IS_DEV:
##		html = html.split('</table>')
##		html = html[0] + ('<tr>{tdr}{f}Id: {/f}</td><td> {id}</td></tr></table>'
##		                  '<tr>{tdr}{f}Code: {/f}</td><td> {code}</td></tr></table>')

	status_rows = []
	if data.get('sequence_id') is not None:
		html = html.replace('Status', 'Lowest Status')#.replace('Due Date', 'First Due Date')
		if isinstance(data['_metadata'], basestring):
			data['_metadata'] = task['_metadata'] = eval(task['_metadata'])
		if isinstance(data['_metadata'], list):# and len(data['_metadata'])>1:
			for status, shot_count, frames, percent in data['_metadata']:
				status_name = STATUSES.get(status).name
				status_icon = '<img src=":/status/%s">' % status
				shotsss = 'shot' + ('s' if shot_count>1 else '')
				percent = int(percent)
				#percent = frames /


				status_rows.append(('<tr><td align=right><b>{status_name}</b> {status_icon}'
				                    '</td><td> - {percent}% ({shot_count} {shotsss})</td></tr>').format(**locals()))

				#status_rows.append(('<tr><td align=right>{status_icon} {status_name}:'
				#                    '</td><td>{count}</td></tr>').format(**locals()))
##				status_rows.append(('<tr><td align=right>{status_icon}'
##				                    '</td><td>{count}</td></tr>').format(**locals()))
	#if status_rows:
		statuses = '<table>'+' '.join(status_rows)+'</table><hr>'
		html = statuses + '<table border="0">' + html.split('-->')[1]

	self.tooltip = html.format(**data)
	return self.tooltip

def _happy_knutsen_tooltip(task, data, delegates_scratch):
		html = """
		<table border="0">
				<tr>{tdr}{f}Status: {/f}</td><td> {status_icon} {status_name} </td></tr>
				<tr>{tdr}{f}Artist: {/f}</td><td> {usernames}</td></tr>
		"""

		def pretty_datex(text):
			date = dt.datetime.strptime(text, '%Y-%m-%d')
			return date.strftime('%b %d, %Y')

		if data['metadata']:
			entry = data['metadata'].copy()
			entry.update(delegates_scratch.TAGS)

			entry['worked']      = task['worked']
			entry['actual_days'] = len(entry['days'])
			entry['start']       = pretty_datex(entry['days'][0]['date'])
			entry['end']         = pretty_datex(entry['days'][-1]['date'])

			html += ("""
				<tr>{tdr}{f}Days:        {/f}</td><td> {worked}      </td></tr>
				<tr>{tdr}{f}Actual Days: {/f}</td><td> {actual_days} {/td}</tr>
				<tr>{tdr}{f}From:        {/f}</td><td> {start}       </td></tr>
				<tr>{tdr}{f}To:          {/f}</td><td> {end}         </td></tr>
				""".format(**entry))

			if len(data['metadata']['summary'])>1:
				html += '<tr>{tdr}{f}All Artists:{/f}</td><td>'
				for entry in data['metadata']['summary']:
					html += '{user} ({days} days)<br>'.format(**entry)
			html += '</table>'
		return html
##				html += '</table>'
##				for entry in data['metadata']['summary']:
##					entry = entry.copy()
##					entry.update(delegates_scratch.TAGS)
##					html += ("""
##						<h3 style="text-align: center;">{user}:</h3>
##						<table>
##						 <tr>{tdr}{f}Days:        {/f}</td><td> {days}        </td></tr>
##						 <tr>{tdr}{f}Actual Days: {/f}</td><td> {actual_days} {/td}</tr>
##						 <tr>{tdr}{f}From:        {/f}</td><td> {start}       </td></tr>
##						 <tr>{tdr}{f}To:          {/f}</td><td> {end}         </td></tr>
##						 </table>""".format(**entry))


def add_BREAKDOWN_days_fucketi(self):
	# solan breakdown hack 986598
	from qshot.qt import QtGui
	import qshot.qt.qthelpers as qth

	self.parent_menu.addSeparator()
	active_users_subMenu = QtGui.QMenu(self.parent_menu)
	active_users_subMenu.setTitle('Breakdown Day')
	active_users_subMenu.setIcon(qicons2.view.calendar.getQIcon())
	self.parent_menu.addMenu(active_users_subMenu)

	for i in range(1,40):
		qth.makeAction(active_users_subMenu,
	                   'Day %i' % i,
	                   lambda x, d=i: self.emit_signal('artist', 'Day %i'%d))


def _build_datewidget(self):
	from qshot.entities.task.page.task_menu import Ui_Form

	def on_set_date(x):
		self.close()
		self.emit_signal(None, None, x)
	submenu = QtGui.QMenu(self)
	submenu.setTitle("Dates")
	submenu.setIcon(qicons2.view.calendar.getQIcon())
	self.addMenu(submenu)

	if self.data['entity_type']=='Task':
		self.form = Ui_Form(submenu, **self.data)
	elif self.columnConfig.step=='breakdown':
		import qshot.entities.task.page.task_menu as task_menu
		reload(task_menu)

		try:
			kwargs = dict((str(k), v) for k,v in self.data.items())
			self.form = task_menu.Ui_Form__SOLAN_BREAKDOWN(submenu, **kwargs)
		except:
			print 'Failed to build breakdown date widget'
	else:
		#start_date, due_date = None, None

		if len(self.selected)==1:
			step = self.columnConfig.step
			tasks = [t for t in self.data['tasks'] if t['step']==step]
			if tasks:
				#	start_date, due_date = tasks[0]['start_date'], tasks[0]['due_date'],
				data = dict((str(k),v) for k, v in tasks[0].items())
				self.form = Ui_Form(submenu, **data)
			else:
				self.form = Ui_Form(submenu)
				submenu.setDisabled(True)
		else:
			self.form = Ui_Form(submenu)
		# todo: assert that tasks exist, dim if not

	if self.first.sourcedata['projectname'] == 'solan2':
		self.form.startDateLabel.hide()
		self.form.f_start_date.hide()
		self.form.deadlineLabel.setText('Shoot Date')
		self.form.f_due_date.setDisplayFormat(QtGui.QApplication.translate("Form", "MMM d, yyyy", None, QtGui.QApplication.UnicodeUTF8))


	self.form.signal_set_task_multiple_values.connect(on_set_date)
	#self.form.signal_set_task_multiple_values.connect(lambda x: self.close())

	wac=QtGui.QWidgetAction(submenu)
	wac.setDefaultWidget(self.form)
	submenu.addAction(wac)
	self.parent_menu.addSeparator()