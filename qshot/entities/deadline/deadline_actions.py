from __future__ import print_function
import os
from qshot import Path
from qshot.qt import QtGui, QtCore, Qt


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

def play(jobs, widget=None):
	# hack a doodle dey
	job = jobs[0]
	return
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

def copy_to_clipboard(what, jobs):
	if what in ('name', 'id'):
		separator = ' ' if what=='_id' else '\n'
		values = [x[what] for x in jobs]
		text = separator.join(map(str, values))
	else:
		data = []
		for job in jobs:
			text = job[what]
			if what=='OutDir':
				text = os.path.normpath(text)
				if os.name=='nt' and text[0]=='\\' and text[1]!='\\':
					text = '\\'+text
			data.append(text)
		text = '\n'.join(data)
	clipboard = QtGui.QApplication.clipboard()
	clipboard.setText(text)
