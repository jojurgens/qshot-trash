import os
import qshot.lib.helpers as h
import qshot.entities.version.version as _version


def CODE(v):
	code = v.code.split(v.step)[-1].replace('-fullres','')
	if '_render-' in code:
		code = code.split('_render-')[-1]
	if code.startswith('_'):
		code = code[1:]
	return code


def get_version_summary(version, all_versions=None):
	if version is None:
		return ''
	code = CODE(version)
	#version_name = code.split('-')[-1]
	step = version.step
	status = version.status
	if status is None:
		status = ''
	elif status not in ('','ok'):
		#status = ('<img src="file:///S:/pipeline/qscripts/qscripts_jj2/qscripts/packages/gui/resources/icons/firebug_16.png">'
		#          '<font color=yellow>(%s)</font>' % status)
		status = (' <font color=yellow>(%s)</font>' % status)

	if version.missing_frameranges:
		status = ('- <font color=red>Missing frames</font>')

	#if version.modified:
	newest_str = version.newest#.str#strftime("%Y-%m-%d %H:%M")
	newest_age = h.time_ago(version.newest, '')
	basename = os.path.basename(version.path_base).split('.%')[0]
##	#else:
##	#	newest_str, newest_age = '', ''
##
##
####	if version._versions: # todo: fix or decrepate
####		older_versions = ' (%i older versions)' % count(version.versions)
####	else:
##	older_versions = ''
##

	if code.startswith('-'):
		code = code[1:]
	# TODO: show step if mixed steps -  (%(step)s)
	html = [('<b>%(code)s</b> %(status)s - <font color=LightBlue>%(basename)s</font>') % locals()]

##	version_names = ['v001','v002','v003','v004']
##
##	#if version.step in ('light','render')\
##	#   or len(version_names):

	#reload(page)
	import qshot.entities.version.page as _page # avoid circular dependency
	datatata = _page.extract_version_data(version)

	html.append('<table width=200><tr>')
	html.append('<td width=130>{summary_dates}</td> <td width=150>{summary_frames}</td>'.format(**datatata))
	html.append('</table>')

	if all_versions and len(all_versions)>1:
		if 's013' in version.code:
			123
		other_versions = _version.other_versions(all_versions, version)
		if other_versions:
			html.append('<br><b><font color="#808080">Other versions:</font></b> %s' \
			            % (', '.join([CODE(v) for v in other_versions])))

	return '\n'.join(html)




##	if version.step in ('light','render'):
##		if version.passes:
##			html.append('<tr><td><b>Passes:</b></td><td>%s</td></tr>' \
##		                % ', '.join(version.passes))
##		else:
##			html.append('<tr><td><b>Passes:</b></td><td>None</td></tr>')
##
##		if version.id_passes:
##			html.append('<tr><td><b>Id Passes:</b></td><td>%s</td></tr>' \
##		                % ', '.join(version.id_passes))
##		else:
##			html.append('<tr><td><b>Id Passes:</b></td><td>None</td></tr>')
##
##		if version.passes:
##	html.append('<tr><td><b>File Types:</b></td><td>%s</td></tr>' \
##                % ', '.join(version.passes['beauty'].keys()))

##	if len(version_names) > 1:
##		html.append('<tr><td><b>Older Versions:</b></td><td>%s</td></tr>' \
##	        % '<br>'.join([v for v in version_names[1:]]))
##	html.append('</table>')

	#html += '<br><br><pre>%s</pre>' % pprint.pformat(version)