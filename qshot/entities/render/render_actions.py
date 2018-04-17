from qshot import Path
from qshot.qt import QtGui, QtCore, Qt
import qb
import qshot.entities.render.render_reader as render_reader


def open_dir(what, jobinfo, widget=None):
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
	#if isinstance(jobinfo, (int, long)):
	#	jobinfo = render_reader.get_jobinfo(jobinfo)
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