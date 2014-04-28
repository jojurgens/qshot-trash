	def build(self):
		self.__critical('BUILD %sPage' % self.type)



		'''
		   |---------------|--------------------------|------------------|
        l  |  sidebar_left |   layout_views           |  toolbar_right   |
        a  |               |   ---------------------  |                  |
		y  |               |   topbar                 |                  |
		o  |               |   views                  |                  |
		u  |               |   bottombar              |                  |
		t  |               |                          |                  |
		   |---------------|--------------------------|------------------|
		'''

		from qshot.gui.widgets import RotatedLabel
		def WITH(x):
			return x is not None

		self.main_layout = QtGui.QHBoxLayout(self.widget)

		if WITH(self.main_layout):
			self.main_layout.setMargin(0)

			if CONFIG.debug['show_layout_labels']:
				self.main_layout.addWidget(RotatedLabel('EntityPage.layout'))

			self.sidebar = self.add_funky_sidebar()

			if WITH(self.sidebar):
				sidebar_daddy = QtGui.QVBoxLayout(self.widget)
				self.main_layout.addLayout(sidebar_daddy)
				sidebar_daddy.addWidget(self.sidebar)
				sidebar_daddy.setContentsMargins(0,0,0,0)
				self.sidebar.setFixedWidth(250)

			self.layout_center = QtGui.QVBoxLayout(self.widget)

			if WITH(self.layout_center):
				self.main_layout.addLayout(self.layout_center)
				self.layout_center.setContentsMargins(0,0,0,0) # ltrb

				if CONFIG.debug['show_layout_labels']:
					self.layout_center.addWidget(
					    QtGui.QLabel('EntityPage.layout_views'))

				# ADD VIEWS
				self._add_view()
				self.view_parent = self.CONTROLLER.views.setupLayout(None)

				# ADD TOOLBAR
				# (after adding views, cause toobar needs the view controller)
				#try:
				self.toolBar = self._set_toolbar()#height=25
				if self.toolBar:
					self.toolBar.setContentsMargins(0,7,0,0) # ltrb
					self.layout_center.addWidget(self.toolBar)

				if self.type!='Shot':
					print 'temp layout hack'
					self.layout_center.addLayout(self.view_parent)

				#self.add_subtabs()

			try:
				self.sidebar_right = self.add_sidebar_right()
				self.main_layout.addWidget(self.sidebar_right)
			except:
				pass

		self._init_slots_after_build()
		self._init_threads(self.main_layout)
		self._after_build() # this must be last

		self._built = True

	def build___DOCK_AREA(self):
		self.__critical('BUILD %sPage' % self.type)

		def WITH(x):
			return x is not None

		# mainLayout
		#     splitter_main
		#         sidebar
		#         page_area_splitter
		#             main_grid_splitter
		#                 view
		#                 right_toolbar
		#             detail_view

		self.main_layoutX = QtGui.QHBoxLayout(self.widget)
		if CONFIG.debug['show_layout_labels']:
			self.main_layout.addWidget(RotatedLabel('EntityPage.mainLayout'))

		splitter_main = qshot.gui.settings.StatefulSplitter(
	            self.widget, self.widget._WIDGET_NAME+'/splitter_main')
		splitter_main.setOrientation(QtCore.Qt.Horizontal)
		self.main_layoutX.addWidget(splitter_main)

		self.sidebar = self.add_funky_sidebar()
		splitter_main.addWidget(self.sidebar)


		def silly_frame(name, parent):
			frame = QtGui.QFrame(self.widget)
			frame.setStyleSheet('background-color=blue')
			parent.addWidget(frame)

			layout = QtGui.QVBoxLayout()
			label = QtGui.QLabel(name)
			label.setMaximumHeight(20)
			label.setStyleSheet('color=blue')
			layout.addWidget(label)
			frame.setLayout(layout)

		self.main_layoutX.setContentsMargins(0,0,0,0)

		FISTFUCK = DockArea(self.widget)#QtGui.QMainWindow(self.widget)
		FISTFUCK.setupUi(FISTFUCK)


		self._add_view()
		self.view_mainLayout = self.CONTROLLER.views.setupLayout(None)
		#self.CONTROLLER.views.currentView.hide()
		viewDADADAD = QtGui.QFrame()
		viewDADADAD.setLayout(self.view_mainLayout)

		BABABA = QtGui.QTabWidget()
		BABABA.addTab(viewDADADAD, 'Shots')
		BABABA.addTab(QtGui.QWidget(), 'Takes')
		BABABA.addTab(QtGui.QWidget(), 'Versions')
		BABABA.addTab(QtGui.QWidget(), 'Tasks')

		FISTFUCK.mainLayout.addWidget(BABABA)
		splitter_main.addWidget(FISTFUCK)

		if 1:#WITH(self.main_layoutX):
			self.main_layoutX.setMargin(0)

		self._init_slots_after_build()
		self._init_threads(self.main_layoutX)
		self._after_build() # this must be last

		self._built = True




	def __build(self):
		self.__critical('BUILD %sPage' % self.type)
		def silly_frame(name, parent):
			frame = QtGui.QFrame(self.widget)
			frame.setStyleSheet('background-color=blue')
			parent.addWidget(frame)

			layout = QtGui.QVBoxLayout()
			layout.addWidget(QtGui.QPushButton(name))
			frame.setLayout(layout)
		self.main_layoutX.setContentsMargins(0,0,0,0)

		if WITH(self.main_layoutX):
			self.main_layoutX.setMargin(0)

			#if CONFIG.debug['show_layout_labels']:
			#self.main_layoutX.addWidget(RotatedLabel('EntityPage.main_layout'))

			self.sidebar = self.add_funky_sidebar()
			self.main_layoutX.addWidget(self.sidebar)

##			if WITH(self.sidebar):
##				sidebar_daddy = QtGui.QVBoxLayout(self.widget)
##				#self.main_layoutX.addLayout(sidebar_daddy)
##				sidebar_daddy.addWidget(self.sidebar)
##				sidebar_daddy.setContentsMargins(0,0,0,0)
##				self.sidebar.setFixedWidth(250)

			splitter_main = qshot.gui.settings.StatefulSplitter(
					self.widget, self.widget._WIDGET_NAME+'/splitter_main')
			splitter_main.setOrientation(QtCore.Qt.Vertical)
			#self.main_layoutX.addWidget(splitter_main)

			silly_frame('left', splitter_main)
			silly_frame('right', splitter_main)
			self.main_layoutX.addWidget(QtGui.QPushButton('a'))
			self.main_layoutX.addWidget(QtGui.QPushButton('b'))

##			frame = QtGui.QFrame(self.widget)
##			frame_main_right = QtGui.QFrame(self.widget)
##			frame.setStyleSheet('background-color=blue')
##			frame_main_right.setStyleSheet('background-color=green')
##			splitter_main.addWidget(frame)
##			splitter_main.addWidget(frame_main_right)
##			self.main_layoutX.addWidget(splitter_main)

			#self.layout_center = QtGui.QVBoxLayout(self.widget)

##			if self.type=='Shot':
##				SIDESPLIT = qshot.gui.settings.StatefulSplitter(
##					self.widget, self.widget._WIDGET_NAME+'/splitter_right')
##				SIDESPLIT.setOrientation(QtCore.Qt.Horizontal)
##				self.main_layoutX.addWidget(SIDESPLIT)
##
##				#self.layout_KUK = QtGui.QVBoxLayout(self.widget)
##				FRAMExx = QtGui.QWidget(self.widget)
##				FRAMExx.setLayout(self.layout_center)
##				SIDESPLIT.addWidget(FRAMExx)
##
##				RIGHT_FRAME_ = QtGui.QWidget(self.widget)
##				RIGHT_LAYOUT = QtGui.QVBoxLayout(self.widget)
##				RIGHT_FRAME_.setLayout(RIGHT_LAYOUT)
##				RIGHT_LAYOUT.addWidget(QtGui.QPushButton('RIGHT_SPLIT'))
##				SIDESPLIT.addWidget(RIGHT_FRAME_)


			#if WITH(self.layout_center):
			#self.main_layoutX.addLayout(self.layout_center)
			#self.layout_center.setContentsMargins(0,0,0,0) # ltrb

			#if CONFIG.debug['show_layout_labels']:
			#	self.layout_center.addWidget(QtGui.QLabel('EntityPage.layout_center'))
			#self.layout_center.hide()

			# ADD VIEWS
			self._add_view()
			self.view_mainLayout = self.CONTROLLER.views.setupLayout(None)
			self.CONTROLLER.views.currentView.hide()
			self.layout_center.addLayout(self.view_mainLayout)
			#self.view_mainLayout.hide()
			# ADD TOOLBAR
			# (after adding views, cause toobar needs the view controller)
			#try:
			#self.toolBar = self._set_toolbar()#height=25
##			if self.toolBar:
##				self.toolBar.setContentsMargins(0,7,0,0) # ltrb
##				self.layout_center.addWidget(self.toolBar)

			#if self.type!='Shot':
			#	print 'temp layout hack'
			#self.layout_center.addLayout(self.view_mainLayout)

			#self.add_subtabs()


##			if self.type=='Shot':
##				SIDESPLIT.addWidget(self.splitter)
##				SIDESPLIT.addWidget(FRAMExx)
##			else:
##				self.main_layoutX.addLayout(self.layout_center)

##			try:
##				self.sidebar_right = self.add_sidebar_right()
##				self.layout_center.addWidget(self.sidebar_right)
##			except:
##				pass

			#self.side_tabs = self.ADD_SIDETABS()
			#self.main_layoutX.addWidget(self.side_tabs)
			#self.main_layoutX.addWidget(self.side_tabs)


			# do the splittter


			#butt = QtGui.QPushButton('FITTA')
			#self.main_layout.addWidget(butt)
			#except:
			#	pass

		self._init_slots_after_build()
		self._init_threads(self.main_layoutX)
		self._after_build() # this must be last

		self._built = True


		"""
			TAB = QtGui.QTabWidget(self.widget)
			TAB.setDocumentMode(True)
			TAB.type = 'Shot'
			#TAB.setTabPosition(QtGui.QTabWidget.West)
			tubbbbb = QtGui.QWidget(TAB)
			tubbbbb.setLayout(self.main_layout)
			TAB.addTab(tubbbbb, icon1, 'ShotList')
			HORE = QtGui.QHBoxLayout()
			HORE.addWidget(TAB)
			self.widget.setLayout(HORE)


			#self.webview = QtWebKit.QWebView(self.widget)
			#self.webview.setUrl(QtCore.QUrl('file:///S:/pipeline/qscripts/qscripts_jj2/qscripts/packages/qshot/web/solan_takes_example.htm'))
			#TAB.addTab(self.webview, icon2, 'Shot Details')
			TAB.addTab(QtGui.QWidget(), icon1, 'Takes')
			TAB.addTab(QtGui.QWidget(), icon1, 'Versions')
			TAB.addTab(QtGui.QWidget(), icon1, 'PlayLists')
			TAB.addTab(QtGui.QWidget(), icon1, 'Tasks')

			#def load(self, caller):
			#if Path('S:/pipeline/').exists():
			#else:
			#	self.webview.setUrl(QtCore.QUrl('file:///C:/Users/joju/SkyDrive/pipeline/qscripts/qscripts_jj2/qscripts/packages/qshot/web/solan_takes_example.htm'))

##
##
##			tubbbbb = QtGui.QWidget(TAB)
##			HORE = QtGui.QHBoxLayout()
##			tubbbbb.setLayout(HORE)
##			WEB_PAGE = WEBTEST(TAB,app_id=self._app_id, globalGridConfig=self.globalGridConfig)
##			TAB.addTab(tubbbbb, icon2, 'Shot Details')
##			#TAB.setContentsMargins(10,0,0,0)
##			HORE.setContentsMargins(0,5,0,0) # ltrb



		"""
##	def add_subtabs(self):
##		if self.type!='Shot':
##			return
##
##		self.splitter = qshot.gui.settings.StatefulSplitter(
##                self.widget, self.widget._WIDGET_NAME+'/splitter')
##		#self.splitter.setSizes([220, 330])
##		self.splitter.setOrientation(QtCore.Qt.Vertical)
##		self.splitter.setSizes([100, 330])
##		#self.layout_center.addWidget(self.splitter)
##
##		frame = QtGui.QFrame()
##		frame.setLayout(self.view_mainLayout)
##		#self.layout_center.addWidget(frame)
##		self.splitter.addWidget(frame)
##
##		import qshot.gui.pages.entity_tabs as entity_tabs
##		self.sub_tabs = entity_tabs.EntityTabWidget(self.widget,
##                self.projectname, self._app_id, self.globalGridConfig)
##
##		self.splitter.addWidget(self.sub_tabs)




# SHOT PAGE:




##					buttons = qHBoxLayout()
##					sidebar_widget_layout.addLayout(buttons)
##
##					save_search = QtGui.QPushButton('')
##					save_search.setMaximumWidth(16)
##					save_search.setMaximumHeight(16)
##					save_search.setIcon(qicons.actions.save_grey.getQIcon())
##					buttons.addWidget(save_search)
##
##					menu = QtGui.QMenu()
##					from qshot.qt.qthelpers import makeAction
##					makeAction(menu, 'Save Filters')
##					makeAction(menu, 'Edit Saved Filters...')
##					menu.addSeparator()
##					makeAction(menu, 'My Tasks')
##					makeAction(menu, 'My happy filter')
##					makeAction(menu, 'Some shit I saved')
##
##					save_search.setMenu(menu)
##
##					spacerItem = QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding,
##	                                   QtGui.QSizePolicy.Minimum)
##					buttons.addItem(spacerItem)
####
####					fullscreen = QtGui.QPushButton('fullscreen')
####					fullscreen.setMaximumWidth(50)
####					fullscreen.setMaximumHeight(15)
####					self.FULLSCREEN = False
####					def FULLSCREN(*x):
####						if not self.FULLSCREEN:
####							self.parent().parent().parent().parent().showFullScreen()
####							self.FULLSCREEN = True
####						else:
####							self.parent().parent().parent().parent().showNormal()
####							self.FULLSCREEN = False
####					fullscreen.clicked[bool].connect(FULLSCREN)
####					buttons.addWidget(fullscreen)




##							fisk = QtGui.QPushButton('s ')
##							fisk.setFlat(True)
##							fisk.setMaximumWidth(15)
##							qHbox.addWidget(fisk)
##							fisk = QtGui.QPushButton(' x')
##							fisk.setFlat(True)
##							fisk.setMaximumWidth(15)
##							qHbox.addWidget(fisk)
