
"""This contains various methods that are used by entity_page.py. We put
them here, so we can just reload this module instead of having to restart
Qshot all the time."""

import sys, os, time, datetime
import imp
from copy import deepcopy
_now = datetime.datetime.now
import socket

from qshot.qt import QtCore, QtGui#, QtWebKit
Qt, pyqtSignal = QtCore.Qt, QtCore.pyqtSignal

from qshot.gui.splashscreen import SPLASH

import qshot

import qshot.config_tasks

from qshot import _get_page_module

import qshot.lib.helpers as h

import qshot.qt.qthelpers as qth

from qshot.qt.color import Color2

import qshot.configg.gui as config2


import qshot.loggers as loggers
_LOGNAME = loggers.get_logname(__file__)




import qshot.gui.menus

import qshot.gui.toolbar3 as toolbar

import qshot.qt.widgets.stateful


LABELS = False


from qshot.lib.qpath import Path
import qshot.config as CONFIG
import qshot.configg.gui as CONFIG2
import qshot.icons2 as qicons


class EntityPage_mainWidget(QtGui.QWidget):
	# these are used for sure
	# connected to slots on main window by QshotWindow.setup_pages
	signal_go_to_project = pyqtSignal(object, bool)
if 1:
	def __toolbars():pass
	def __data():pass
	def __save(): pass
	def __controller():pass
	def __view_signals():pass


	def set_load_id(self): # anchor BeyondCompare diff
		selected = self.get_selected_entities()
		if not selected:
			self.LOAD_ID = str(time.time())
			return
		selected = selected[0]


	def _after_grid_selection_changed_DATA(self, view, rows,
	                                       thisSuckerIsCalledByDetailsTab=False):
		if hasattr(self, '_afterSelectionChanged_DATA'):
			# reroute calls to another method - this is just so we can set
			# breakpoints in one place
			self._afterSelectionChanged_DATA(view, rows,
			                                 thisSuckerIsCalledByDetailsTab)
			return
		if self.GUI.detailsTabActive():#
			if not thisSuckerIsCalledByDetailsTab:
				# 3i93jd QuickScrub
				import qshot.gui.pages.details_scratch as details_scratch
				details_scratch._after_grid_selection_changed(self, view, rows)
				return
		try:
			self.set_load_id()
		except Exception as err:
##			print 'Failed to set load_id', repr(err)
			self.LOAD_ID = None

		if self.GUI.sub_tabs is not None:
			if self.page_type=='PublishFile':
				#print 'HACK: self.loadManager.loadSubtabs(rows)'
				return
			self.loadManager.loadSubtabs(rows)

		if rows:
			if hasattr(rows[0], 'sourcedata'):
				sourcedata = rows[0].sourcedata
			else:
				sourcedata = rows[0]
		else:
			sourcedata = None

		# todo: register sidepanels same place as subtabs, so all loading is done automatically *implemented manually on CVonfigPage)
		if self.notePanel() and self.notePanel().width() > 10:
			# how to know is visible ASK FOR CURRENT TAB BITCH
			self.loadManager.loadNotes(sourcedata)

		self.loadManager.loadWhatever(sourcedata)

		if self.page_type == 'Cut':## and self.panels['cutInfo'].isVisible():
			self.loadManager.loadCutInfo(sourcedata)
		if self.panels['movieView'] and self.panels['movieView'].isVisible():
			self.loadManager.loadMoviePanel(sourcedata)


	def _on_received_drop(self, view, cell, dropped): # anchor
		"""Handle dropped thumbnail"""
		if self.page_type == 'Version'\
		   and hasattr(self, 'SUBTAB_PARENT_ENTITIES_HACK'):
			import qshot.entities.version.scan_folders4 as scan
			reload(scan)
			for thing in scan._VERSION_DROP_HACK_(self.SUBTAB_PARENT_ENTITIES_HACK[0],
			                                      dropped):
				self.GRID.reload('Version _on_received_drop')
			return

class DragonTab(QtGui.QWidget):
	def __init__(self, parent, addTabCallback):
		super(DragonTab, self).__init__(parent)
		lay = QtGui.QVBoxLayout(self)

		self.textEdit = QtGui.QPlainTextEdit(self)
		self.textEdit.setStyleSheet('font: 9pt "courier";')
		self.textEdit.setWordWrapMode(QtGui.QTextOption.NoWrap)

		lab = QtGui.QLabel('DragonFrame Paths Preview')
		lab.setStyleSheet('font-size:14px;font-weight:bold')
		lay.addWidget(lab)
		lay.addWidget(self.textEdit)
##		if addTabCallback:
##			butt = QtGui.QPushButton('Duplicate tab')
##			butt.clicked.connect(addTabCallback)
##			lay.addWidget(butt)

##	def parentPageSelectionChanged(self, view, rows):
##		#import qshot.gui.pages.entity_page_SCRATCH as bab
##		#reload(bab)
##		self.load(view, rows)

	def load(self, view, rows):
		if not self.isVisible():
			return
		#print page, widget, view, rows
		import qshot.programs.dragon.paths as drpaths
		import qshot.programs.dragon.cuts as drcuts

		shot = rows[0].sourcedata
		paths = drpaths.get_paths(**rows[0].sourcedata)
		text = []

		cuts = drcuts.get_cutlist(shot['projectname'],
	                              shot['seqname'])#, [x.sourcedata for x in rows])
		cuts = dict((x['shotname'],x) for x in cuts)
		cut = cuts[shot['code']]

		# cuts
		for k in sorted(cut.keys()):
			if k == 'calculations':
				continue
			v = cut[k]
			text.append(k.ljust(20)+str(v))
##		text.append('-'*100)
##		text.append('Calculations')

##		# calculations
##		for k in sorted(cut['calculations'].keys()):
##			v = cut['calculations'][k]
##			text.append('   '+k.ljust(20)+str(v))

		# paths
		text.append('-'*100)

		for k in sorted(paths.keys()):
			v = paths[k]
			text.append(k.ljust(20)+str(v))

		scr = self.textEdit.verticalScrollBar()
		scrollValue = scr.value()
		self.textEdit.setPlainText('\n'.join(text))
		scr.setValue(scrollValue)


@qshot.catch_errors
def addDragonframeTab(page, TAB):
	def addTab(*x):
		widget = DragonTab(TAB, addTab)
		TAB.addTab(widget,
			       qicons.apps.dragon_head16.QIcon, 'Dr Info')

		page.GRID.CONTROLLER.signal_afterSelectionChanged_DATA.connect(
			lambda view, rows: widget.load(view, rows))
		return widget
	addTab()


def addScreenplayTab(page, TAB):
	def addTab(*x):
		widget = ScreenplayTab(TAB)
		TAB.addTab(widget,
			       qicons.filetypes.txt.QIcon, 'Screenplay')

		page.GRID.CONTROLLER.signal_afterSelectionChanged_DATA.connect(
			lambda view, rows: widget.load(view, rows))
		return widget
	addTab()


class ScreenplayTab(QtGui.QWidget):
	def __init__(self, parent, **kwargs):
		super(ScreenplayTab, self).__init__(parent)
		lay = QtGui.QVBoxLayout(self)
		self.setLayout(lay)
		self.textEdit = QtGui.QPlainTextEdit(self)
		lay.addWidget(self.textEdit)

##		self.textEdit.setStyleSheet('font: 8pt "courier";')
		self.textEdit.setWordWrapMode(QtGui.QTextOption.NoWrap)

	def load(self, view, rows):
		text = [x.sourcedata['screenplay'] for x in rows]
		self.textEdit.setPlainText('\n\n'.join(text))

class HistoryTab(QtGui.QWidget):
	def __init__(self, parent, addTabCallback):
		super(HistoryTab, self).__init__(parent)
		lay = QtGui.QVBoxLayout(self)
		from qshot.qt import QtWebKit
		self.textEdit = QtWebKit.QWebView(self)
		#self.textEdit.setAcceptRichText(True)
		#self.textEdit.setStyleSheet('font: 9pt "courier";')
		#self.textEdit.setWordWrapMode(QtGui.QTextOption.NoWrap)


		lab = QtGui.QLabel('History')
		lab.setStyleSheet('font-size:14px;font-weight:bold')
		lay.addWidget(lab)
		lay.addWidget(self.textEdit)
##		if addTabCallback:
##			butt = QtGui.QPushButton('Duplicate tab')
##			butt.clicked.connect(addTabCallback)
##			lay.addWidget(butt)

##	def parentPageSelectionChanged(self, view, rows):
##		#import qshot.gui.pages.entity_page_SCRATCH as bab
##		#reload(bab)
##		self.load(view, rows)

	def load(self, view, rows):
		if not self.isVisible():
			return
		#print page, widget, view, rows
		if not rows:
			self.clear()
			return
		import qshot.api.db as db
		shot_ids = [x.sourcedata['id'] for x in rows]
		query = (('SELECT _thumbnail, name, entity_code, text, created_by_str, created_at, data, shotname '
		         'FROM Activity WHERE shot_id IN (%s) ORDER BY created_at DESC')\
		         % ','.join(map(str, shot_ids)))
		result = db.execute(query)
		#{shotname} - <font color=#b7b7bb>{created_by_str}, {created_at} ({time_ago}):</font><br>

		entry_html_thumbnail = """
			{typethumb} <font color=#B3CFFF><b>{name}</b></font> {event_thumb}  <br>
			<table style="color:rgb(230,230,230); font-family:arial; font-size:11px">
			    <tr> <td valign=top>
			       {thumbnail}
			    </td><td>
			       <b>{shotname---entity_name}</b> - <font color=#b7b7bb>{created_by_str} - {prettyday}</font><br>
			       {text}
			    </td></tr></table>
			<br>"""
		entry_html = """
			{typethumb} <font color=#B3CFFF><b>{name}</b></font> {event_thumb}  <br>
			<b>{shotname---entity_name}</b> - <font color=#b7b7bb>{created_by_str} - {prettyday}</font><br>
			{text}
			<!--<hr style="background-color:grey">-->
			<br><br>"""

##		if 'qshot-dev' in __file__:
##			entry_html = entry_html.replace('<hr style="color:grey">',
##			                                ('<br><font color=grey>{created_at}/{id}</font><br><br>'))
##		if 'qshot-dev' in __file__:
##			entry_html = entry_html.replace('<hr style="color:grey">',
##			                                (''))
		html = []
		import cPickle
		from qshot import Path
		import datetime
		for x in result:
			if x['name'] == 'Created Version (shoot)':
				continue
			if 'Created Version' in x['name'] or 'Created Shot' in x['name']:
				thumbnail = ''
				if x['_thumbnail']:
					thumbnail = eval(x['_thumbnail'])
					x['thumbnail'] = '<img src="file:///%s">' % (thumbnail['thumbnail_path'] % 64)
				else:
					x['thumbnail'] = ''
##				else:
##					if x['name'] == 'Exported audio':
##						x['thumbnail'] = '<img src="file:///C:/qvisten_pipeline/qshot-dev/icons/activity/audio-file.png" width=35 height=35>'
##					elif x['name'] == 'Created Xsheet':
##						x['thumbnail'] = '<img src="file:///C:/qvisten_pipeline/qshot-dev/icons/activity/spreadsheet.png" width=35 height=35>'
##					elif x['name'] == 'Renamed Shot':
##						x['thumbnail'] = '<img src="file:///C:/qvisten_pipeline/qshot-dev/icons/activity/rename.png" width=35 height=35>'
##					elif x['name'].startswith('Created Take:'):
##						x['thumbnail'] = '<img src="file:///C:/qvisten_pipeline/qshot-dev/icons/activity/camera.png" width=35 height=35>'
##
##					else:
##						x['thumbnail'] = ''

			name = x['name'].lower()
			if 'shot' in name:
				x['typethumb'] = qicons.shotgun.Shot
			elif 'take' in name:
				x['typethumb'] = qicons.film.camera_negative
			elif 'xsheet' in name:
				x['typethumb'] = qicons.filetypes.csv
			elif 'audio' in name:
				x['typethumb'] = qicons.filetypes.wav
			elif 'version' in name:
				x['typethumb'] = qicons.shotgun.Version
			else:
				x['typethumb'] = ''
			if x['typethumb']:
				x['typethumb'] = '<img src="%s">' % x['typethumb']

##			if 'Created' in x['name'] and 'xsheet' not in name and 'audio' not in name:
##				x['event_thumb'] = '<img src="%s">' % qicons.icons.star.url
##			else:
			x['event_thumb'] = ''

			if x['entity_code']:
				x['shotname---entity_name'] = x['entity_code']
			else:
				x['shotname---entity_name'] = x['shotname']

			if x['text']:
				x['text'] = x['text'].replace('\n','<br>')
				if x['data']:
					x['data'] = cPickle.loads(x['data'])
					x['text'] = x['text'].format(**x['data'])
			else:
				x['text'] = ''

			#x['time_ago'] = time_ago(x['created_at'])
			x['datestr'] =x['created_at'].strftime
			x['prettyday'] = nice_day_lalala(x['created_at'])

			if 'Created Version' in x['name'] or 'Created Shot' in x['name']:
				html.append(entry_html_thumbnail.format(**x))
			else:
				html.append(entry_html.format(**x))

		header = '<body style="color:rgb(230,230,230); font-family:arial; font-size:12px">'
		self.textEdit.setHtml(header + '\n'.join(html))

	def clear(self):
		self.textEdit.setText('')

def nice_day_lalala(day):
	import datetime as dt
	from qshot.lib.helpers import time_ago
	def is_this_week(day):
		return day.isocalendar()[1] == dt.date.today().isocalendar()[1]
	def is_last_week(day):
		return day.isocalendar()[1] == dt.date.today().isocalendar()[1]-1

	date = '%i' % int(day.strftime('%d'))
	ago = time_ago(day)
	timeofday = day.strftime('%H:%M')

	if str(day).split(' ')[0] == str(dt.datetime.now()).split(' ')[0]: # ha ha cheap
		return 'Today, %s (%s)' % (timeofday, ago)

	if is_this_week(day):
		return day.strftime('%A - %H:%M')
	elif is_last_week(day):
		return day.strftime('%A last week')# - %H:%M
	else:
		return day.strftime('%B') + ' %s (%s)' % (date, time_ago(day)) # timeofday,

@qshot.catch_errors
def addHistoryTab(page, TAB):
	def addTab(*x):
		widget = HistoryTab(TAB, addTab)
		TAB.addTab(widget,
			       qicons.icons.history.QIcon, 'History')

		page.GRID.CONTROLLER.signal_afterSelectionChanged_DATA.connect(
		    lambda view, rows: widget.load(view, rows))
		return widget
	addTab()

##if CONFIG.ASSTOOL_TEST:
##	class AssToolTab(QtGui.QWidget):
##		def __init__(self, parent, addTabCallback):
##			super(AssToolTab, self).__init__(parent)
##			lay = QtGui.QVBoxLayout(self)
##
##			lab = QtGui.QLabel('Asset Commands')
##			lab.setStyleSheet('font-size:14px;font-weight:bold')
##			lay.addWidget(lab)
##
##			lay.addWidget(QtGui.QPushButton('Open Asset Folder'))
##			lay.addWidget(QtGui.QPushButton('Create Shitbang'))
##			lay.addWidget(QtGui.QPushButton('Fuck Yeah'))
##
##			if addTabCallback:
##				butt = QtGui.QPushButton('Duplicate tab')
##				butt.clicked.connect(addTabCallback)
##				lay.addWidget(butt)
##
##
##	def addAssToolTab(page, TAB):
##		def addTab(*x):
##			widget = AssToolTab(TAB, addTab)
##			TAB.addTab(widget,
##				       qicons.apps.dragon_head16.QIcon, 'Commands')
##
##			page.GRID.CONTROLLER.signal_afterSelectionChanged_DATA.connect(
##				lambda view, rows: widget.load(view, rows))
##			return widget
##		addTab()



if __name__=='__main__':
	from qshot.sql.model import Shot, Activity
	shots = Shot.find(Shot.projectname=='hakkebakke',
	                  Shot.seqname=='q001.0',
	                  joinedload = ['versions'])
	for shot in shots:
		for version in shot.versions:
			activity = 	Activity('Created Version %s/%s/%s' % (shot.projectname, version.code, version.id),
				        name = 'Created Version %s',
			            entity_name = version.code,
				        project_id = shot.project_id,
				        projectname = shot.projectname,
				        shotname = shot.code,
				        shot_id = shot.id,
				        version_name = version.code,
				        version_id = version.id,
				        text = '')
			activity.created_by_str = version.created_by_str
			activity.created_at = version.created_at
			activity.add_to_session()

		activity = 	Activity('Created Shot %s/%s/%s' % (shot.projectname, shot.code, shot.id),
                    name = 'Created Shot',
                    project_id = shot.project_id,
                    projectname = shot.projectname,
		            entity_name = shot.code,
                    shotname = shot.code,
                    shot_id = shot.id,
                    text = '')
		activity.created_by_str = shot.created_by_str
		activity.created_at = shot.created_at
		activity.add_to_session()
##		data = {
##		   'length': shot.cut_duration,
##		   'path':  'G:/hakkebakke/footage/q006.0/xsheet/q006.0_xsheet.dng'}
##
##		activity = 	Activity('Created Empty Xsheet',
##			                name = 'Created Empty Xsheet',
##			                project_id = shot.project_id,
##			                projectname = shot.projectname,
##			                shotname = shot.code,
##			                shot_id = shot.id,
##			                text = '{path}',
##			                data = data)
##		activity.add_to_session()
##
##
##
##		activity = 	Activity('Exported Audio',
##			                name = 'Exported Audio',
##			                project_id = shot.project_id,
##			                projectname = shot.projectname,
##			                shotname = shot.code,
##			                shot_id = shot.id,
##			                text = 'From: {source}<br>to {dest}',
##			                data = {
##		                        'source': 'G:/hakkebakke/editorial/sequences/q006.0/audio/q006.0_animatic1_v003_Vo.wav',
##		                        'dest':   'G:/hakkebakke/editorial/sequences/q006.0/audio/shots/%s_v003_[Vo|VoMu].wav' % shot.code})
##		activity.add_to_session()

	activity.commit()
