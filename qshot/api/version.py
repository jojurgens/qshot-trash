import os
from sqlalchemy.sql.expression import _BinaryExpression
import qshot.config.tasks as _config_tasks

from qshot.config import default_projects
__all__ = ['get_path', 'sort_by_step']

def extract_edit_info(version, separator=''):
	from qshot.lib.edl import f2t
	data = dict(
	    code     = version.code,
	    v_in     = version.source_in,
	    v_out    = version.source_out,
	    tc_v_in  = f2t(version.source_in),
	    tc_v_out = f2t(version.source_out),
	    v_length = version.length
	)
	if 'shot' in version:
		v,s = version, version.shot
		data.update(dict(s_in        = s.cut_in,
		                 s_out       = s.cut_out,
		                 edit_in     = s.edit_in,
		                 edit_out    = s.edit_out,
		                 tc_edit_in  = f2t(s.edit_in or 0),
		                 tc_edit_out = f2t(s.edit_out or 0),
		                 tc_s_in     = f2t(s.cut_in or 0),
		                 tc_s_out    = f2t(s.cut_out or 0)))
		text = \
		    """{code}
Shot/Version Start: {s_in}/{v_in} - {tc_s_in} / {tc_v_in}
Shot/Version End:   {s_out}/{v_out} - {tc_s_out} / {tc_v_out}
Shot Edit In:       {edit_in} - {tc_edit_in}
Shot Edit Out:      {edit_out} - {tc_edit_out}""".format(**data)
		if v.length is not None \
		   and s.cut_duration is not None \
		   and v.length != s.cut_duration:
			text += '\n\tShot/Version Length: {0}/{1} - DIFFERENCE: {2}'.format(s.cut_duration, v.length,
			                                                                    (v.length-s.cut_duration))
		else:
			text += '\n\tLength: %s' % s.cut_duration
	else:
		text = \
		    """{code}
Version Start:  {v_in} - {tc_v_in}
Version End:    {v_out} - {tc_v_out}
Version Length: {v_length}""".format(**data)

	if separator:
		text += '\n'+separator*50
	return text

def _add_version_data(v):
	from qshot.lib.qpath import pathstr
	import qshot.lib.helpers as h
	def table_row(k, v):
		return ('<tr><td><b><font color="#808080">%s:</font></b></td><td>'
		        '<font color=#C0C0C0>%s</font></td></tr>') % (k, v)

	if v['size']:
		v['size'] = 'yyyy'+pathstr.size_pretty('', v['size'])


	summary_frames = [
	    table_row('Size',       v['size']),
	    table_row('Length',     v['length']),
	    table_row('Missing',    v['missing_frameranges'] or 0),
	    #table_row('Equal Length',      ('no','yes')[v.equal_length]),
	    #table_row('Overshoot',         ('no','yes')[v.overshoot is True])
	]
	v['summary_frames'] = '<table>%s</table>' % '\n'.join(summary_frames)

	summary_dates = [
	    table_row('Age', h.time_ago(v['newest']).replace(' ago','')),
	    table_row('Oldest', '%s' % v['oldest'].strftime('%b %d, %y')),
	    table_row('Newest', '%s' % v['newest'].strftime('%b %d, %y')),

	    ##	        table_row('Oldest frame', '%s (%s)'\
	    ##	                  % (v.oldest.strftime('%b %d, %y'), h.time_ago(v.oldest))),
	    ##	        table_row('Newest frame', '%s (%s)'\
	    ##	                  % (v.newest.strftime('%b %d, %y'), h.time_ago(v.newest))),
	    #table_row('Days',  v.days),
	    table_row('Range', '%s days' % v['age_difference']),
	]
	v['summary_dates'] = '<table>%s</table>' % '\n'.join(summary_dates)
	return v

def sort_by_step(versions, master_only=False):
	"""Sorts ``versions`` by step order (lowest to highest), then by date (oldest to newest).
	If `master_only`, only returns master versions."""
	by_step = {}
	for v in versions:
		if master_only and not v.master:
			continue
		if v.step:
			step = _config_tasks.STEPS3.get('Shot', step=v.step)
			by_step[(step, v.newest)] = v
	response = [by_step[x] for x in sorted(by_step.keys())]
	# return v
	return response

def duplicate_version(version, shot, commit=True):
	"""
	Duplicate of `api.duplicate.duplicate_version` and `api.version.duplicate_version`
	This function is used by *C:\qvisten_pipeline\qshot-dev\qshot\editorial\modify_shots.py*.
	It will be deprecated. With vengeance.
	"""
	from qshot.api._base import resolve
	from qshot.sql.model import Version
	version = resolve('Version', version)
	shot    = resolve('Shot', shot)

	new_version = Version(version.code+'_duplicate')
	for c in Version.columns(relationships=False):
		if c not in Version._duplicate['exclude']:
			new_version[c] = version[c]

	new_version.code = version.code+'_duplicate'
	new_version.shot = shot
	new_version.project = shot.project
	new_version.sequence = shot.sequence

	if commit:
		new_version.commit()
	return new_version


