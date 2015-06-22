#!/usr/bin/python
# -*- coding: utf-8-*-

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
          <td colspan=2>
                  {notes}
                  {anim}
                  {camera}
                  {rig}
                  {set}
                  {vfx}
                </td>
          <td  valign=top  id="puppets_location"> {location}<br/>
            {puppets} </td>
        </tr>
      </table></td>
  </tr>
</table>
"""

from qshot import Path

def seq_entry(shot):
	seq = shot.sequence
	return SEQ_HEADER.format(seqname = seq.code,
	                         seqtitle = seq.title,
	                         seq_frames = seq.cut_duration,
	                         seq_seconds = seq.seconds)

def shot_entry(shot):
	puppets = shot.sm_puppet or []
	if puppets:
		puppets = puppets.split('\n')
		puppets = map(get_shortname, puppets)

	notes, anim, camera, rig, set, vfx = '','','','','',''
	if shot.sm_anim:
		anim = '<b>Anim:</b> '+shot.sm_anim + '<br>'
	if shot.sm_camera:
		camera = '<b>Camera:</b> '+shot.sm_camera + '<br>'
	if shot.sm_notes:
		notes = '<b>Notes:</b> '+shot.sm_notes + '<br>'
	if shot.sm_rig:
		rig = '<b>Rig:</b> '+shot.sm_rig + '<br>'
	if shot.sm_set:
		set = '<b>Set:</b> '+shot.sm_set + '<br>'
	if shot.sm_vfx:
		vfx = '<b>Set:</b> '+shot.sm_vfx + '<br>'

	return SHOT.format(code = shot.code,
	                   title = unicode(shot.title),
	                   i = '',
	                   notes=notes, anim=anim, camera=camera, rig=rig, set=set, vfx=vfx,
	                   frames = shot.cut_duration,
	                   thumbnail = shot.thumbnail['thumbnail_path'] % 128,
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
		return code[:4].capitalize()

OUT_DIR = "C:/qvisten_pipeline/shotlist_printout"
def write():
	from qshot.sql.model import Shot
	new = []
	exist = []
	errors = []

	SHOTS = Shot.find(Shot.projectname=='solan2',
		              Shot.title!=None,
		              joinedload='sequence')
	seqs = [s.sequence for s in SHOTS]
	seqs = sorted(set(seqs))

	HTML = []
	for seq in seqs:
		shots = seq.shots
		HTML.append(HEADER)
		HTML.append(seq_entry(shots[0]))
		print '-'*80
		print seq
		print [s.code for s in shots]
		hr = False
		for i, s in enumerate(shots):
			HTML.append(shot_entry(s))
			if i!=6:
				HTML[-1] += '<HR>'

	outfile = Path(OUT_DIR+'/shotlist_all.html')
	outfile.write('\n\n'.join(HTML))
	outfile.startfile()

	return new, exist, errors

if __name__=='__main__':
	write()