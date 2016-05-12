#!/usr/bin/python
# -*- coding: utf-8-*-
import os,sys
# ------------------------------------------------------------------------------
if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------

HEADER = """
<!DOCTYPE html PUBLIC "-//W3C//DTD XHTML 1.0 Transitional//EN" "http://www.w3.org/TR/xhtml1/DTD/xhtml1-transitional.dtd">
<html xmlns="http://www.w3.org/1999/xhtml">
<head>
<meta http-equiv="Content-Type" content="text/html; charset=utf-8" />
<title>Untitled Document</title>
<style type="text/css">
body {
	font-family:Arial, Geneva, sans-serif;
}
#seqname {
	font-size:24px;
	font-weight: 200
}
#seq_length {
	font-size:16px;
	text-align:right;
}
 # shotname {
 font-size: 18px;
}
#puppets_location {
	text-align:right;
	font-size:12px;
}
</style>
</head>

<body>
"""

SEQ_HEADER = u"""
<table width="100%" border="0">
  <tr>
    <td valign=right id="seqname"><strong> {seqname} - {seqtitle}
      </h2>
      </strong></td>
    <td id="seq_length" valign=bottom>{seq_frames} f / {seq_seconds} sec</td>
  </tr>
</table>
<p>&nbsp;</p>
"""

SHOT = u"""
<table width="100%" height="100" border="0"  style="font-family:Arial, Geneva, sans-serif; font-size:14px; ">
  <tr>
    <td width="136"><table width="100%" border="0">
        <tr>
          <td id="shotname" colspan=3><strong> {code} </strong> - {title} {i}</td>
          <td width="205" style="text-align:right;"><strong> {frames} f</strong></td>
        </tr>
        <tr>
          <td width="225"valign top><br />
            <img src="file:///{thumbnail}" width="128" height="72" /></td>
          <td colspan=2></td>
          <td  valign=top  id="puppets_location"> {location}<br/>
            {puppets} </td>
        </tr>
      </table></td>
  </tr>
</table>
"""

from qshot import Path

OUT_DIR = r"N:\hakkebakke\documents\breakdown\print_shotlists"

def seq_entry(shot):
	seq = shot.sequence
	return SEQ_HEADER.format(seqname = seq.code,
	                         seqtitle = seq.title,
	                         seq_frames = seq.cut_duration,
	                         seq_seconds = seq.seconds)

def shot_entry(shot):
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
	                   title = unicode(shot.title),
	                   i = '',
	                   frames = shot.cut_duration,
	                   thumbnail = thumbnail,
	                   location = shot.location,
	                   puppets =  u' '.join(puppets))

def get_shortname(code):
	code = code.lower()
	if 'kleppvold' in code:
		return 'Kl'
	elif 'olram' in code:
		return u'Sl'
	elif 'reodor' in code:
		return u'Re'
	elif 'friman' in code:
		return u'Pl'
	elif 'snerk' in code:
		return u'Sn'
	elif 'postmann' in code:
		return u'Postmann'
	else:
		return code[:2].capitalize()

def write(write_all=False):
	from qshot.sql.model import Shot
	new = []
	exist = []
	errors = []

	SHOTS = Shot.find(Shot.projectname=='hakkebakke',
	                  Shot.seqname.notin_(['q349.8','q349.9','q349.9']),
		              joinedload=['sequence','assets'])
	seqs = [s.sequence for s in SHOTS]
	seqs = sorted(set(seqs))
	if not write_all:
		new_seqs = []
		for q in seqs:
			if not Path(OUT_DIR+'/old/%s.html' % q.code).exists():
				new_seqs.append(q)

		#seqs = [q for q in seqs if not Path(OUT_DIR+'%s.html' % q.code).exists()]

##	shots_by_seq = {}


##	for q in seqs:
##		shots
##		shots_by_seq.setdefault(q.seqname, [])
##		shots_by_seq[s.seqname].append(s)

	for seq in seqs:
		shots = seq.shots
		HTML = [HEADER]
		HTML.append(seq_entry(shots[0]))
		print '-'*80
		print seq
		print [s.code for s in shots]
		hr = False
		for i, s in enumerate(shots):
			if i == 6:
				HTML.append('<HR style="page-break-after:always;">')
			elif i in (6+(7*1), 6+(7*2), 6+(7*3), 6+(7*4), 6+(7*6), 6+(7*6)):
				if i != len(shots)-1:
					HTML.append('<span style="page-break-after:always;"></span>')
			HTML.append(shot_entry(s))
			if i!=6:
				HTML[-1] += '<HR>'

		outfile = Path(OUT_DIR+'/%s.html' % seq.code)
		if not write_all:
			if Path(OUT_DIR+'/old/%s.html' % seq.code).exists():
				print 'Already exists:',outfile.name
				exist.append(outfile.name)
				continue
		print outfile
		print
		try:
			outfile.write('\n\n'.join(HTML))
			new.append(outfile.name)
		except Exception as err:
			print err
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
		qapp = QtGui.QApplication([])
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
		qapp.exec_()


if __name__=='__main__':
	import qshot
	qshot.attach_rollbar()
	gui()