from __future__ import print_function
from qshot import Path
from qshot.qt import QtGui, QtCore, Qt
import render_page.render_reader as render_reader
from qshot.qsix import long
from qshot.qsix import map2

def assprobe(job_ids, copy_files=False):
	commands = []
	for job_id in job_ids:
		jobinfo = render_reader.get_jobinfo(job_ids[0])
		assdir = Path(jobinfo['destpath']).parent
		script = r'S:\pipeline\qscripts\qscripts\qscripts-dev\qscripts\apps\arnold\qArnold\ass_read\reader.py'
		if copy_files:
			command = (r'C:\python27\python.exe'
				       r' S:\pipeline\qscripts\qscripts\qscripts-dev\qscripts\apps\arnold\qArnold\ass_read\probe_and_copy.py'
				       ' "%s"') % assdir
		else:
			command = (r'C:\python27\python.exe'
			           r' S:\pipeline\qscripts\qscripts\qscripts-dev\qscripts\apps\arnold\qArnold\ass_read\reader.py'
			           ' 1 "%s"') % assdir
		print(command)
		commands.append(command)

	tempbat = Path().gettempdir() / 'poke_ass.bat'
	tempbat.write('\n'.join(commands))
	tempbat.startfile()
	return tempbat


def open_dir(what, jobinfo, widget=None):
	if isinstance(jobinfo, (list, tuple)):
		jobinfo = jobinfo[0]
	if isinstance(jobinfo, (int, long)):
		jobinfo = render_reader.get_jobinfo(jobinfo)
	path = jobinfo[what]
	if not path:
		if widget:
			QtGui.QMessageBox.warning(widget, 'Nope, sorry', "Couldn't figure out path")
		return
	else:
		path = Path(path)
		if not path.isdir():
			path = path.parent
		if not path.exists():
			if widget:
				QtGui.QMessageBox.warning(widget, 'Damnit', "Missing folder: %s" % path.fslash)
			return
		path.startfile()

def play(ids, widget=None):
	import render_page.qube._qb as qb
	exists = []
	missing = []
	jobs = qb.jobinfo(id=ids[:10], fields=['agenda'])

	for job in jobs:
		try:
			filepath = Path(job['agenda'][0]['resultpackage']['outputPaths'])
		except:
			continue
		if filepath.exists():
			exists.append(filepath.splitnum('#',join=True))
		else:
			missing.append(filepath)

	if exists:
		cmd = r'C:\qvisten_pipeline\programfiles\rv\bin\rv.exe %s' % ' '.join(exists)
		import subprocess
		subprocess.Popen(cmd)

	if missing and widget:
		QtGui.QMessageBox.information(widget, 'Qube',
                                      'Could not find\n' + '\n'.join(missing),
                                      QtGui.QMessageBox.Ok)
	return exists, missing

def override_status(jobs, status):
	job_ids = _job_ids(jobs)
	if len(job_ids)==1:
		statement = ("UPDATE Renderjob SET status_override='%s'"
		             " WHERE id=%s") % (status, job_ids[0])
	else:
		job_ids = ','.join(map2(str, job_ids))
		statement = ("UPDATE Renderjob SET status_override='%s'"
		             " WHERE id IN (%s)") % (status, job_ids)
	print(statement)
	import qshot.sql.helpers as sqh
	sqh._sq_exe(statement)

def copy_to_clipboard(what, jobs):
	if what in ('name', 'id'):
		separator = ' ' if what=='id' else '\n'
		values = [x[what] for x in jobs]
		text = separator.join(map2(str, values))
	else:
		data = []
		for job in jobs:
			jobinfo = render_reader.get_jobinfo(job['id'])
			data.append(jobinfo[what])
		text = '\n'.join(data)
	clipboard = QtGui.QApplication.clipboard()
	clipboard.setText(text)

def _job_ids(jobs):
	if not isinstance(jobs, (list, tuple)):
		job_ids = [jobs if isinstance(jobs, (int, long)) else jobs['id']]
	else:
		job_ids = [j if isinstance(j, (int, long)) else j['id'] for j in jobs]
	return job_ids
