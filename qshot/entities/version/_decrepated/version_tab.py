from qshot.qt import QtCore, QtGui, Qt
import qshot.qt.widgets.stateful
import qshot.entities.version.page.version_page as version_page
SHOW_SUBPANEL = False

class VersionTab(qshot.qt.widgets.stateful.StatefulSplitter):
	_widget_namex = 'Version'

	def __init__(self, parent, config_page):
		self._WIDGETNAMEX = parent._WIDGETNAMEX + '/VersionTab'
		self.config_page = config_page

		super(VersionTab, self).__init__(parent)
		self.content = version_page.Page(self,
		                                 project = config_page['project'],
		                                 projectname = config_page['projectname'],
		                                 app_id = config_page['app_id'],
		                                 config_global = config_page['config_global'],
		                                 initialView = 'boxView',
		                                 widget_name = self._WIDGETNAMEX + '/page',
		                                 hide_toolbar = False,
		                                 hide_sidebar = True,
		                                 hide_details = True,
		                                 hide_subtabs = True)

		self.content.build()
		self.setContentsMargins(0,0,0,0)
		self.content.widget.setContentsMargins(0,0,0,0)

		if SHOW_SUBPANEL:
			self.sub_panel = VersionSubPanel(self, config_page)
			#self.sub_panel.setContentsMargins(35,35,35,35)

			self.addWidget(self.content.widget)
			self.addWidget(self.sub_panel)

			self.content.widget.load_media_from_versionpage.connect(
				self.sub_panel.load)

	def clear(self):
		self.content.views().clear()
		QtGui.QApplication.processEvents()


class VersionSubPanel(QtGui.QFrame):
	def __init__(self, parent, config_page):
		self._WIDGETNAMEX = parent._WIDGETNAMEX + '/VersionSubPanel'
		super(VersionSubPanel, self).__init__(parent)
		#self._WIDGET_NAME = parent._WIDGET_NAME
		#self.setContentsMargins(5,5,5,5) # ltrb
		layout = QtGui.QVBoxLayout(self)
		#self.setContentsMargins(0,110,0,0)
		layout.setContentsMargins(0,10,0,0)
		#self._WIDGET_NAME = parent._WIDGET_NAME + '/subPanel'
##		buttons_layout = QtGui.QHBoxLayout(self)
##		buttons_layout.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding))
##		buttons = [
##		    QtGui.QPushButton('-'),
##		    QtGui.QPushButton('|'),
##		    QtGui.QPushButton('>'),
##		    QtGui.QPushButton('^')]
##		for butt in  buttons:
##			butt.setMaximumSize(10, 10)
##			butt.setFlat(True)
##			buttons_layout.addWidget(butt)

##		layout.setMargin(0)
##		buttons_layout.setMargin(0)
##		buttons_layout.setSpacing(3)

		#buttons_layout.addWidget(QtGui.QPushButton('-'))
		#buttons_layout.addWidget(QtGui.QPushButton('-'))
		self.setLayout(layout)

		#layout.addItem(QtGui.QSpacerItem(1, 50, QtGui.QSizePolicy.Fixed))

		self.tabwidget = qshot.qt.widgets.stateful.StatefulTabWidget(self,
		                            _WIDGET_NAME=parent._WIDGET_NAME+'/version_tabs')
		self.tabwidget.setContentsMargins(20,30,40,50)

		self.tabs = {}

		self.tabs['info'] = VersionInfoTab(self)
		self.tabs['media'] = MediaTab(self, projectname, app_id, globalGridConfig)

		self.tabwidget.addTab(self.tabs['info'], "Info")
		self.tabwidget.addTab(self.tabs['media'], "Media")
		self.tabwidget.addTab(QtGui.QWidget(), "Preview")
		self.tabwidget.addTab(QtGui.QWidget(), "History")

		self.tabwidget.setCurrentIndex(1)

		#layout.addLayout(buttons_layout)
		layout.addWidget(self.tabwidget)

	def load(self, versions):
		self.get_visible_tab().load(versions)

	def get_visible_tab(self):
		return [t for t in self.tabs.values() if t.isVisible()][0]


class MediaTab(QtGui.QFrame):
	def __init__(self, parent, projectname, app_id, globalGridConfig):
		super(MediaTab, self).__init__(parent)
		layout = QtGui.QVBoxLayout(self)
		self.setLayout(layout)

		import qshot.entities.media.page.media_page as media_page

		self.page = media_page.Page(self, projectname=projectname, app_id=app_id,
		                            globalGridConfig=globalGridConfig)
		self.page.build()
		layout.addWidget(self.page.widget)

	# todo: @routing
	def load(self, versions):
		medias = []
		# TODO 2013.05: move this
		#from qshot.sql.session import SESSION
		from qshot.sql.model import Media, Version

		version_ids = [v['id'] for v in versions]

		# the following yields a fairly efficient query, but is hard to remember:
		medias = Media.query().filter(Media.version_id.in_(version_ids)).all()

##		# This also works but is more complex
##		# if this had been m2m, we would HAVE to use this
##		# o2m m2m m2o o2o
##		medias = Media.query().join(Media.version)\
##		    .filter(Version.id.in_(version_ids)).all()
##		# sql:
##		"""
##		SELECT `Media`.id, `Media`.sg, `Media`.code, `Media`.created_at, `Media`.updated_at, `Media`.retired, `Media`.path_root, `Media`.path_base, `Media`.type, `Media`.start, `Media`.end, `Media`.length, `Media`.padding, `Media`.status, `Media`.oldest, `Media`.newest, `Media`.days, `Media`.age_difference, `Media`.size, `Media`.path_full, `Media`.missing_frameranges, `Media`._errors, `Media`.updated_by_id, `Media`.created_by_id, `Media`.project_id
##		FROM `Media`
##			INNER JOIN `x_Version_Media` AS `x_Version_Media_1` ON `Media`.id = `x_Version_Media_1`.`Media_id`
##			INNER JOIN `Version` ON `Version`.id = `x_Version_Media_1`.`Version_id`
##		WHERE (`Media`.retired != 1 OR `Media`.retired IS NULL)
##			AND `Version`.id IN (54)
##		"""
##
##		# easier to remember; more complex query (0.3s vs 0.002s)
##		"""
##		medias = Media.find(Media.versions.any(Version.id.in_(version_ids)))
##
##		# sql:
##		SELECT `Media`.id, `Media`.sg, `Media`.code, `Media`.created_at, `Media`.updated_at, `Media`.retired, `Media`.path_root, `Media`.path_base, `Media`.type, `Media`.start, `Media`.end, `Media`.length, `Media`.padding, `Media`.status, `Media`.oldest, `Media`.newest, `Media`.days, `Media`.age_difference, `Media`.size, `Media`.path_full, `Media`.missing_frameranges, `Media`._errors, `Media`.updated_by_id, `Media`.created_by_id, `Media`.project_id
##		FROM `Media`
##		WHERE (`Media`.retired != 1 OR `Media`.retired IS NULL)
##			AND (EXISTS (SELECT 1 FROM `x_Version_Media`, `Version`
##			WHERE `Media`.id = `x_Version_Media`.`Media_id`
##				AND `Version`.id = `x_Version_Media`.`Version_id`
##			AND `Version`.id IN (54)))
##				ORDER BY `Media`.code
##		"""
##
##		# maybe do something like this:
##		"""
##		Media.find_by_relative(Media.versions, Version, Version.id.in_(version_ids))
##		Media.find_by_relative(Media.versions, Version.id.in_(version_ids)) # introspect!
##		Media.find_relation(Media.versions, Version.id.in_(version_ids))
##		Media.find_join(attr, table, expression)
##
##		# or lets monkey around
##		Media.versions.join(Version.id.in_...
##		# nah, scre it. any is easy enough, the use join internally
##
##		# for EXACT MATCH or something like that:
##
##		sess.query(Document).\
##                filter(Document.tags.any(Tag.id.in_([t.id for t in tag_list])).\
##                filter(~Document.tags.any(~Tag.id.in_([t.id for t in tag_list]))
##
##		http://docs.sqlalchemy.org/ru/latest/orm/query.html#the-query-object
##		http://permalink.gmane.org/gmane.comp.python.sqlalchemy.user/23064
##
##		...
##		alice_bob_books = Book.query.filter(Book.author.in_(all_authors)).all()
##		# NotImplementedError: in_() not yet supported for relationships.  For a simple many-to-one, use in_() against the set of foreign key values.
##
##		alice_bob_books = Book.query.filter(
##		Book.author_id.in_([ i.id for i in all_authors ])).all()  #Works.
##		http://paste.pound-python.org/show/3308/
##
##		API:
##
##		qs.find('Media', [['versions', 'in', [{'type': 'Version', 'id': 29}])
##
##
##		"""
		self.page.load(medias)

def infoSummaryBALOOBA(self, version_dict):
		if not version_dict:
			self.setText('')
		else:
			text = []
			for v in version_dict:

				text.append(('<b>%(name)s</b><br>'
				             '%(path)s<br>'
				             '<table><tr><td>'
					         '%(summary_dates)s<br><br>'
				             '</td><td> </td><td>'
				             '</td><td> </td><td>'
					         '%(summary_frames)s') % v)

##				text.append(('<b>{v.name}</b><br>'
##					         '{summary_dates}}<br><br>'
##					         '{summary_frames}}').format(v))

			self.setText('<hr>'.join(text))


class VersionInfoTab(QtGui.QTextBrowser):
	#def __init__(self, parent):
	#	super(VersionInfoTab, self

	def load(self, version_dict):
		import qshot.entities.version.tab as tab
		tab.infoSummaryBALOOBA(self, version_dict)