from __future__ import print_function
from qshot.qsix import reload
class MainWindow:
		def _command_delegator(self, what, args):

			if what == c.CMD_SHOW_QTAKE1:
				import qshot.entities.take.page.take_actions as take_actions
				gui = take_actions.show_qtake1_ONE_AND_ONLY(self, **args)
				self._dialogs[c.DLG_QTAKE].append(weakref.proxy(gui))

class TakePage:
	def _command_delegator(self, what, args):
		if what=='quick_create_take':
			self.cmd_quick_create(**args)
		else:
			super(Page, self)._command_delegator(what, args)

	def cmd_quick_create(self, text):
		if hasattr(self, 'current_shots'):
			shots = self.current_shots
		else:
			shots = self.HACKSHIT_EntityTabWidget_page._pageSelectedEntities()
		if not shots:
			import qshot.qt.widgets.dialogs as dialogs
			return dialogs.showMessageBox(self.widget, 'warn', 'No shot selected')
		take_actions.quick_create(shots[0], text,
		                          lambda x: qth.showMessageBox(self.widget, x))
		self.reloadGridFromPage('cmd_quick_create')


	def cmd_create(self): # deprecate
		shots = self.HACKSHIT_EntityTabWidget_page._pageSelectedEntities()
		if not shots:
			import qshot.qt.widgets.dialogs as dialogs
			dialogs.showMessageBox(self.widget, 'warn', 'No shot selected')
		else:
			#take_actions.show_create_gui(self.widget, self, shots[0])
			self.show_create_gui2(shots[0])

	def show_create_gui2(self, shot): # deprecate
		if CONFIG.reload_dragon:
			reload(take_actions) # ok
		if shot == {}:
			shots = self._pageSelectedEntities()
			shot = shots[0] if shots else None
		gui = take_actions.show_create_gui__receive_shot_arg(self.widget, self, shot)

		#self.DADDY._take_guis.append(weakref.pro	xy(gui))
		self._create_take_guis.append(weakref.proxy(gui))

	def show_edit_gui(self):
		if CONFIG.reload_dragon:
			reload(take_actions) # ok
		gui = take_actions.show_edit_gui(self)

class TakeToolbar:
	def _addToolBarItemsFirst(self):
		if 'solan' in prj or prj=='hakkebakke':
			butt = widgets.FlatHoverButt(self, 'QTake 1.0',
										 icon=qicons.film.camera_negative.getQIcon(), # camera_red_circle_16
										 #icon=qicons.film.camera_negative.getQIcon(),
										 tip = ("Open Qtake. If a take is selected below, "
												"Qtake will open in edit mode \n"
												"with that take loaded. If not, it will open in create mode"))
			butt.clicked.connect(lambda *x: self.signal_command.emit('show_qtake__called_from_takepage', {}))
			self.mainLayout.addWidget(butt)
			
class ShotToolbar:
	if qshot.DEBUGMODE:
		qth.makeAction(self, 'Ye Olde Qtake...',
				   lambda *x: parent.signal_command.emit('show_qtake__selected_shot',
														 {'caller': 'shot toolbar'}),
				   qicons.film.camera_negative)

# -----------------------------------------------------------------------------

# take_actions.py


"""Called by Main _command_delegator, through Take page toolbar > show_qtake__called_from_takepage()"""
def show_gui(parent, **args):
	tm = time.time()
	import qshot.sm.qtake.window_old as cr

	if CONFIG.reload_dragon:
		reload(cr) # ok

	gui = cr.CreateTakeGui(parent, **args)

	# Needs to be re-implemented:
	# C:\qvisten_pipeline\qshot-dev\qshot\sm\gui\extend\page.py
	gui.take_created.connect(
	    lambda: parent._command_delegator('after_take_edited',{}))
	gui.take_saved.connect(
	    lambda: parent._command_delegator('after_take_edited',{}))
	gui.shoot_approved.connect(
	    lambda: parent._command_delegator('after_shoot_approved',{}))
	gui.shoot_finished.connect(
	    lambda: parent._command_delegator('after_shoot_finished',{}))

	gui.show()
	print('built gui', round(time.time()-tm, 3))
	return gui


def show_qtake1_ONE_AND_ONLY(parent, entity=None, load_take=None, **swallow):
	tm = time.time()

	if entity:
		args = take_commands.extract_args_from_shot(entity)
		print('resolved shot', round(time.time()-tm, 3))
	else:
		args = {}
	args['load_take'] = load_take

	return show_gui(parent, **args)

def show_create_gui__receive_shot_arg(parent, daddy, shot_record, load_take=None):
	import qshot.sm.qtake.window_old as cr
	"""
	Note: When called from Shot page, the CreateTake gui is child of the take
	subtab page, so that it's the same when CreateTake is launched from Details tab
	or from the Take subtab.
	If this is called from main take page, that is the parent."""
	tm = time.time()
	if shot_record:
		args = take_commands.extract_args_from_shot(shot_record)
		print('resolved shot', round(time.time()-tm, 3))
	else:
		args = {}

	show_gui(parent, load_take=load_take,**args)
	
	

def quick_create(shot, text, error_callback=None):
	import qshot.programs.dragon.create_take as cr
	cr.quick_create(shot, text=text)


def show_edit_gui(page, noisy=True):
	import qshot.sm.qtake.window_old as cr
	import qshot.api.shot as api_shot

	# get selected take to edit - or just the take if it's only one
	slected = page._pageSelectedEntities()
	if slected:
		take = slected[0]
	else:
		# if nothing selected but only ONE take visible, use that
		if not page.ENTITY_LIST2:
			load_take = None
		elif len(page.ENTITY_LIST2)==1:
			take = page.ENTITY_LIST2[0]
		else:
			if not noisy:
				return False
			from qshot.qt import QtGui
			QtGui.QMessageBox.critical(page.widget, 'Error',
			                           'No Take Selected', QtGui.QMessageBox.Ok)
			return
	# fetch the shot from database
	shot = api_shot.find(projectname = take['projectname'],
	                     code = take['shotname'],
	                     api2 = True,
	                     return_new=True)
	shot = shot['data'][0]

	# launch the gui
	return show_gui(page,
	                projectname = shot['projectname'],
	                seqname     = shot['seqname'],
	                shotname    = shot['code'],
	                shot_id     = shot['id'],
	                shot_length = shot['cut_duration'],
	                shot_seconds= shot['seconds'],
	                load_take = take)

##	#228b sync grids
##	gui.take_created.connect(lambda t: on_take_edited(page, t, 'created'))
##	gui.take_saved.connect(  lambda t: on_take_edited(page, t, 'saved'))
##	gui.take_apr_fin.connect(lambda t: on_take_edited(page, t, 'apr_fin'))
##	gui.show()
##	return gui

def show_qtake__called_from_takepage(page, noisy=True):
	"""Called by take page toolbar button"""
	from qshot.qt import QtGui

	# get selected take to edit - or just the take if it's only one
	slected = page._pageSelectedEntities()
	shot, take = None, None
	if slected:
		take = slected[0]
	else:
		got_it = False
		if page.page_type == 'Take':
			if page.ENTITY_LIST2:
				take = page.ENTITY_LIST2[0]
				got_it = True
##			else:
##				QtGui.QMessageBox.critical(page.widget, 'Error',
##				                           'Nothing selected', QtGui.QMessageBox.Ok)

		if not got_it and hasattr(page, 'HACKSHIT_EntityTabWidget_Page'):
			# if this is subtab of shot page, load Create mode for selected shot
			shots = page.HACKSHIT_EntityTabWidget_page._pageSelectedEntities()
			if not shots:
				QtGui.QMessageBox.critical(page.widget, 'Error',
				                           'No shot selected', QtGui.QMessageBox.Ok)
				# todo: should we just open empty Qtake?
				return
			shot = shots[0]
		else:
			# if nothing selected kist display the first goddamn take
			if len(page.ENTITY_LIST2)==1:
				take = page.ENTITY_LIST2[0]
			else:
				if not noisy:
					return False
				QtGui.QMessageBox.critical(page.widget, 'Error',
					                       'No take selected', QtGui.QMessageBox.Ok)
				return
	# fetch the shot from database
	if not shot:
		import qshot.api.shot as api_shot
		shot = api.find_one('Shot', projectname = take['projectname'],
		                     code = take['shotname'],
		                     caller='show_qtake__called_from_takepage')
	if getattr(page, 'HACKSHIT_EntityTab', None):
		page.HACKSHIT_EntityTabWidget_Page.widget.signal_command\
		    .emit('show_qtake',
		          {'shot_record': shot, 'load_take': take,
		           'caller': 'take_page', 'hello': '23349'})
	else:
		page.widget.signal_command.emit('show_qtake',
			            {'shot_record': shot, 'load_take': take,
			             'caller': 'take_page', 'hello': '30eje0'})

##	# launch the gui
##	#gui = cr.CreateTakeGui(shot_record=shot, load_take = take)
##	gui = show_create_gui__receive_shot_arg(None, page,
##	                                        shot_record=shot,
##	                                        load_take = take)
##	#gui.take_saved.connect(lambda r: on_take_edited(page, r))
##	#gui.show()
##	return gui