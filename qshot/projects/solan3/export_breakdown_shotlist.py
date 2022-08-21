#!/usr/bin/python
# -*- coding: utf-8-*-
from __future__ import print_function
import os,sys
from qshot.qsix import unicode
sys.path.append('C:\qvisten_pipeline\qshot\qshot\projects\hakkebakke\scripts\export_breakdown_shotlist.pyw')
sys.path.append(os.path.dirname(__file__))


from qshot import Path

OUT_DIR = r"N:\solan3\documents\breakdown\breakdown_sheets"

def seq_entry(shot):
	seq = shot.sequence
	from .export_breakdown_shotlist_html import HEADER, SEQ_HEADER
	return SEQ_HEADER.format(seqname = seq.code,
	                         seqtitle = seq.title,
	                         seq_frames = seq.cut_duration,
	                         seq_seconds = seq.seconds)

def shot_entry(shot):
	from .export_breakdown_shotlist_html import SHOT
	puppets = [x for x in shot.assets if x.type.lower()=='char']

	if puppets:
		puppets = [x.shortname or x.code for x in puppets]
	birds = False
	for shitface in ('B-blue', 'B-red', 'B-green'):
		if shitface in puppets:
			puppets.pop(puppets.index(shitface))
			birds = True
	if birds:
		puppets.append('Birds')

	try:
		thumbnail = shot.thumbnail['thumbnail_path'] % 128
	except:
		thumbnail = ''
	return SHOT.format(code = shot.code,
	                   title = ' - '+unicode(shot.title) if shot.title else '',
	                   i = '',
	                   frames = shot.cut_duration,
	                   thumbnail = thumbnail,
	                   location = shot.location,
	                   puppets =  u' '.join(puppets))

def write(write_all=False):
	print('write', write_all)
	from qshot.sql.model import Shot
	from .export_breakdown_shotlist_html import HEADER
	new = []
	exist = []
	errors = []

	SHOTS = Shot.find(Shot.projectname=='solan3',
		              joinedload=['sequence','assets'])
	seqs = [s.sequence for s in SHOTS]
	seqs = sorted(set(seqs))
	if not write_all:
		new_seqs = []
		for q in seqs:
			if not Path(OUT_DIR, '%s.html' % q.code).exists():
				print(Path(OUT_DIR, '%s.html' % q.code))
				new_seqs.append(q)

	for seq in new_seqs:
		shots = seq.shots
		HTML = [HEADER]
		HTML.append(seq_entry(shots[0]))
		print('-'*80)
		print(seq)
		print([s.code for s in shots])
		hr = False
		X = 7
		BREAKS = 3
		for i, s in enumerate(shots):
			if i == 6:
				HTML.append('<HR style="page-break-after:always;">')
			elif i in (6+(X*1), 6+(X*2), 6+(X*3), 6+(X*4), 6+(X*6), 6+(X*6)):
				if i != len(shots)-1:
					HTML.append('<span style="page-break-after:always;"></span>')
					#HTML.append('<br>'*BREAKS)
			HTML.append(shot_entry(s))
			if i!=6:
				HTML[-1] += '<HR>'

		outfile = Path(OUT_DIR+'/%s.html' % seq.code)
		if not write_all:
			if Path(OUT_DIR+'/old/%s.html' % seq.code).exists():
				print('Already exists:',outfile.name)
				exist.append(outfile.name)
				continue
		print(outfile)
		print()
		try:
			outfile.write('\n\n'.join(HTML))
			new.append(outfile.name)
		except Exception as err:
			print(err)
			errors.append(outfile.name)

	return new, exist, errors


def gui(parent=None, standalone=True):
	folder = Path(OUT_DIR)
	def do_it(what):
		new, exist, errors = write(what)
		Path(OUT_DIR).startfile()

		if errors:
			QtGui.QMessageBox.warning(wid, 'Something went wrong',
			                          'Some files may be in use. Failed to write '+', '.join(errors),
			                          QtGui.QMessageBox.Ok)
		if not new and not errors:
			QtGui.QMessageBox.information(wid, 'Nothing to do',
		                                  'All files already exist',
		                                  QtGui.QMessageBox.Ok)
		elif new:
			QtGui.QMessageBox.information(wid, 'Happy monkey',
		                                  'Wrote %i files' % len(new),
		                                  QtGui.QMessageBox.Ok)


	from qshot.qt import QtCore, QtGui, set_windows_app_id
	import qshot.icons2 as qicons
	if standalone:
		app = QtGui.QApplication([])
		set_windows_app_id('Export Shotlist')
	wid = QtGui.QWidget(parent)
	wid.setWindowTitle("Export Shotlist")
	wid.setWindowIcon(qicons.shotgun.dlvr.QIcon)

	lay = QtGui.QVBoxLayout(wid)
	butt1 = QtGui.QPushButton('Write All')
	butt2 = QtGui.QPushButton('Write Missing')
	butt3 = QtGui.QPushButton('Open Folder')
	lay.addWidget(butt2)
	lay.addWidget(butt1)
	lay.addWidget(butt3)
	butt1.clicked[bool].connect(lambda x: do_it(True))
	butt2.clicked[bool].connect(lambda x: do_it(False))
	butt3.clicked[bool].connect(lambda x: folder.startfile())
	wid.show()
	if standalone:
		app.exec_()


if __name__=='__main__':
	import qshot
	gui()