import qshot.entities.note.page.note_page as note_page
import qshot.gui.pages.entity_page as entity_page
import qshot.gui.pages.entity_page_gui as entity_page_gui


class ThisIsSuchShit(entity_page.LoadManager):

	def load(self, *args, **kwargs):
		import qshot.entities.ticket.page.ticket_page_scratch as scratch
		#reload(scratch)
		scratch.load(self, **kwargs)

		if kwargs.get('force'):
			self.GRID.select_rows_by_id(kwargs['force'],
			                            emit_selection_changed=True)

class EntityPage_Gui(entity_page_gui.EntityPage_Gui):
	def _set_toolbar(self):
		#self.__log.debug('')
		toolbar_module = self._get_module(self.projectname, 'toolbar')
		if toolbar_module:
			toolbar = toolbar_module.ToolBar(self.widget,
			                                 page_type = self.page_type,
			                                 project = {'code': self.projectname},
			                                 config_global = self.config_global,
			                                 config_page = self.config_page,
			                                 view_controller = self.CONTROLLER,
			                                 MEGA = self.APP) # todo: self.classes
		else:
			import qshot.gui.toolbar3 as tb3
			toolbar = tb3.ToolBar(self.widget,  page=self.page,
			                      config_page = self.config_page,
			                      view_controller=self.CONTROLLER)# todo: self.classes

		# set the view buttons state (grid, thumbs, cards)
		if hasattr(toolbar, 'view_buttons'):
			toolbar.view_buttons.setViewState(self.CONTROLLER.viewManager.currentViewType,
			                                  blockSignals=True)
		toolbar.signal_reload_grid.connect(lambda: \
		                    self.DADDY.loadManager.load(caller='button'))
		#toolbar.signal_open_dir.connect(lambda *x: self.cmd_open_dir(*x))
		toolbar.signal_create.connect(self.page.cmd_create)
		return toolbar

class Page(note_page.Page):
	page_type = 'Ticket'
	_loadManagerClass = ThisIsSuchShit

	def load(self, *args, **kwargs):
		import qshot.entities.ticket.page.ticket_page_scratch as scratch
		#reload(scratch)
		scratch.load(self, **kwargs)

		if kwargs.get('force'):
			self.GRID.select_rows_by_id(kwargs['force'],
			                            emit_selection_changed=True)

	def add_notes(self):
		import qshot.entities.ticket.ticket_sidepanel as ticket_sidepanel
		self.note_widget = ticket_sidepanel.NoteWidget(self.widget, self.config_page)
		return self.note_widget