import os, sys
import datetime as dt
import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.config as CONFIG
import qshot.gui.pages.tabs as tabs
import qshot.gui.pages.entity_page as entity_page

import qshot.qgrid2.data as qgrid_data
import qshot.qgrid2.columns as qgrid_columns
import qube_columns

##
##class QubeFramePage(QtGui.QWidget):
##	def __init__(self, parent, MEGA, config_page, **swallow):
##		self.page_type = 'QubeFrames'
##		self.APP = MEGA
##		self.parentPageConfig = config_page
##		#super(QubeFramePage, self).__init__(parent=parent, MEGA=MEGA, config_page=config_page,
##		#                                    pageObjectName='QubeFrames', is_subtab=False,
##		#                                    page_type='QubeFrames')
##
##	def build(self):
##		self

class ColumnConfig(qgrid_columns.ColumnConfig2):#import qshot.qgrid2.grid_delegate as delegate

	def __init__(self, projectname=None, **swallow):
		_columns_config = [
		    ('id'                  , '\nOrder',        'int', False, True,  {}),
		    ('name'                , '',        'str', False, True,  {}),
		    ('state'               , '',        'str', False, True,  {}),
		    ('count'               , '\nImages',  'str', False, False, {}),
		    ('host'                , '',        'str', False, True,  {}),
		    ('host_category'       , 'Host\nCategory', 'str', False, True,  {}),
		    ('host_rank'           , 'Host\nRank', 'str', False, True,  {}),
		    #('timecumulative_min'  , 'Elapsed', 'int', False, True,  {}),
		    ('timetotal_min'           , 'RunTime\nMinutes',   'int', False, True,  {}),
		    ('timetotal'           , '\nTimetotal', 'int', False, True,  {}),
		    #('cpu_minutes'        , '', 'str', False, True,  {}),
		    ('timestart'           , '\nStarted', 'str', False, True,  {}),
		    ('timecomplete'        , '\nCompleted', 'str', False, True,  {}),
		    ('time_ago'            , 'Completed\nWhen', 'str', False, True,  {}),
		    #('type'               , '', 'str', False, True,  {}),
		    #('instance_id'        , '', 'int', False, False, {}),
		    #('output'             , '', 'str', False, True,  {}),
		    #('eta_remaining'      , '', 'str', False, False, {}),
		    ('last_update'         , '', 'str', False, False, {})
		]
		columns_width = {}
		self.columns = []
		columnconfig = []

		for entry in _columns_config:
			if isinstance(entry, (list,tuple)):
				if len(entry)==5:
					code, name, datatype, editable, config = entry
				else:
					code, name, datatype, editable, visible, config = entry
					config['hidden'] = not visible

				config = config or {}

				col = {
					'code':     code,
					'name':     code,
				    'cellDelegateClass': qube_columns.QubeDelegate,
				    #'cellClass': CutTextCell,
				    #'tooltip': cuts.HELP.get(code,''),
				    #'toolTip': cuts.HELP.get('code',''),
					#'grouping': code not in  no_grouping,
					'nicename': name,
					'datatype': datatype,
					'editable': editable,
					'hidden':   config.get('hidden', False),
					#'tooltip':  config.get('tooltip', tooltips.get(code, ''))
				}
				if config:
					col.update(config)
				#col['headerName'] = code

				if code in columns_width:
					col['width'] = columns_width[code]

				self.columns.append(col)
			else:
				if not isinstance(entry, qgrid_columns.Column):
					raise TypeError(str(entry))
				if entry.code in columns_width:
					entry.width = columns_width[entry.code]
				self.columns.append(entry)

		self.columns_by_name = dict([(c['name'], c) for c in self.columns])
		self._add_auditing_columns(private=True)


class Page(entity_page.EntityPage):
	page_type = 'QubeFrames'
	_refactor_page_constructor = True
	_config_overrides = {
	    'classes': {
	        #'GridContextMenuX': projectfile_menu.ViewContextMenu,
	        #'GridContextMenuX_module': projectfile_menu,
	        'columns': ColumnConfig
	        },
	    'config': {
	        'auto_load': True,
	        'has_toolbar': True,
	        'gridViews-2017': ['grid'],
	        'has_sidebar': False,
	        'has_subtabs': False,
	        'gridConfig': {
	            'thumbnailRatio': 1.77777777
	        }
	    }
	}
##	def __init__(self, parent, **kwargs):
##		super(Page, self).__init__(parent, **kwargs)

	def load(self, projectfile):
		raise Exception('sljksdksldlskldksldlk')

import qshot.lib.helpers as h
class QubeFramesTab(tabs.PagePanel):
	"""This is some crazy ugly code that is only for demo purposes"""
	def build(self):
		self.content = Page(self,
		                    project = self.parent_page_config['project'],
		                    objectName2018='QubeFrames',
		                    APPX = self.appx)
		self.content.build()

		import qshot.entities.computer.page.computer_load as computer_load
		self.hosts = computer_load.load(qube_only=True)
		self.hosts = dict((x['code'].lower(),x) for x in self.hosts)

	def loadPanel(self, parentPageData):
		import qshot.programs.qube.qube_db as qdb
		import qshot.programs.qube.qube_jobinfo3 as jobinf
		import qb
		if not parentPageData[0]['job_id']:
			self.clear()
			return
		jobs = qb.jobinfo(['agenda', 'subjobs'], {'id': int(parentPageData[0]['job_id'])})
		#jobinf.
		jobdata = jobinf.get_jobs(jobs)
		jobdata
		#agendas = [x['agenda'] for x ]
		for ag in jobdata[0]['agenda']:
			ag['entity_type'] = 'agenda'
			ag['id'] = '%04d' % ag['id']
			ag['state'] = ag['status']
			if ag['hostinfo']:
				ag['host_category'] = ag['hostinfo']['category']
				ag['host_rank'] = ag['hostinfo']['comprank']
			else:
				ag['host_category'] = ag['host_rank'] = ''

			if ag['timestart']:
				ag['timestart'] = ag['timestart'].strftime('%Y-%m-%d %H.%M')
			else:
				ag['timestart'] = ''

			if ag['timecomplete']:
				ag['time_ago']     = h.time_ago(ag['timecomplete'], show_hours_today=True)
				ag['timecomplete'] = ag['timecomplete'].strftime('%Y-%m-%d %H.%M')
			else:
				ag['timecomplete'], ag['time_ago'] = '', ''

			if ag['timetotal']:
				ag['timetotal_min'] = str(int(ag['timetotal'].seconds/60))+' '
				hours, remainder = divmod(ag['timetotal'].seconds, 3600)
				minutes, seconds = divmod(remainder, 60)
				if hours:
					ag['timetotal'] = '%s h, %s min ' % (hours, minutes)
				elif minutes:
					ag['timetotal'] = '%s min ' % minutes
				else:
					ag['timetotal'] = '%s sec ' % seconds
			else:
				ag['timetotal_min'] = ''

			for k, v in ag.items():
				if isinstance(v, (long,int, dt.datetime)):
					ag[k] = str(v)
				elif isinstance(v, float):
					ag[k] = str(round(v, 1))
				elif isinstance(v, (long,int)):
					ag[k] = str(v)

				if ag[k] == '0':
					ag[k] = ''

		self.content.pageGrid.LOADER.fillGrid(jobdata[0]['agenda'])


class ZabbixTab(QtGui.QWidget):
	def __init__(self, parent, *args, **kwargs):
		super(ZabbixTab, self).__init__(parent)
		self.mainLayout = QtGui.QVBoxLayout(self)
		self.setLayout(self.mainLayout)
		self.build()

	def build(self):
		from qshot.qt import QtWebKit
		self.content = QtWebKit.QWebView(self)
		self.content.setUrl(QtCore.QUrl('http://qmon/zabbix/host_screen.php?hostid=10494'))
		self.mainLayout.addWidget(self.content)

	def loadPanel(self, data):
		pass

	def clearTabs(self):
		pass


class QubeFramesPanel(QtGui.QWidget):
	_widget_namex = 'QubeFramesPanel'
	def __init__(self, parent, parent_page_config, app, **swallow):
		self.APP = app
		self.parent_page_config = parent_page_config
		super(QubeFramesPanel, self).__init__(parent)

	def build(self):
		lay = QtGui.QHBoxLayout(self)
		self.butt = QtGui.QPushButton('kuk')
		lay.addWidget(self.butt)


class XsheetFileView(QtGui.QTreeView):
	def __init__(self, parent):
		assert parent is not None
		super(XsheetFileView, self).__init__(parent)
		model = QtGui.QFileSystemModel()
		self.setModel(model)
		self.setContentsMargins(0,10,0,0) # ltrb

	def setRoot(self, path):
		if not path or not os.path.exists(path):
			path = 'G:/solan3/footage'
		index = self.model().setRootPath(path)
		self.setRootIndex(index)


class AudioFileView(QtGui.QTreeView):
	def __init__(self, parent):
		assert parent is not None
		super(AudioFileView, self).__init__(parent)
		model = QtGui.QFileSystemModel()
		self.setModel(model)

	def setRoot(self, path):
		if not path or not os.path.exists(path):
			path = 'G:/solan3/editorial/sequences'
		index = self.model().setRootPath(path)
		self.setRootIndex(index)

	def selectionChanged(self, *x):
		super(AudioFileView, self).selectionChanged(*x)
		files = [self.model().filePath(idx) for idx in self.selectedIndexes()]
		files = sorted(set(files))
		if files:
			self.audioButton.setAudio(files[0], False)
		else:
			self.audioButton.setAudio(None, False)


	def mouseDoubleClickEvent(self, event):
		super(AudioFileView, self).mouseDoubleClickEvent(event)
		files = [self.model().filePath(idx) for idx in self.selectedIndexes()]
		files = sorted(set(files))
		self.audioButton.setAudio(files[0], True)
##	window = QWavWindow()
##	darkscheme.applyScheme(window)
##	window.resize(1100, 600)
##	window.show()
##	splashscreen.hide()
##	window.gui.load('hakkebakke', 'q003.0')
##	qapp.exec_()