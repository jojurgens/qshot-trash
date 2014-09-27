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

from qshot import Path
import qshot.config as CONFIG
import qshot.programs.dragon.solan_audio as aud
import qshot.programs.dragon.create_take as crt
import qshot.programs.dragon.cuts as cuts
import qshot.programs.dragon.paths as take_paths
from qshot.sql.model import Shot

def error_callback(x):
	print x

def _too_bool(x):
	if x in ('0','False'):
		return False
	if x in ('1','True'):
		return True
	return x

def extract_sys_argv(lst, dct=None):
	'''Ugly hack to extract keyword arguments from commandline call. ::

	  >> $ hello.py -arg1 val1 -arg2 val2
	  {'arg1': 'val1', 'arg2': 'val2'}
	'''
	dct = dct or {}
	if len(lst)>1:
		y = 0
		for i in lst:
			if y>len(lst)-1:
				break
			key, value = lst[y], lst[y+1].strip()
			if key.startswith('-'):
				key = key[1:]
			if value.startswith('"'):
				value = value[1:-1]
			if value[0] in ('{', '[', '('):
				value = eval(value)
			elif value == 'True':
				value = True
			elif value == 'False':
				value = False
			elif all([x.isdigit() for x in value]):
				value = int(value)
			dct[key] = value
			y = y+2
	return dct

def create_xsheets(projectname, seqname, callback=None,
                   overwrite=False, _swallow=False):
	from qshot.sql.model import Shot
	shots = Shot.find(Shot.projectname==projectname,
	                  Shot.seqname==seqname,
	                  joinedload=['tasks'])
	cutlist = cuts.get_cutlist(projectname, seqname, shots=shots)

	cuts.print_table(cutlist)
	if overwrite in ('0','False'):
		overwrite = False
	if overwrite in ('1','True'):
		overwrite = True

	for cut in cutlist:
		paths = take_paths.get_paths(projectname, seqname, **cut)
		crt.create_xsheets(xsheet_path = paths['xsheet'],
		                  overwrite = overwrite,
		                  callback = callback,
		                  **cut)

	import qshot.api.task as api_task
	for s in shots:
		xtask = [t for t in s.tasks if t.step=='xsheet']
		if not xtask:
			api_task.create(s, 'xsheet', 'rdy', commit=False)
		else:
			if not xtask[0].status:
				xtask[0].status = 'rdy'

	Shot.commit()
	print 'Created %i xsheet takes' % len(cutlist)

	return paths['xsheet']


def create_xsheets_command(projectname, seqname, callback=None, bat=False):
	'''Build a commandline string to call ``create_xsheets``'''
	dragondir = Path(__file__).parent
	import qshot.programs.dragon.commands as dommand
	create_xsheets(projectname, seqname, callback)
##	#else:
##		dommand.create_xsheets(projectname, seqname, callback)
##	command = '{pyfile} create_xsheets -projectname {projectname} -seqname {seqname} {overwrite}'\
##        .format(pyfile=dragondir+'/commands.py',
##                projectname='solan2',
##                overwrite = ['','-overwrite True'][CONFIG.IS_DEV],
##                seqname=seqname)

##	print command
##	if bat:
##		bat = Path().tempfile(suffix='.bat').write(command)
##		bat.startfile()
##	return command


def get_missing_audio(projectname, seqname, cutlist=None, shots=None):
	missing = []
	if not shots:
		from qshot.sql.model import Shot
		shots = Shot.find(Shot.projectname==projectname,
		                  Shot.seqname==seqname,
		                  joinedload=['tasks'])
	cutlist = cuts.get_cutlist(projectname, seqname, shots=shots)
	for cut in cutlist:
		if not Path(cut['audio_shot']).exists():
			missing.append(cut['audio_shot'])
	return missing


def export_audio(projectname, seqname,
                 overwrite=False, skip_existing=False,
                 callback=None):

	aud.main(projectname, seqname,
	         overwrite=overwrite,
	         skip_existing=skip_existing,
	         callback=callback)

def export_audio_command(projectname, seqname, callback=None, bat=False):
	'''Build a commandline string to call ``export_audio``'''
	dragondir = Path(__file__).parent

	command = '{pyfile} export_audio -projectname {projectname} -seqname {seqname} {overwrite}'\
	    .format(pyfile=dragondir+'/commands.py',
	            projectname='solan2',
	            overwrite = ['','-overwrite True'][CONFIG.IS_DEV],
	            seqname=seqname)
	print command
	if bat:
		bat = Path().tempfile(suffix='.bat').write(command)
		bat.startfile()
	return command


def extract_args_from_shot(shot):
	"""Extracts the arguments required by CreateTakeGui from a shot"""
	import qshot.api._base as api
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


def export_audio_exception_message(widget, x):
	from qshot.qt import QtGui
	if isinstance(x, (OSError, WindowsError)):
		message = unicode(x)
	else:
		message = repr(x)


	from qshot.lib.error_handling import stacktrace
	stack = stacktrace(x)

	import qshot.programs.dragon.create_take_gui as crui
	crui.AngryBobby(widget, 'Fail fail fail', message, more_text='\n'.join(stack))


def finish_shoot(shot, widget=None):
	from qshot.qt import QtGui
	import qshot.api._base as api
	shot = api.resolve('Shot', shot, joinedload=['takes','tasks'])
	takes = shot.takes
	shoot_tasks = [t for t in shot.tasks if t.step=='shoot']

	not_conformed = []
	for t in takes:
		if not t.layer and not t.takenum:
			continue
		if needs_conform(t):
			not_conformed.append(t.code)
	if not_conformed and widget:
		message = ('It looks like %i take%s %s not been conformed. Please fix this.\n\n'
		           'You can ignore this message if you know for a fact that everything\n'
		           'is conformed, and you\'re certain that Qshot is wrong about this.\n\n'
		           'Do you want to finish the shoot without conforming?') % (len(not_conformed),
		                                                 ['','s'][len(not_conformed)>1],
		                                                 ['has','have'][len(not_conformed)>1])
		ask = QtGui.QMessageBox.question(widget, 'Conform', message,
							   QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
		                       QtGui.QMessageBox.No)
		if ask == QtGui.QMessageBox.No:
			return

	for t in takes:
		if not t.layer and not t.takenum: # planned takes hack
			continue
##		if t.status in (None,'','wtg','rdy'):
##			message = ('At least one take has no status or is  currently set to Ready. \n'
##			           'Please make sure all takes are set to In Progress, Approved, \n'
##			           'Rejected or Omit before continuing')
##			QtGui.QMessageBox.critical(widget, 'Status Error', message,
##			                           QtGui.QMessageBox.Ok)
##			return

		if t.status not in ('omt','rej'):
			t.status = 'Shoot Done'
	if shoot_tasks:
		shoot_tasks[0].status = 'fin'
	# do qube
	QtGui.QMessageBox.information(widget, 'Happy', 'Done', QtGui.QMessageBox.Ok)


def approve_take(take, widget=None):
	from qshot.qt import QtGui
	import qshot.api._base as api
	#shot = api.resolve('Shot', shot, joinedload=['takes','tasks'])
	take = api.resolve('Take', take)
	if 'anim' in take.layer:
		QtGui.QMessageBox.question(widget, 'Approving take',
		                           "Do you want to set the shot's Shoot task to approved as well?",
				                   QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
				                   QtGui.QMessageBox.Yes)
	shoot_tasks = [t for t in shot.tasks if t.step=='shoot']

	take.status = 'apr'
	if shoot_tasks:
		shoot_tasks[0].status = 'apr'



def needs_conform(take):
	paths = take_paths.get_paths(take['projectname'], take['seqname'],take['shotname'],
	                             take['layer'], take['takenum'])
	import qshot.programs.dragon.xml_read as xml_read
	data = xml_read.read(paths['xml'])
	return not all([x==y for x,y in data['edl']])



if __name__=='__main__':
	print ' '.join(sys.argv)
	# export_audio -projectname solan2 -seqname q349.8 -overwrite True -skip_existing False
	# create_xsheets -projectname solan2 -seqname q002.0 -overwrite True
	what = sys.argv[1]
	kwargs = extract_sys_argv(sys.argv[2:])

	if what == 'export_audio':
		export_audio(**kwargs)
	elif what == 'create_xsheets':
		create_xsheets(**kwargs)
	else:
		error_callback('Unknown arguments %s' %  what)

	raw_input('Done')