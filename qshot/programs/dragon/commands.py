import sys
# ------------------------------------------------------------------------------
# set sys.path
import os, imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
# ------------------------------------------------------------------------------

import qshot
from qshot import Path
import qshot.config as CONFIG
import qshot.programs.dragon.cuts as cuts
import qshot.programs.dragon.paths as take_paths
from qshot.sql.model import Shot
import qshot.api._base as api

def _error_callback(x):
	print x

def _too_bool(x):
	if x in ('0','False'):
		return False
	if x in ('1','True'):
		return True
	return x

# 2.3.7
def create_xsheets(projectname, seqname, callback=None,
                   overwrite=False, _swallow=False,
                   shotname='', backup=False,
                   return_created_xsheets = False):
	"""
	Qshot creates a single Dragon project with one take for each shot, in which
	someone can write the x-sheet info and english translation of the
	dialogue.

	Later, when the actual animation takes are created for the shot in question,
	Qshot copies the *take.xml* belonging to the corresponding xsheet into the
	anim take folder.

	**Qshot gui:** Right click a sequence in the Sequence page and select *Create
	X-Sheet*. The audio will be generated first for all shots in the sequence,
	then the x-sheets. ::

	   >>> import qshot.dragon as dr
	   >>> dr.create_xsheet('solan2', 'q001.0', 'q001.0_s001.0', overwrite=False)
	   'N:/solan2/footage/q001.0/xsheet/q001.0_xsheet']

	The xsheet project contains one take for each shot:
	::

	   PROJECTDIR/footage/SEQ/xsheets/xsheet_SEQ.dgn/xsheet_SEQ_Take_s001-0
	   PROJECTDIR/footage/SEQ/xsheets/xsheet_SEQ.dgn/xsheet_SEQ_Take_s002-0

	"""
	DRY_RUN = False
	CREATE_DB_RECORD = True

	from qshot.sql.model import Shot
	import qshot.api.task as api_task
	query = Shot.query(joinedload=['tasks','sequence'])\
	            .filter(Shot.projectname==projectname,
	                    Shot.seqname==seqname)
	if shotname:
		query = query.filter(Shot.code==shotname)
	shots = query.all()

	cutlist = cuts.get_cutlist(projectname, seqname, shots=shots)

	#cuts.print_table(cutlist)
	if overwrite in ('0','False'): # huh?
		overwrite = False
	if overwrite in ('1','True'): # huh? huh?
		overwrite = True

	created = []
	for cut in cutlist:
		paths = take_paths.get_paths(projectname, seqname,
		                             get_audio=False,
		                             **cut)
		import qshot.programs.dragon.create_take as create_take
		xml = create_take.create_xsheets(xsheet_path = paths['xsheet'],
		                                 overwrite = overwrite,
		                                 callback = callback,
		                                 backup = backup,
		                                 dry_run = DRY_RUN,
		                                 **cut)
		if xml:
			created.append(xml)

##	# set xsheet task to ready (create if it doesnt exist)
##	for s in shots: # s = shots[0]
##		xtask = [t for t in s.tasks if t.step=='xsheet']
##		if not xtask:
##			api_task.create(s, 'xsheet', 'rdy', commit=False)
##		else:
##			if xtask[0].status in ('',None,'wtg'):
##				xtask[0].status = 'rdy'
##
##	Shot.commit()

	print 'Created %i xsheet takes' % len(cutlist)

	_create_xsheet_activity(created, shots[0].sequence,
	                        dry_run = (DRY_RUN or not CREATE_DB_RECORD))

	if return_created_xsheets:
		return created
	else:
		return paths['xsheet']

def _create_xsheet_activity(created, seq, dry_run=False):
	from qshot.sql.model import Activity
	activity_data = dict(code = 'Created Xsheets %s/%s' % (seq.projectname, seq.code),
	                     name = 'Created Xsheets',
	                     project_id = seq.project_id,
	                     projectname = seq.projectname,
	                     entity_code = seq.code,
	                     entity_type = 'Sequence',
	                     entity_id = seq.id,
	                     sequence_code = seq.code,
	                     sequence_id = seq.id,
	                     text = (('Exported %i xsheets.') % (len(created))),
	                     data = map(str, created))

	activity = 	Activity(**activity_data)
	if not dry_run:
		activity.add_to_session()
		activity.commit()


### 2.3.7
##def _create_xsheets_command(projectname, seqname, callback=None, bat=False):
##	'''Build a commandline string to call ``create_xsheets``'''
####	dragondir = Path(__file__).parent
##	import qshot.programs.dragon.commands as dommand
##	create_xsheets(projectname, seqname, callback)
####	#else:
####		dommand.create_xsheets(projectname, seqname, callback)
####	command = '{pyfile} create_xsheets -projectname {projectname} -seqname {seqname} {overwrite}'\
####        .format(pyfile=dragondir+'/commands.py',
####                projectname='solan2',
####                overwrite = ['','-overwrite True'][CONFIG.IS_DEV],
####                seqname=seqname)
##
####	print command
####	if bat:
####		bat = Path().tempfile(suffix='.bat').write(command)
####		bat.startfile()
####	return command


##def export_audio(projectname, seqname,
##                 overwrite=False, skip_existing=False,
##                 callback=None):
##
##	aud.main(projectname, seqname,
##	         overwrite=overwrite,
##	         skip_existing=skip_existing,
##	         callback=callback)
##if __name__=='__main__':
##	create_xsheets('solan_temp', 'q001.0', overwrite=False)


##def _export_audio_command(projectname, seqname, callback=None, bat=False):
##	'''Build a commandline string to call ``export_audio``'''
##	dragondir = Path(__file__).parent
##
##	command = '{pyfile} export_audio -projectname {projectname} -seqname {seqname} {overwrite}'\
##	    .format(pyfile=dragondir+'/commands.py',
##	            projectname='solan2',
##	            overwrite = ['','-overwrite True'][CONFIG.IS_DEV],
##	            seqname=seqname)
##	print command
##	if bat:
##		bat = Path().tempfile(suffix='.bat').write(command)
##		bat.startfile()
##	return command


def extract_args_from_shot(shot):
	"""Extracts the arguments required by CreateTakeGui from a shot"""
	shot = api.resolve('Shot', shot)
	ARGS = dict(projectname = shot['projectname'],
                seqname     = shot['seqname'],
                shotname    = shot['code'],
                shot_id     = shot['id'],
                shot_length = shot['cut_duration'],
                shot_seconds= shot['seconds'],
                #thumbnail   = shot['thumbnail']
                )
	try:
		ARGS['thumbnail'] = shot['thumbnail']
	except:
		pass

##	if shot['tasks']:
##		anim_task  = [t for t in shot['tasks'] if t['step']=='anim']
##		light_task = [t for t in shot['tasks'] if t['step']=='light']
##		if anim_task:
##			ARGS['animator'] = anim_task[0]['usernames']
##		if light_task:
##			ARGS['lighting_camera'] = light_task[0]['usernames']
	return ARGS


class FinishShoot(object):

	def __init__(self, shot, callback=None, widget=None, lazy=False, error_callback=None):
		from qshot.qt import QtGui
		from qshot.configg.step_status_config import STATUS_CODES_NAMES
		#self.status_codes = dict((st[0],st[1]) for st in STATUS_CODES_NAMES)
		self.callback = callback
		self.error_callback = error_callback
		self.widget = widget
		self._SHOW_MESSAGES = True#'qshot-dev' not in __file__
		self.message = ''
		self.saved = None

		self.shot = api.resolve('Shot', shot, joinedload=['takes','tasks'])
		self.takes = self.shot.takes
		self.shoot_tasks = [t for t in self.shot.tasks if t.step=='shoot']

		if not self.validate_has_takes():
			self.saved = False
			return

		if not lazy:
			self.main()


	def main(self):
		if not self._validate_conform(self.widget):
			# Ask user whether to continue if take doesn't appear to be conformed
			self.saved = False
			return

		if self._SHOW_MESSAGES:
			from qshot.qt import QtGui, Qt
			reply = self.show_question('finish_shoot', shotname=self.shot.code)
			if not reply:
				self.saved = False
				return

		if not self.shoot_tasks:
			self.create_task()

		self.set_take_status()

		# do qube
		if self._SHOW_MESSAGES:# and 'qshot-dev' not in __file__:
			self._show_note_dialog()
			self.widget.setCursor(Qt.BusyCursor)
		SUBMIT_DENOISE = True#'qshot-dev' not in __file__
		if SUBMIT_DENOISE:
			self.submit_denoise()

##		if self._SHOW_MESSAGES and self.widget:
##			from qshot.qt import QtGui
##			QtGui.QMessageBox.information(self.widget, 'Done',
##			                              'Finished shoot on '+self.shot.code,
##			                              QtGui.QMessageBox.Ok)
		if self.callback:
			self.callback('info', 'Finished shoot on '+self.shot)
		self.saved = True

	# These three methods overlap: `FinishShoot._validate_take_status` (deprecated),
	# FinishShoot.set_take_status() and  set_take_status()
	def set_take_status(self):
		self.shoot_tasks[0].status = 'fin'
		for take in self.takes:
			if take.status in ('apr','ip'):
				take.status = 'Shoot Done'
			elif take.status in (None, '', 'wtg','rdy', 'hld')\
				and take.length_real > 0: # todo: Maybe auto-set to Omit if 0 frames
					if take.status	in ('', None):
						status = 'no status'
					elif take.status=='wtg':
						status = "status 'Waiting'"
					elif take.status=='rdy':
						status = "status 'Ready'"
					elif take.status=='hld':
						status = "status 'Stopped'"

					if self.show_question('take_status', takename=take.code,
					                     status=status, length=take.length_real):
						take.status = 'Shoot Done'



	def submit_denoise(self):
		from qshot.qt import QtGui, Qt
		# Solan 3 hack - Alvaro wanted to make the clipped denoise template default
		# Should have dbconfig for selecting template!
		tpl = r"\\smfile01\feature\solan3\footage\templates\solan3_denoise_template_J_OPS_clip_v001.nk"
		if self.show_message:
			#msg = self.show_message('submit_denoise')
			import qshot.gui.misc
			self.msg = qshot.gui.misc.showTextDialog(self.widget,
			                                         'Submitting denoise to Qube. Please wait...',
			                                         width=300, height=200)
			self.msg.show()
			QtGui.QApplication.processEvents()

		try:
			import qshot.sm.footage.move_takes as move_takes
			import qshot.apps.sm_raw_to_exr.denoise as raw2exr
			move_job = move_takes.submit_move_job(self.shot.projectname, self.shot.code)
			jobs = [move_job[0]['id']]

			for take in self.shot.takes:
				if take['status']=='omt':
					continue
				take = take.extract()
				print 'Submit %s' % take
				submitjobs = raw2exr.submit(take,
			                                dependencies=jobs[0],
			                                local_take=False,
				                            template = tpl,
			                                movejob_not_run=True)
				jobs.extend(submitjobs)

			if self._SHOW_MESSAGES:
				self.msg.hide()
				self.msg.deleteLater()
				self.show_message('done', shotname=self.shot.code,
			                      job_ids=', '.join(map(str, jobs)))
				self.widget.setCursor(Qt.ArrowCursor)

		except Exception as err:
			if self.widget and self._SHOW_MESSAGES:
				self.msg.hide()
				self.msg.deleteLater()
				import qshot.lib.debug
				qshot.lib.debug.show_stacktrace(self.widget, err,
				                                message = ('Finished shoot on %s, but failed to submit'
				                                           ' move/denoise jobs.') % (self.shot.code))
##				QtGui.QMessageBox.information(self.widget, 'Done',
##			                                  ('Finished shoot on %s, but failed to submit'
##			                                  ' move/denoise jobs.\n\n%s') % (self.shot.code, repr(err)),
##			                                  QtGui.QMessageBox.Ok)
				self.widget.setCursor(Qt.BusyCursor)
			if self.error_callback is not None:
				self.error_callback()
			raise type(err), err, sys.exc_info()[2]


	def create_task(self):
		import qshot.api.task as api_task
		self.shoot_tasks = [api_task.create(self.shot, 'shoot')]


	def validate_has_takes(self):
		if not self.takes:
			from qshot.qt import QtGui
			QtGui.QMessageBox.critical(self.widget, 'Error',
			        ('%s has no takes.\n'
			         'If this is correct, set the Shoot task to Omit.' % self.shot.code),
			         QtGui.QMessageBox.Ok)
			return False
		return True

	@qshot.catch_errors
	def _show_note_dialog(self):
		import qshot.entities.note.note_widgets as note_widgets
		dialog = note_widgets.CreateNoteDialog(self.widget, self.shot,
	                                           self.shoot_tasks[0])
		dialog.exec_()

	messages = {
	    'finish_shoot': {
	        'title': 'Finish Shoot',
	        'message': ('<h3>Finish Shoot:</h3><p>'
	                    'Do you want to finish shooting {shotname}? '
	                    'This will set the Shoot task to final on the shot, '
	                    'and set all takes (except omitted ones) to Final.<br><br>'
	                    'Please note that the takes will be sent to denoise immediately, '
	                    'so making any further changes to this shot must be avoided')},
	    'done': {
	        'title': 'Done',
	        'message': 'Finished shoot on {shotname}, and submitted move/denoise jobs {job_ids}'},

	    'take_status': {'title': 'Take status',
	                    'message': ("<h3>Take Status:</h3><p>"
	                                "Take '{takename}' has {status} but has {length} frames."
	                                "<br>Do you want to set its status to 'Shoot Done'?")},

		'done_but_qube_failed': {
	        'title': 'Done',
	        'message': ('Finished shoot on {shotname}, but failed'
	                    ' to submit move/denoise jobs.<br><br>{error}')},

	    'submit_denoise': {
	        'title': 'Submit to Qube',
	        'message': 'Submitting denoise jobs to Qube. Please wait....'},

	    'conform_error': {
	        'title': 'Conform',
	        'message': ('<h3>Conform</h3><p>'
			           'It looks like %i take%s %s not been conformed.<br><br>'
				       'You can ignore this message if you know for a fact that everything<br>'
				       'has been conformed, and you\'re certain that Qshot is wrong about this.<br><br>'
				       'Do you want to finish the shoot without conforming?')}
	}

	def show_question(self, what, **kwargs):
		if not self.widget:
			raise NotImplemented('show_question can only be used in gui mode')
		from qshot.qt import QtGui, Qt
		msg = self.messages[what]
		if kwargs:
			msg['title'] = msg['title'].format(**kwargs)
			msg['message'] = msg['message'].format(**kwargs)

		reply = QtGui.QMessageBox.question(self.widget, msg['title'], msg['message'],
		                                   QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
		                                   QtGui.QMessageBox.Yes)
		return reply == QtGui.QMessageBox.Yes


	def show_message(self, what, title='', message='', level='information',  **kwargs):
		from qshot.qt import QtGui, Qt
		box = getattr(QtGui.QMessageBox, level)
		if message:
			msg = {'title': title, 'message': message}
		else:
			msg = self.messages[what].copy()

		if kwargs:
			msg['title'] = msg['title'].format(**kwargs)
			msg['message'] = msg['message'].format(**kwargs)

		box(self.widget, msg['title'], msg['message'],  QtGui.QMessageBox.Ok)


	def _validate_conform(self, widget):
		not_conformed = []
		for t in self.takes:
			if t.retired or (not t.layer and not t.takenum):
				continue
			if needs_conform(t):
				not_conformed.append(t.code)
		if not_conformed and widget:
			message = self.messages['conform_error']['message'] % (len(not_conformed),
			                                                       ['','s'][len(not_conformed)>1],
			                                                       ['has','have'][len(not_conformed)>1])
			from qshot.qt import QtGui
			ask = QtGui.QMessageBox.question(self.widget,
			                                 self.messages['conform_error']['title'],
			                                 message,
			                                 QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
			                                 QtGui.QMessageBox.No)
			if ask == QtGui.QMessageBox.No:
				return False
		return True

	# These three methods overlap: `FinishShoot._validate_take_status` (deprecated),
	# FinishShoot.set_take_status() and  set_take_status()
	"""
	def _validate_take_status(self):
		# check statuses on takes
		other_statuses = []
		for t in self.takes:
			if t.retired or (not t.layer and not t.takenum):
				continue
			if t.status not in ('apr','rej','omt','Shoot Done','processing',
			                    'converted', 'denoised', 'cleanup', 'fin',):
			   ##and t.length_xsheet==0:
				status_name = self.status_codes.get(t.status, t.status)
				other_statuses.append((t.code, status_name))

		if other_statuses:
			# strict take status checking failed
			#has_have = ('has','have')][len(other_statuses)>1]
			if len(other_statuses)==1:
				message = '<b>{0}</b> has zero frames.<br>' % other_statuses[0].code
			else:
				codes = ', '.join([x[0].code for x in other_statuses])
				message = '<b>%s</b> have zero frames.' % codes

			# IT MAY NEED TO E RESCANNED FIRST, SO JUST FUCK THIS FOR NOW
			message += ('<br>Do you want to set these takes  shoot can\'t be finished unless all takes <br>'
				        'have status <i>Shoot Done, Rejected</i> or <i>Omit</i>')
			if self.widget:
				from qshot.qt import QtGui
				QtGui.QMessageBox.information(self.widget, 'Error', message,
				                              QtGui.QMessageBox.Ok)
			elif callback:
				self.callback('error', message)
			else:
				raise Exception(message)
			return False
		return True

	"""


class ApproveShoot(FinishShoot):
	def main(self):
		if not self.shoot_tasks:
			self.create_task()
		self.shoot_tasks[0].status = 'apr'
		self.saved = True

# These three methods overlap: `FinishShoot._validate_take_status` (deprecated),
# FinishShoot.set_take_status() and  set_take_status()
def set_take_status(take, status, shot=None, widget=None):
	"""Auto-set status on take. If Dragonframe scene folder exists,
	set it to Ready; or to In Progress if the folder contains frames."""
	changed_shot = None
	take = api.resolve('Take', take)
	if not isinstance(status, basestring):
		try:
			# maybe status class hould inherit unicode?
			status = status.get('code')
		except:
			pass

	if status in ('rdy','ip'):
		if not shot:
			shot = take.shots
			if shot:
				shot = shot[0]
		if shot:
			# This commits everything
			shoot_task = [t for t in shot.tasks if t.step=='shoot']
# todo: Create missing task
##			if not shoot_task:
##				import qshot.api.task as api_task
			if shoot_task and shoot_task[0].status in (None,'','wtg','rdy'):
				# todo: warn if hold or omit
				shoot_task[0].status = status
				changed_shot = True

	changed_status =  take.status != status
	take.status = status

	if widget and status=='apr':# and take.layer.startswith('anim'):
##		from qshot.qt import QtGui
##		#QtGui.QMessageBox.error(widget, 'Error',
##		#                        'Please use the Approve Shot button in Qtake',
##		#                        QtGui.QMessageBox.Ok)
##		message = 'Do you want to set the shoot task on the shot to approved as well?'
##		reply = QtGui.QMessageBox.information(widget, 'Animation approved', message,
##		                              QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
##		                              QtGui.QMessageBox.Yes)
##		if reply == QtGui.QMessageBox.Yes:
		changed_shot = approve_take(take)
	return changed_shot, changed_status




#228b status
def approve_take(take, widget=None, ask=True):
	from qshot.qt import QtGui
	#shot = api.resolve('Shot', shot, joinedload=['takes','tasks'])
	take = api.resolve('Take', take)
	shot = take.shots[0]
	if 'anim' not in take.layer:
		reply = QtGui.QMessageBox.warning(widget, 'Approving take',
		                           ("The Approval status should only be used on animation takes."),
		                        QtGui.QMessageBox.Ok)
		return False
	else:
		reply = QtGui.QMessageBox.warning(widget, 'Approving take',
		                        ("Do you want to approve this take?\n"
		                         "Doing this will also set the Shoot task to approved"),
		                        QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
		                        QtGui.QMessageBox.Yes)
		if reply==QtGui.QMessageBox.No:
			return False

	take.status = 'apr'

	shoot_tasks = [t for t in shot.tasks if t.step=='shoot']
	if shoot_tasks:
		shoot_tasks[0].status = 'apr'
		return True
	return None


##def __validate_conform(takes):
##	for t in takes:
##		if t.retired or (not t.layer and not t.takenum):
##					continue
##				if needs_conform(t):
##					not_conformed.append(t.code)
##	if not_conformed and widget:
##		message = ('It looks like %i take%s %s not been conformed. Please fix this.\n\n'
##	               'You can ignore this message if you know for a fact that everything\n'
##	               'has been conformed, and you\'re certain that Qshot is wrong about this.\n\n'
##	               'Do you want to finish the shoot without conforming?') % (len(not_conformed),
##	                                                     ['','s'][len(not_conformed)>1],
##	                                                     ['has','have'][len(not_conformed)>1])
##		from qshot.qt import QtGui
##		ask = QtGui.QMessageBox.question(self.widget, 'Conform', message,
##	                           QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
##	                           QtGui.QMessageBox.No)
##		if ask == QtGui.QMessageBox.No:
##			return False

def verify_take_status(take, new_status):
	pass

@qshot.catch_errors
def needs_conform(take):
	try:
		paths = take_paths.get_paths(take['projectname'], take['seqname'],
			                         take['shotname'],
			                         take['layer'], take['takenum'],
			                         local_shoot=take['local_shoot'])
		import qshot.programs.dragon.xml_read as xml_read
		data = xml_read.read(paths['xml'])
		return not all([x==y for x,y in data['edl']])
	except:
		return False


if __name__=='__main__':
	import qshot.lib.helpers as h
	print ' '.join(sys.argv)
	# export_audio -projectname solan2 -seqname q349.8 -overwrite True -skip_existing False
	# create_xsheets -projectname solan2 -seqname q002.0 -overwrite True
	what = sys.argv[1]
	kwargs = h.extract_sys_argv(sys.argv[2:])

	if what == 'export_audio':
		export_audio(**kwargs)
	elif what == 'create_xsheets':
		create_xsheets(**kwargs)
	else:
		_error_callback('Unknown arguments %s' %  what)

	raw_input('Done')