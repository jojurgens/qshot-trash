class Application:
	def execute_command(self, operation, args=None):
		from qshot3 import constants as c
		if not isinstance(operation, basestring):
			raise TypeError('operation')
		# Very hacky way of extracting debug info from window/pages
		if hasattr(self, 'window') and hasattr(self.window, '_debug_info'):
			try:
				ERRLOG_window = self.window._debug_info()
			except Exception as err:
				ERRLOG_error = err

		if operation=='subTabs_lazyWidgetBuilt':
			return

		func = None
		if hasattr(self, 'gui') and hasattr(self.gui, operation):
			func = getattr(self.gui, operation)
		elif hasattr(self, operation):
			func = getattr(self, operation)

		if func is not None:
			if args:
				if args=='NONE #893838':
					# notebranch
					# Hack, because App.execute_command can't take None as arg
					# This whole thing needs to be refactored
					args = None
				spec = inspect.getargspec(func)
				if len(spec.args) > 2:
					func(**args)
				elif len(spec.args) == 2:
					func(args)  # FIXME 7663 crappy signal_command
				else:
					func(args)
			else:
				func()

		elif operation==c.CMD_SHOW_LOGWINDOW:
			# Let's call methods explicitely instead of all this funky magic. It's
			# rather annoying to not be able to find the actual place where the call
			# is passed on to the correct function. Auto-detecting functions based
			# on naming and funcky and nice and all, but sometimes explicit is
			# better than implicit (or something like that)
			self.debug.show_logwindow()

		elif self._commands and operation in self._commands._commands:
			self._execute_with_catch(self._commands._execute_command, operation, **args)
		elif operation == 'reload_app':
			self._reload_app()
		elif hasattr(self.debug, operation):
			method = getattr(self.debug, operation)
			method()
		else:
			raise RuntimeError("Unknown operation: '%s'" % operation)

class QLoad:

	def execute_command(self, operation, args=None):
		self._log.info(operation)
		if args is None:
			args = {} # breakpoint 2018-09-14
		if self.window:
			self.window.logEntry('execute '+operation, args)

		if operation == HOOKS.publish:
			self.show_qpublish()

		elif operation=='register_custom_file':
			self.register_custom_file(**args)

		elif operation in self._commands \
		   or operation.startswith('register'):
			if not self.context:
				self.show_warning('Nothing selected')
				return
			### Goddamn hack FUCK - need to add the files to contet as well, in case
			### Context.path is a non-existent dev file and pub file DOES exist
			##self.context.PATHS_HACK_DAMNIT = args['entities']

			if args.get(BUGFIX.pass_context_to_integrator):
				context = args['context']
			else:
				context = self.context

			if args.get(BUGFIX.pass_filepath_to_integrator):
				filepath = args['filepath']
			else:
				filepath = context.filepath

			return super(PublishApp, self).execute_command(operation,
			                                               {'filepath': filepath,
			                                                'context': context})

		elif operation in (HOOKS.open_file, HOOKS.import_file, HOOKS.launch_file,
		                   HOOKS.reference_file, HOOKS.reference_workfile,
		                   HOOKS.reference_pubfile, HOOKS.reference_default,
		                   HOOKS.create_file, HOOKS.register_existing_file):
			# This should have been picked up elsewhere, so if this signal;
			# made it all the way here, something is wrong
			raise FloatingPointError('sdjskjdksjkdjskjd')
		else:
			publish_scratch.APP_execute_command(self, operation, args,
		                                    qshot3.core.application.Application)

class QloadCommandManager:

	def _execute_command(self, operation, filepath, context):
		self.__log.debug(operation)

		if operation.startswith('register'):
			result =  self.register_file(filepath, context, operation)
			command = None
		else:
			filepath = filepath or context.filepath
			command = self._commands[operation]
			result = command.execute(filepath, context)

		# This is a bit clunky... After executing the command, we *may* want to
		# do additional stuff - such as registering something in the db.
		# Currently, all commands are executed in the main thread, but in the
		# future, some things may be handled by QThreads. So we need som kind'a
		# sensible callback system. Just hack it for now...
		if operation==HOOKS.save_as:
			sourcepath = 'PYTHON BOOBS'
			if MAYA:
				sourcepath = p.sceneName()

			# Fixme: Should have a better, standardised way of telling if a file
			# has been registered
			workfile = qshot3.api.resolve('ProjectFile', filepath,
			                             project=context.project,
			                             errors='ignore')
			if workfile:
				# TODO: offer saving snapshot at this point
				pass
			else:
				self.register_file(filepath, context, HOOKS.register_existing_file,
			               show_thumbnail_dialog=True,
			               message='Save as of %s' % sourcepath)

		# todo: Command should have signal that is connected to
		# CommandManager.something_happened.emit; dont use result from execute method
		#if result is False:
		if result:
			if qshot3.DEV and not MAYA and operation==HOOKS.open_file:
				# CURRENT_FILE is a hack used while debugging, to pretend that
				# selected file is loaded in Maya
				import __main__
				__main__.CURRENT_FILE = filepath
			self.something_happened.emit(operation, {'filepath':filepath,
			                                         'context':context,
			                                         'command': command})
		elif result is None:
			raise ValueError('%s execute method returned None' % self._commands[operation])

class NoteGuiApp:
	def execute_command(self, what, args):
		self._log.info("execute_command '%s' %s" % (what, unicode(args)[:100]))
		what = _camel_to_snake(what)
		if what=='copy_note':
			self.copy_note()
		elif what=='paste_note':
			self.paste_note()
		elif what=='paste_image':
			self.attachments.paste_image()
		elif what=='paste_image_with_warning':
			self.attachments.paste_image(silent=False)
		elif what=='restart_app':
			self.restart_app()
		elif what=='open_note':
			self.open_note()
		elif what=='close_note':
			self.close_note()
		elif what=='toggle_show_closed':
			self.refresh_context()
		elif what=='refresh_context':
			self.refresh_context()
		elif what=='set_current_note':
			self.set_current_note(args)
		elif what=='save_reply':
			self.SAVE(save_reply=True, **args)
		elif what=='remove_attachment':
			self.attachments.remove(**args)
		elif what=='show_scribble':
			self.attachments.show_scribble(**args)
		elif what=='revert_annotations':
			self.attachments.revert_annotations(**args)
		elif what=='show_in_viewer':
			self.attachments.show_in_viewer(**args)
		elif what=='play_version':
			self.attachments.play_version(**args)
		else:
			super(NoteGuiApp, self).execute_command(what, args)

class QshotWindow:
	def _command_delegator(self, what, args):
		self._log.debug(what)
		page = self.pageManager.currentPage()
		if what == 'show_qtake':
			import qshot3.entities.take.page.take_actions as take_actions
			gui = take_actions.show_qtake_ONE_AND_ONLY(self, **args)
			import weakref
			self.CHILD_WINDOWS_this_is_it_FUCK_YEAH_dictDAMNIT['QTake'].append(weakref.proxy(gui))

		elif what  in ('jump_to', 'jump_to2'):
			if self.pageManager.currentPage().page_type == 'Shot':
				page = self.pageManager.currentPage()
			else:
				page = self.setPage('Shot', self.project,
				                    setProject = True,
				                    clear = True,
				                    after_switch_args = {'cancel_initial_load': True})

			if what=='jump_to':
				seqs = [q for q in args['sequences']]
				page.sidebar.gui.clearGuiFilters()
				page.sidebar.accordions['seqlist'].setShowClearButton(True, repaint=True)

				page.sidebar.boxes['seqlist'].content.selectSequences(seqs)
				filters = page.getPageFilters('load')
				page.loadManager.gigaLoad(caller='jump_to')
				if args.get('shot_ids'):
					page.pageGrid.viewManager.selectRowsById(args['shot_ids'],
						                                       emit_selection_changed = True,
						                                       highlight = 1000,
						                                       highlightColor = (56,132,54))
					modelIndexes = page.pageGrid.VIEW.getSelectedIndexes()
			else:
				ids = 'id:%s' % ','.join(map(str, args['shot_ids']))
				page.setCustomSearch(ids)

			QtGui.QApplication.processEvents() # ok

		elif what == 'TaskStatusSelectionChanged': # @2qr21
			entity_type, projectname, steps_statuses = args
			if page.page_type == entity_type and page.projectname==projectname\
			   and entity_type in ('Shot', 'Asset'):
				page.sidebar._setTaskStatusesSameAsTaskGui(steps_statuses)
			elif page.page_type=='Task':
				sb = page.sidebar
				sb.clear_filters(blockSignals=True)

				statuses = []
				for statuslist in steps_statuses.values():
					statuses.extend(statuslist)
				statuses = list(set(statuses))

				conditions = [['projectname', 'is', [projectname]],
							  ['step', 'is', steps_statuses.keys()],
							  ['status', 'is', statuses],
							  ['link_type','is',entity_type]]
				page.load({'conditions': {'conditions': conditions,
							              'operator': 'and'},
						   'operator': 'and'})

		elif what=='page_selected':
			if self.__dict__.get('BUILDING_WINDOW'):
				# Don't run this when gui is still being built
				return # breakpoint 2018-10-15
			# todo: How does this work w page being built
			projectname = ''
			if page not in ('Project','Task','Note','People'):
				projectname = self.project['name']

			pageType = self.pageManager.currentPage().page_type
			version = qshot3.__version__.replace('_', ' ')
			if pageType in qshot3.gui.main_pages.PageManager.pages['standalone_pages']:
				title = 'Qshot %s - %ss' % (version, pageType)
			else:
				title = 'Qshot %s - %s %ss' % (version, projectname, pageType)
			self.setWindowTitle(title)

			self.settingsWrite()

		elif what == 'setDirtyPage':
			self.pageLoader._setDirtyPage(**args)

		elif what == 'setFontSize':
			self.setFontSize(args)

		elif what in (c.EXPORT_GALLERY_HTML, c.EXPORT_ENTITYLIST_HTML,
		              c.EXPORT_FREDSFUNKYFLYER):
			entities = (page.selectedEntities()
			            if what==c.EXPORT_FREDSFUNKYFLYER else page.ENTITY_LIST2)
			qshot3.commands.export_webpage(what, entities, **args)

		elif what=='set_dirty':
			page = self.pageManager.currentPage()
			if page.pageType==args['page_type'] and page.projectname==args['projectname']:
				page.reloadGridFromPage()
			else:
				warnings.warn('set_dirty not implemented on hidden pages')

		elif what == 'export_excel':
			grid = self.pageManager.currentPage().pageGrid
			headers, data, x = grid.copyData(setClipboard=False)

			def callback(x):
				print x
			qshot3.commands.export_excel(what, headers, data, callback)

		else:
			self.app.execute_command(what, args)

class Pages:
	def entitypage_command_delegator(self, what, args):
		self._log.debug(what)
		if 'tm' in args:
			print '_command_delegator {0:.3f} sec: {1}, {2}'.format(time.time()-tm, what, args)

		if what in ('jump_to', 'jump_to2'):
			self.widget.signal_command.emit(what, args)
		elif what=='reloadPage':
			self.reloadGrid(**args)
		elif what=='rename_shots':
			import qshot3.sm.gui.shotform_scratch as details_scratch
			details_scratch.rename_shots(self)
		elif what=='move_shots':
			import qshot3.sm.gui.shotform_scratch as details_scratch
			details_scratch.move_shots(self)

		elif what == 'open_dir':
			self.cmd_open_dir(args)
		elif what == 'open_dir_signalBanana':
			self.cmd_open_dir(args)

		elif what == 'open_dir_2018':
			entities = args.pop('entities', self.selectedEntities())
			if not entities:
				self.app18.show_warning('Nothing selected.')
				return
			self.app18.open_dir(entities, **args)

		elif what == 'reload_subtab':
			if hasattr(self, 'PARENT_DETAILS_PAGE'):
				# hack, if this is called from SHotForm grid
				self.PARENT_DETAILS_PAGE.DADDY.sub_tabs\
					.tabs[args['tab']].reloadGridFromPage('reload_subtab')
			else:
				self.GUI.sub_tabs.tabs[args['tab']].reloadGridFromPage('reload_subtab')

		elif what == 'play':
			self.cmd_play(**args)

		elif what=='copyUrl':
			rv = self.cmd_play(slectedOnly=True, do_play=False)
			rv_session = rv.playlist.get_input(rvpush=False)
			import urllib
			url = 'http://qlink/?rvlink=%s' % urllib.quote('-l -play ' +  rv_session)

			clipboard = QtGui.QApplication.clipboard()
			clipboard.setText(url)

		elif what in ('save_multiple', 'save_multiple_sep2014',
		               'save_multiple_jan2017', 'gridSave2018', c.grSave_saveTask):
			return entity_grid_save_refactor.PAGE_command_delegator(self, what, args)

		elif what == 'create_xsheet':
			import qshot3.entities.shot.page.shot_actions as ac
			ac.create_xsheets(self, args)

		elif what == 'show_qtake__selected_shot':
			slected = self.get_selected_entities()
			if slected:
				shot = slected[0]
				what_was_passed = 'selected shot'
			elif self.ENTITY_LIST2:
				shot = self.ENTITY_LIST2[0]
				what_was_passed = 'first in list'
			else:
				shot = None
				what_was_passed = 'nada'
			args.update({'shot_record': shot, 'hello': 'sd203',
						 'what_was_passed':what_was_passed})
			self.widget.signal_command.emit('show_qtake', args)

		elif what == 'take_created':
			import qshot3.entities.shot.page.shot_actions as ac
			ac.on_take_created(self, args['take'])

		elif what in (c.THUMBNAIL_SCREENGRAB, c.GALLERY_SCREENGRAB, c.PASTE_IMAGE):
			self.addImage(what, **args)

		elif what=='updateStatusColumn':
			raise DeprecationWarning('hakketasks')
			import qshot3.entities.hakketasks.page.hakketasks_cell as cell
			cell.updateStatusColumn(self, **args)
			self.reloadPanel('Task')

		elif what == 'push_priority_to_tasks':
			import qshot3.api.task as api_task
			api_task.push_priority_to_tasks(self.get_selected_entities())
			self.sub_tabs.tabs['Task'].reloadShitHack()

		elif what == 'push_priority_to_shots':
			import qshot3.api.shot as api_shot
			api_shot.push_priority_to_shots(self.get_selected_entities())
			for x in ('Shot','Task'):
				try:
					self.sub_tabs.tabs[x].reloadShitHack()
				except:
					pass # yes, really

		elif what == 'addCustomColumn':
			if self.page_type=='Shot':
				import qshot3.gui.create_entities as cr
				gui = cr.show_dialog(self.widget, self.app18, 'ColumnSchema',
				                     project = self.projectname,
				                     entityData={'link_type': self.pageType})
			else:
				self.app18.show_warning(("Custom columns have only been implemented"
				                         " for shots\nCan't do much here. Sorry, dude"))
				return

		else:
			"""2.6

			# suckbug:
			# Signals emitted from subtabs arent sent up to MainWindow.
			# Not sure if we won't get double calls in places, if we just fix it,
			# so only do it for stuff we really need
			if self.GUI.isSubTab():
				if what in ('copyLink','popupMessage','import_take','set_task_value'):
					mainWindow = self.config_global['mainwindow_instance']
					mainWindow._command_delegator(what, args)
				else:
					qshot3.RAISE_HELL("Cannot pass signal '%s' up to mainWindow" % what)

			"""
			self.app18.window._command_delegator(what, args)

	def assetfile_command_delegator(self, what, args):
		self._log.debug(what)

		if what=='copyUrl':
			import qshot3.scratch
			qshot3.scratch.copyGalleryRvLinkShitHack(self.selectedEntities()[0], self.widget)

		elif what==c.GALLERY_SET_TASK_STATUS:
			self.setTaskStatus(**args)

		elif what==qshot3.constants.MEDIAVIEWER_STATUSCHANGED:
			self.setItemStatus(**args)

		elif what==qshot3.constants.MEDIAVIEWER_INJECT_VALUE:
			self.injectValue(**args)
		else:
			super(Page, self)._command_delegator(what, args)

	def columnschema_command_delegator(self, what, args):
		self._log.debug(what)
		if what == 'duplicate_entry':
			new = db.duplicate(args['firstSelected'])
			self.pageGrid.insertGridRows([new.extract()])
		elif what == 'delete_entry':
			import qshot3.api.retire as retire
			retire.retire('ColumnSchema', args['selected'])
			self.reloadGridFromPage('delete_entry')
		else:
			super(Page, self)._command_delegator(what, args)

	def config_command_delegator(self, what, args):
		self._log.debug(filters)
		if what == 'duplicate_entry':
			new = db.duplicate(args['firstSelected'])
			self.pageGrid.insertGridRows([new.extract()])
		elif what == 'delete_entry':
			import qshot3.api.retire as retire
			retire.retire('Config', args['selected'])
			self.reloadGridFromPage('delete_entry')
		else:
			super(Page, self)._command_delegator(what, args)

	def render_command_delegator(self, what, args):
		import qshot3.programs.qube.commands as qcmd
		entities = self.selectedEntities()
		ids = [x['id'] for x in entities]

		if what==c.qube_open_sourcedir:
			render_actions.open_dir('sourcepath', ids[0], self.widget)

		elif what==c.qube_open_destdir:
			render_actions.open_dir('destpath', ids[0], self.widget)

		elif what==c.qube_play:
			render_actions.play(ids, self.widget)

		elif what in (c.qube_assprobe, c.qube_assprobe_copy):
			render_actions.assprobe(ids, copy_files=what==c.qube_assprobe_copy)

		elif what in (c.qube_block_purge, c.qube_block_finish,
		              c.qube_unblock, c.qube_kill):
			result = qcmd._gui_command(what, ids, self.widget)

			if what==c.qube_block_finish and result.get('success'):
				QtGui.QMessageBox.information(self.widget, 'Qube', result['message'],
					                          QtGui.QMessageBox.Ok)
			if result.get('success') is False:
				QtGui.QMessageBox.warning(self.widget, 'Qube',
					                      'Nothing Happened',
					                      QtGui.QMessageBox.Ok)
			self.reloadGrid(clear=True)

		elif what == c.qube_override_status:
			render_actions.override_status(ids, **args)
			self.reloadGrid(clear=True)

		elif what=='qube_copy_to_clipboard':
			render_actions.copy_to_clipboard(jobs=entities, **args)

		else:
			super(Page, self)._command_delegator(what, args)

		##elif what=='qube_show_info':
		##	# Show dialog w host/agenda info
		##	import qshot3.programs.qube.arnold_info as arn
		##	info = arn.main(ids[0], print_=False)
		##	text = '%s\n%s' % (info[0][1]['host_table'], info[0][1]['agendas_table'])
		##	import qshot3.gui.misc as gmsc
		##	dlg = gmsc.showTextDialog(self.widget, text, 400, 800)
		##	dlg.exec_()

	def shot_command_delegator(self, what, args):
		if what in ('export_selected_mov', 'export_all_mov'):
			if what == 'export_all_mov':
				entities = self.ENTITY_LIST2
			else:
				entities = self.selectedEntities()
			super(Page, self)._command_delegator('export_movies',
			                                     {'entities': entities})
		else:
			super(Page, self)._command_delegator(what, args)

	def SM_shot_command_delegator(self, what, args):
		if what == 'ROTATE:180':
			import qshot3.entities.shot.shot_commands as shtcmd

			shtcmd.rotate_shots(self.get_selected_entities())
			self.reloadGridFromPage('ROTATE:180', emit_selection_changed=True)

		elif what=='finish_shoot_command':
			self._set_shoot_finished('fin')

		elif what=='approve_shoot_command':
			self._set_shoot_finished('apr')

	def sm_app_command_delegator(self, what, args):
		if what in ('after_take_edited',
		            'after_shoot_finished','after_shoot_approved'):
			import qshot3.entities.shot.page.shot_actions as shot_actions
			shot_actions.after_shoot_finished(self)

	def shotform_command_delegator(self, what, args):
		if what=='save_multiple_sep2014':
			entities = args['entities']
			key = args['key']
			if not all([e[0]==entities[0][0] for e in entities]):
				raise Exception('only one entity type at a time')
			changed_records = self._set_multi_value(entities[0][0],
			                                        [e[1] for e in entities],
			                                        key, args['value'])
			self.reloadPanels(reloadGrid=True, caller='save_multiple_sep2014')

		elif what=='save_multiple':
			if RELOAD: reload(scratch) # ok
			scratch.save_MULTI_SHITBANG(self, **args)
		else:
			#def pass_on_command(what, args):
			#	print 'gloriously hacky'
			# kick all signals upstairs, except qtake, which somehow goes another way
			self.mainPage.widget.signal_command.emit(what, args)

	def take_command_delegator(self, what, args):
		if what=='quick_create_take':
			self.cmd_quick_create(**args)
		else:
			super(Page, self)._command_delegator(what, args)

