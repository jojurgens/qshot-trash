from qshot.qsix import basestring

import qshot
from qshot import Path
from qshot.qt import QtGui
import qshot.apps.export_versions_to_mov.submit_rv_session as sub
import qshot.gui.pages.playback as plb
import qshot.apps.export_versions_to_mov.submit_rv_session as sub_rv

if qshot.TYPE_CHECKING:
	from qshot.entities.shot.page import shot_page # type: ignore

# HACK ALERT!!!
# This gets called in a very silly and roundabout way
# We've moved these functions from entity_page.py - once we know that's stable,
# we'll do some further refactor noceness
# The way it currently works is ABSOLUTE stupidity: First page calls these functions,
# and then THEY call page to fiigure out what shots to export!

def exportMovie(page,      # type: shot_page.Page
                what,      # type: str # all, selected
                codec,     # type: str # h264, dnxhd
                outputdir, # type: str | qshot.Path
                filename,  # type: str
                run_where, # type: str # local, deadline
                how,       # type: str # all, single
                dry_run = False
                ):
	"""
    Main function to export a movie based on given parameters. Depending on the
    value of 'how' it decides between exporting individual movs or a single mov.

    args example:

       {'codec': 'h264',
       'filename': 'gagaga',
       'how': 'single',
       'outputdir': 'N:\\bukkene\\feature\\dailies\\2023-09-15',
       'run_where': 'local',
       'page': <qshot/entities/shot/page/shot_page.Page object at 0x0000024795544B48>,
       'what': 'all'}
	"""
	# FixMe: totally gotta merge _exportIndividualMovs and _exportSingleMov
	if how == 'individual':
		return _exportIndividualMovs(
			page, what, codec, outputdir, filename, run_where, how, dry_run
		)
	else:
		return _exportSingleMov(
			page, what, codec, outputdir, filename, run_where, how, dry_run
		)

def showRvioCommand(page, **args):
	"""
	Display the Rvio command(s) that would be used for the current export.
	"""
	args['run_where'] = 'local'
	# ToDo: Standardize returns from the various submit functions
	result = exportMovie(page, dry_run=True, **args)
	if isinstance(result, basestring):
		text = result
	elif isinstance(result, list):
		text = '\n\n'.join(result)
	else:
		assert isinstance(result, dict)
		text = text = '\n\n'.join(result['commands'])

	import qshot.qt.widgets.dialogs as dlgs

	dlg = dlgs.TextDialog2(page.widget, text=text, html=False, width=900, height=230)
	dlg.plainTextEdit.setWordWrapMode(QtGui.QTextOption.WrapAnywhere)
	dlg.exec_()

def _exportIndividualMovs(self,        # type: shot_page.Page
                          what,        # type: str
                          codec,       # type: str
                          outputdir,   # type: str | qshot.Path
                          filename,    # type: str
                          run_where,   # type: str
                          how,         # type: str
                          dry_run = False
                          ):
	"""
	Export individual movie files based on the current selection.
    It can either submit the job to Deadline or run locally.
	"""
	# FixMe: Maybe gotta merge _exportIndividualMovs and _exportSingleMov

	# This whole function is just a quick hack that uses the current grid
	# selection to build an Rv session that is then sent to Deadline.
	# So when exporting individual movs, we need to select one row at a time

	jobs, local_jobs, commands = [], [], []
	currentSelection = self.pageGrid.selectedItems()
	if what == 'all':
		rows = self.ENTITY_LIST2
	else:
		rows = self.selectedEntities()
		if not rows:
			QtGui.QMessageBox.warning(
				self.widget, 'Warny Warn Warn', 'Nothing Selected'
			)
			return

	rows = self.ENTITY_LIST2 if what == 'all' else self.selectedEntities()
	for row in rows:
		self.pageGrid.viewManager.selectRowsById([row['id']]) # seriously? Is this really necessary?

		rv = plb.do_rv(
			self.page_type,
			entities = [row],
			step = self.step if self.page_type=='Shot' else '',
			playback_settings = self._pageApp.preferences2018.playPrefs,
			error_callback = self._mainWindow.showError
		)
		session = rv.playlist.get_input(rvpush=False)
		rvcut = rv.playlist.cuts[0]

		if rvcut['_entity']['entity_type'] == 'Shot':  # ixme slate element gallery take
			shot, version = rvcut['_entity'], rvcut['_version']
		else:
			shot, version = None, rvcut['_entity']

		if shot:  # fixme slate element gallery take
			filename = shot['code'] + '_' + version['step']
		else:
			filename = version['code']  # version

		if run_where == 'deadline':
			# Submit right away if this is going to run in Deadline.
			jobname = '%s - %s (Qshot Rvio)' % (self.projectname, filename)
			job =_do_mov_submit(
				func        = sub_rv.submit_deadline,
				sessionfile = session,
				output      = Path(outputdir, filename + '.mov'),
				jobname     = jobname,
				codec       = codec,
				width       = version['width'],
				height      = version['height'],
				fps         = self.project.fps,
				dry_run     = dry_run
			)
			jobs.append(job['_id'])
		else:
			# For local runs, we'll build a bat file with Rvio commands and execute that
			local_jobs.append({
			    'filename':    filename + '.mov',
			    'sessionfile': session,
			    'width':       version['width'],
			    'height':      version['height'],
			    'fps':         self.project.fps
			})

	self.pageGrid.viewManager.selectRowsById(
		[it.itemData['id'] for it in currentSelection]
	)

	if run_where == 'deadline':
		result = _showDialog1(self.widget, jobs, jobname, job, session)
	else:
		result = _do_mov_submit(
			sub_rv.batch_run_local, local_jobs, outputdir, codec, dry_run=dry_run
		)
	return result


def _exportSingleMov(self,        # type: shot_page.Page
                     what,        # type: str
                     codec,       # type: str
                     outputdir,   # type: str | qshot.Path
                     filename,    # type: str
                     run_where,   # type: str
                     how,         # type: str
                     dry_run = False
                     ):
	# FixMe: totally gotta merge _exportIndividualMovs and _exportSingleMov
	"""args example:

	{'codec': 'h264',
	'dry_run': True,
	'filename': 'asd',
	'how': 'single',
	'outputdir': 'N:\\bukkene\\feature\\dailies\\2023-09-15',
	'run_where': 'local',
	'self': <qshot/entities/shot/page/shot_page.Page object at 0x0000024BDE4D6BC8>,
	'what': 'all'}

	"""

	entities = self.ENTITY_LIST2 if what=='all' else self.selectedEntities()
	playback_settings = self._pageApp.preferences2018.playPrefs.copy()
	playback_settings['play_mov_2022'] = False

	rv = plb.do_rv(
		entity_type       = self.page_type,
		entities          = entities,
		step              = self.step if self.page_type=='Shot' else '',
		playback_settings = playback_settings,
		error_callback    = self._mainWindow.showError
	)
	session = rv.playlist.get_input(rvpush=False)

	width, height = get_resolution(rv.playlist.cuts)

	if run_where=='deadline':
		shotcount = len(self.ENTITY_LIST2 if what=='all' else self.selectedEntities())
		jobname = '%s - %s (Qshot Rvio - %i shot%s)' % (
			self.projectname, filename, shotcount, 's' if shotcount > 1 else '',
		)
		job = _do_mov_submit(
			func        = sub.submit_deadline,
			sessionfile = session,
			output      = Path(outputdir, filename.replace('.mov', '')+'.mov'),
			jobname     = jobname,
			codec       = codec,
			width       = width,
			height      = height,
			fps         = self.project.fps,
			dry_run     = dry_run
		)

		_showDialog2(self.widget, session, job, jobname)
		return job
	else:
		return _do_mov_submit(
			func        = sub.run_local,
			sessionfile = session,
			output      = Path(outputdir, filename.replace('.mov', '')+'.mov'),
			codec       = codec,
			width       = width,
			height      = height,
			fps         = self.project.fps,
			dry_run     = dry_run
		)


def get_resolution(cuts):
	# Make sure dimensions are divisible by 2, or conversion will fail
	# note that DNxHD aleays defaults to 1920x1080, so this is just for h264
	# FixMe: Move this somewhere better
	widths, heights = [], []
	for cut in cuts:
		if not cut['_version']['width'] or not cut['_version']['height']:
			# Version missing width/height information. Use project defaults
			try:
				res = cut['_entity']['project']['resolution']
				w, h = map(int, res.strip().split('x'))
				widths.append(w)
				heights.append(h)
			except:
				qshot.report_exception()
				widths.append(1920)
				heights.append(1080)
		else:
			widths.append(cut['_version']['width'])
			heights.append(cut['_version']['height'])
	return max(widths), max(heights)


def _do_mov_submit(func, *args, **kwargs):
	# All mov submits go through here, so that we can set breakpoint in one place
	return func(*args, **kwargs)

def _showDialog1(parent, jobs, jobname, job, session):
	import qshot.qt.widgets.dialogs as dlgs
	dlg = dlgs.TextDialog2(
		parent, text = (
			'Submitted {count} Deadline job'
			'<br><font color=lightblue>{jobname}</font>'
			'<br>Job id: <font color=lightblue>job[_id]</font> etc'
			'<br><br>Saved Rv session file'
			' <font color=lightblue>{session}</font> etc'
		).format(count=len(jobs), **locals()),
		html=True, width=450, height=230,
	)
	dlg.exec_()

def _showDialog2(parent, session, job, jobname):
	import qshot.qt.widgets.dialogs as dlgs
	dlg = dlgs.TextDialog2(
		parent, text = (
			'Submitted Deadline job'
			'<br><font color=lightblue>{jobname}</font>'
			'<br>Job id: <font color=lightblue>job[_id]</font>'
			'<br><br>Saved Rv session file <font color=lightblue>{session}</font>'
		).format(**locals()),
		html=True, width=450, height=230)
	dlg.exec_()
