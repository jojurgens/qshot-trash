##def solan_search_for_comp_versions(menu):
##	def scan_versions(menu):
##		import qshot.gui.misc
##		qshot.gui.misc.scan_versions(menu.selected, 'comp')
##		menu.signal_show_message.emit('info', 'Searching',
##	                    ('Searching for renders. \n'
##	                     'Refresh the shotlist when the command window closes'))
##
##	import qshot.entities.task.page.task_menu as task_menu
##	task_menu.sm_comp_actions('Shot', menu, menu.first.sourcedata)
##	qth.makeAction(menu, 'Search for Comp Versions',
##	                lambda *x: scan_versions(menu),
##	                qicons2.actions.search)

import sys
import qshot.programs.dragon.scan_scene as scan
from qshot.sql.model import Take, or_
from qshot.api.all import resolve

def _scan_cleanup_denoise(what, projectname, shotnames):
	if isinstance(shotnames, basestring):
		shotnames = [x.strip() for x in shotnames.split(',')]

	if len(shotnames)==1:
		takes = Take.find(Take.projectname==projectname,
	                      Take.code.like(shotnames[0]+'%'))
	else:
		ors = [Take.code.like(x+'%') for x in shotnames]
		takes = Take.find(Take.projectname==projectname, or_(*ors))

	takes = [t for t in takes if t.status.lower() not in ('omt','planned')]

	for take in takes:
		if not take.status or take.status.lower() in ('omt','planned'):
			continue
		if what=='cleanup_shot':
			scan.scan_cleanupdir(take)
		else:
			scan.scan_denoisedir(take, refresh_thumbnail=False)

def scan_cleanup(projectname, shotnames):
	return _scan_cleanup_denoise('cleanup_shot', 'solan2', shotnames)

if __name__=='__main__':
	scan_cleanup('solan2', 'q126.0_s020.0')