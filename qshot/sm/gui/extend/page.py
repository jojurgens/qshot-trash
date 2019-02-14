# Stop motion things removed from Shot Page and other places - restore later:
if 0:
	def _create_take_action(menu):
		"""Called from ShotMenu"""

		shootMenu = QtGui.QMenu(menu)
		if 1:
			shootMenu.setTitle('Shoot')
			menu.addMenu(shootMenu)

			qth.makeAction(shootMenu, "Rotate",
				           lambda *x: menu.signal_command.emit('ROTATE:180', {}),
				           icon = qicons.actions.undo_grey_16)
			shootMenu.addSeparator()

			qth.makeAction(shootMenu, 'Approve Shoot',
				           lambda *x: emit_command('approve_shoot_command'),
				           qicons.shotgun.apr)

			qth.makeAction(shootMenu, 'Finish Shoot',
				                 lambda *x: emit_command('finish_shoot_command'),
				                 qicons.qshot.sg_task)
		menu.addSeparator()

class __ShotPage:
	def _command_delegator(self, what, args):
		if what == 'ROTATE:180':
			import qshot.entities.shot.shot_commands as shtcmd

			shtcmd.rotate_shots(self.get_selected_entities())
			self.reloadGridFromPage('ROTATE:180', emit_selection_changed=True)

		elif what=='finish_shoot_command':
			self._set_shoot_finished('fin')

		elif what=='approve_shoot_command':
			self._set_shoot_finished('apr')


	def set_task_value(self, args):
		if self.page_type=='Shot' and args['step']=='shoot'\
		   and args['value'] in ('apr','fin'):
			self._set_shoot_finished(args['value'])
			return
		super(Page, self).set_task_value(args)

	def _set_shoot_finished(self, value):
		"""Stop Motion only: Automatically set take status when shoot task is set to Final. Currently unsupported"""
		slected = self.get_selected_entities() # if not slected
		if len(slected)>1:
			what = ['approved','finished'][value=='fin']
			QtGui.QMessageBox.warning(self.widget, 'Easy there, tiger',
		                              'Can only set one shoot to %s at a time' % what,
		                              QtGui.QMessageBox.Ok)
		import qshot.programs.dragon.commands as take_commands
		if value=='apr':
			save = take_commands.ApproveShoot(slected[0],
			                                  widget=self.widget)
		elif value=='fin':
			def errorcallback(*x, **xx):
				self.widget.signal_command.emit('after_shoot_finished',{})
			save = take_commands.FinishShoot(slected[0],
			                                 widget=self.widget,
			                                 error_callback=errorcallback)

		if save.saved:
			self.widget.signal_command.emit('after_shoot_finished',{})
##			try:
##				# need to clear saved filters on Take tab in order to force reload to happen
##				self.sub_tabs.tabs['Take'].content.pageGrid._curr ent_filters = None
##			except:
##				print 'FAIL need to clear saved filters on Take ta in order to force reload to happen'
##			self.reloadGridFromPage('after shoot fin',
##		                             busyCursor=False,
##		                             include _ids = [slected[0]['id']],
##		                             emit_selection_changed=True)


class __App:

	def _command_delegator(self, what, args):
		if what in ('after_take_edited',
		            'after_shoot_finished','after_shoot_approved'):
			import qshot.entities.shot.page.shot_actions as shot_actions
			shot_actions.after_shoot_finished(self)



def after_shoot_finished(parent):
	#def do_it():
	page = parent.page()
	slected = page.get_selected_entities()
	# todo: check that qtake's shot/take is actually showing
	page.pageGrid.LOADER.reload('after_shoot_finished',
	                        busyCursor=False,
	                        include_ids = [slected[0]['id']],
	                        emit_selection_changed=True)
	take_subtab_grid = page.sub_tabs.tabs['Take'].content.pageGrid
##	# need to clear saved filters on Take tab in order to force reload to happen
##	take_subtab_grid._current_filters = None
	take_subtab_grid.reload()


# Deprecated code from shot_actions.py:


##def approve__shoot(menu):
##	from qshot.api._base import resolve
##	take = resolve('Take', menu.first.sourcedata, joinedload=['shots'])
##	shot = take.shots[0]
##	task = [t for t in shot.tasks if t.step=='shoot']
##
##take =
##	reply = QtGui.QMessageBox.question(menu, 'Finish Shoot',
##            ('Do you want to finish shooting %s?\n'
##             'This will set the Shoot task to final on the shot, \n'
##             'and set all takes (exept omitted ones) to Final.') % menu.first.sourcedata['code'],
##            QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
##            QtGui.QMessageBox.No)
##	if reply == QtGui.QMessageBox.Yes:
##		#menu.signal_command.emit('finish__shoot', menu.first.sourcedata)
##		import qshot.programs.dragon.commands as dragon_commands
##		finish = dragon_commands.finish__shoot(menu.first.sourcedata)
##		if finish:
##			menu.signal_command.emit('shoot_finished', menu.first.sourcedata)

##def finish__shoot(menu):
##	import qshot.programs.dragon.commands as take_commands
##	return take_commands.FinishShoot(shot=menu.first.sourcedata, widget=menu)
##	from qshot.api._base import resolve
##	from qshot.config.tasks.step_status_config import STATUS_CODES_NAMES
##	status_codes = dict((st[0],st[1]) for st in STATUS_CODES_NAMES)
##	shot = resolve('Shot', menu.first.sourcedata, joinedload=['takes'])
##	other_statuses = []
##	for t in shot.takes:
##		if not t.retired\
##		   and t.status not in ('apr','rej','omt','Shoot Done','processing',
##		                        'converted', 'denoised', 'cleanup', 'fin',):
##			other_statuses.append((t.code, status_codes.get(t.status, t.status)))
##	if other_statuses:
##		if len(other_statuses)==1:
##			message = '<b>{0}</b> has status <i>{1}</i><br>'.format(*other_statuses[0])
##		else:
##			message = ''
##			for code, status in other_statuses:
##				message += '<b>{0}</b> has status <i>{1}</i><br>'.format(code, status)
##		message += ('<br>The shoot can\'t be finished unless all takes <br>'
##		            'have status <i>Shoot Done, Rejected</i> or <i>Omit</i>')
##		QtGui.QMessageBox.information(menu, 'Error', message,
##		                              QtGui.QMessageBox.Ok)
##		return
##
##	reply = QtGui.QMessageBox.question(menu, 'Finish Shoot',
##            ('Are you sure you want to shoot task on to finished %s?\n'
##             'This will set the Shoot task to final on the shot, \n'
##             'and set all takes (exept omitted ones) to Final.') % menu.first.sourcedata['code'],
##            QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
##            QtGui.QMessageBox.No)
##	if reply == QtGui.QMessageBox.Yes:
##		#menu.signal_command.emit('finish__shoot', menu.first.sourcedata)
##		import qshot.programs.dragon.commands as dragon_commands
##		finish = dragon_commands.finish__shoot(menu.first.sourcedata)
##		if finish:
##			menu.signal_command.emit('shoot_finished', menu.first.sourcedata)
