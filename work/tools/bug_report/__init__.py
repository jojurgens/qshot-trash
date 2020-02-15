##def create_git_issue():
##	script = qshot.ROOT + '/apps/bug_report/git_issue.py'
##	_run('{} {}'.format(qshot._PYTHON, script), start=True)

# Deprecated stuff from gui:
class __BugReport:
	def __init():
		# header._addButtons

		self.bugButton = button(qicons.icons.bug.getQIcon(), 'Report Bug',
				                lambda *x: misc.report_bug(self._parent, self._parent),
				                (30, 36))

	def report_bug(self, window): # from qhshot.gui.misc
		LOG.debug('')
		import qshot.apps.bug_report.bug_report as bug_report
		if qshot.database_config.hostname == 'localhost':
			Path(qshot.apps.bug_report.bug_report.__file__).startfile()
			return
		self.report_window = bug_report.MainWindow(window, window)
		windowPos = window.pos()
		self.report_window.move(windowPos.x()+(window.width()-300),
			                    windowPos.y() + 100)
		self.report_window.show()
		self.report_window.signal_saved_report.connect(
			lambda note_id: on_saved_bug_report(window, note_id))

	def on_saved_bug_report(mainwindow, note_id):
		LOG.debug('')
		if mainwindow.pageManager.pages['Ticket']:
			mainwindow.pageManager.pages['Ticket'].load(force=[note_id]) # and highlight row

	def configMenu():

		qth.makeAction(self, 'Report Bug',
	                   lambda *x: report_bug(self, self.parent()),
		               qicons.icons.bug.getQIcon())

		qth.makeAction(self, 'GitHub Issue',
	                   acrun.create_git_issue,
		               ima.icon2('github'))