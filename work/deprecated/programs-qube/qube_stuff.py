from qshot.qsix import map2
# shot_actions.py

# nuke_filecommands

class NukeActions:
	def _createQubeSubmitActions(self):
		app = qshot.core.get_app_from_parent(self.parent())
		qth.makeAction(self.menu, "Submit Slap Comp",
		               lambda: submit_slapcomp_render(self.parent(), self.shots),
		               icon=qicons.qshot.slap)
		qth.makeAction(self.menu, "Resubmit Comp Render",
	                   lambda: resubmit_comp_render(self.parent(), self.shots),
	                   icon=qicons.apps.qube)
# submenu w multiple options
	def _createQubeSubmitActions(self):
		resubmit_menu = QtGui.QMenu(self.menu)
		if resubmit_menu:
			resubmit_menu.setTitle('Resubmit Comp Renders')
			self.menu.addMenu(resubmit_menu)
			# FIXME 7663 crappy signal_command
			##for create_new_version, batch in ([True, True], [True, False], ('',''),
			##                                  [False, True], [False, False]):
			for create_new_version, batch in ([True, True], [False, True]):
				if create_new_version=='':
					resubmit_menu.addSeparator()
				else:
					label = '%s (%s)' % (['reuse version', 'new version'][create_new_version],
					                     ['gui','batch'][batch])
					oldNewVersion = 'New Version' if create_new_version else 'Overwite'
					args = {'entities': [self.shot],
					        'batch': batch,
					        'create_new_version': create_new_version}
					callback =  lambda x, args=args: \
					    self.signal_command.emit('resubmit_comp_render', args)

					qth.makeAction(resubmit_menu, "Resubmit Comp Render (%s)" % oldNewVersion,
					               callback, icon = qicons.apps.qube,
					               enabled = batch)




# Dont bother signalling all the way up to app with this.
# Need a more sensible way of doing this anyway
def submit_slapcomp_render(parent, entities):
	import qshot.entities.shot.page.shot_actions as actions
	actions.submit_slapcomp(parent, entities=entities)

def resubmit_comp_render(app, entities):
	app = qshot.core.get_app_from_parent(parent)
	import qshot.programs.nuke.resubmit_comp_render as resubmit
	resubmit.resubmit_comp_render(app, entities)
	
class submit_slapcomp(qshot.Command):
	_lazy = 'lazyrefactor'

	def main(self):
		jobs = []
		try:
			import qnuke.qube.submit_slap as slap
		except ImportError:
			# hack as hack can
			sys.path.append(r'S:\pipeline\qscripts\qnuke\qnuke-slap')
			import qnuke.qube.submit_slap as slap
		for shot in self.args['entities']:
			jobs.append(slap.submit_slap(shot['projectname'], shot['code'],
			                             shot['cut_in'], shot['cut_out']))
		if len(jobs)>2:
			self.messageBox('info', 'Submitted Qube jobs %i-%i'
			                % (jobs[0]['id'], jobs[-1]['id']))
		else:
			self.messageBox('info', 'Submitted Qube job%s %s'
			                % ('' if len(jobs)==1 else 's',
			                   ', '.join(map2(str, [j['id'] for j in jobs]))))
			
			