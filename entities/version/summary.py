import os
#from qshot import Path
import qshot.lib.helpers as h
import qshot.entities.version.version as _version
import qshot.lib.qpath.pathstr as pathstr
import qshot.config
_WHITE = qshot.config.SCHEME=='white'


def CODE(version):
	return version['code']
##	filename = os.path.basename(version['path_full'])
##	shotname = ''
##	if version['project']['code'] in ('pelle2','solan'):
##		if (filename[0], filename[7])==('q','s'):
##			shotname = filename[:13]+'_'
##
##	if version['step']=='anim':
##		return shotname+'anim_v001'
##	elif version['step'] in ('render', 'light', 'comp'):
##		return shotname+version['step'] + '_' + version['parent'].split('/')[-1]
##
##	return 'version name'
##
####	code = version['code'].split(version['step'])[-1].replace('-fullres','')
####	if '_render-' in code:
####		code = code.split('_render-')[-1]
####	if code.startswith('_'):
####		code = code[1:]
##	return code


def get_version_summary(version, all_versions=None):
	#if version is None:
	#	return ''
	code = version['code']
	if version['projectname'] != 'rulletrappen':
		#in ('pelle2','solan','big_buck_bunny','kongsberg'):
		code = version['code']
	else:
		code = version['code'] + 'X'

	#version_name = code.split('-')[-1]
	step = version['step']
	status = version['status']
	errors = ''
	if status is None:
		status = ''
	elif status not in ('','ok'):
		#status = ('<img src="file:///S:/pipeline/qscripts/qscripts_jj2/qscripts/packages/gui/resources/icons/firebug_16.png">'
		#          '<font color=yellow>(%s)</font>' % status)
		status = (' <font color=yellow>(%s)</font>' % status)

	if version['missing_frameranges']:
		errors = ('<font color=red>Missing frames</font>')

	#if version['modified:
	newest_str = version['newest']#.str#strftime("%Y-%m-%d %H:%M")
	newest_age = h.time_ago(version['newest'], '')
	basename = os.path.basename(version['path_base']).split('.%')[0]
##	#else:
##	#	newest_str, newest_age = '', ''
##
##
####	if version['_versions: # todo: fix or decrepate
####		older_versions = ' (%i older versions)' % count(version['versions)
####	else:
##	older_versions = ''
##

	if code.startswith('-'):
		code = code[1:]
	# TODO: show step if mixed steps -  (%(step)s)
	#KODE = version['code']
	#NAME=version['name']
	#html = [('<font color=LightBlue>{code}</font>{status} {KODE} - {NAME}').format(**locals())]
	title_color = ('lightBlue','blue')[_WHITE]
	html = [('<font color={title_color}>{code}</font>{status}').format(**locals())]
	if errors:
		html.append(errors)

##	version_names = ['v001','v002','v003','v004']
##
##	#if version['step in ('light','render')\
##	#   or len(version_names):

##	#reload(page)
##	import qshot.entities.version.page.version_page as version_page # avoid circular dependency
##	datatata = version_page.extract_version_data(version)

	html.append('<table width=200><tr>')
	html.append('<td width=90>%s</td>' '<td width=150>%s</td>'\
	            % (get_summary_frames(version), get_summary_dates(version)))
	html.append('</table>')

##	if all_versions and len(all_versions)>1:
##		other_versions = _version.other_versions(all_versions, version)
##		if other_versions:
##			text_color = ('#808080','darkGrey')[_WHITE]
##			html.append('<br><b><font color="%s">Other versions:</font></b> %s' \
##			            % (text_color, (', '.join([CODE(v) for v in other_versions]))))

	return '\n'.join(html)



def table_row(k, v, colors=True):
	if colors:
		return ('<tr><td><b><font color="#808080">%s:</font></b></td>'
		        '<td><font color=#C0C0C0>%s</font></td></tr>') % (k, v)
	else:
		return ('<tr><td><b>%s:</b></td>'
		        '<td>%s</td></tr>') % (k, v)


def size_pretty(path, size=None, round_kb=0, round_mb=0, round_gb=1):
	'''Returns file size formatted as ``14kb``, ``2mb``, etc.'''
	size = size and size or os_path.getsize(path)
	suffixes = [("bytes",2**10), ("kb",2**20), ("mb",2**30), ("gb",2**40), ("tb",2**50)]
	rounds_ = {'kb': round_kb, 'mb': round_mb, 'gb': round_gb}
	for suf, lim in suffixes:
		if size > lim:
			continue
		else:
			calculated_size = size/float(lim/2**10)
			round_ = rounds_[suf]
			if rounds_[suf]==0:
				return int(calculated_size).__str__()+' '+suf
			return round(calculated_size,round_).__str__()+' '+suf


def get_summary_frames(v):
	#if v['size']:
	size = size_pretty('', v['size'])
##		splat = size.split(' ')
##		if splat[1] == 'gb':
##			splot = splat[0].split('.')
##			if len(sp
##
##		size = int(size.split(' ')[0]),

	#size = pathstr.size_pretty('', v['size'])
	summary_frames = [
	        table_row('Size',       size),
	        table_row('Length',     v['length']),
	        table_row('Missing',    v['missing_frameranges'] or 0),
	        #table_row('Equal Length',      ('no','yes')[v.equal_length]),
	        #table_row('Overshoot',         ('no','yes')[v.overshoot is True])
	]
	summary_frames = '<table>%s</table>' % '\n'.join(summary_frames)
	return summary_frames



def get_summary_dates(v):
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
	summary_dates = '<table>%s</table>' % '\n'.join(summary_dates)
	return summary_dates


def get_summary_dates2(v):
	summary_dates = [
	        table_row('Age', h.time_ago(v['newest']).replace(' ago',''), False),
	        table_row('Oldest', '%s' % v['oldest'].strftime('%b %d, %y'), False),
	        table_row('Newest', '%s' % v['newest'].strftime('%b %d, %y'), False),

##	        table_row('Oldest frame', '%s (%s)'\
##	                  % (v.oldest.strftime('%b %d, %y'), h.time_ago(v.oldest))),
##	        table_row('Newest frame', '%s (%s)'\
##	                  % (v.newest.strftime('%b %d, %y'), h.time_ago(v.newest))),
	        #table_row('Days',  v.days),
	        #table_row('TimeRange', '%s days' % v['age_difference'], False),
	        ]
	summary_dates = '<table>%s</table>' % '\n'.join(summary_dates)
	return summary_dates

##	if version['step in ('light','render'):
##		if version['passes:
##			html.append('<tr><td><b>Passes:</b></td><td>%s</td></tr>' \
##		                % ', '.join(version['passes))
##		else:
##			html.append('<tr><td><b>Passes:</b></td><td>None</td></tr>')
##
##		if version['id_passes:
##			html.append('<tr><td><b>Id Passes:</b></td><td>%s</td></tr>' \
##		                % ', '.join(version['id_passes))
##		else:
##			html.append('<tr><td><b>Id Passes:</b></td><td>None</td></tr>')
##
##		if version['passes:
##	html.append('<tr><td><b>File Types:</b></td><td>%s</td></tr>' \
##                % ', '.join(version['passes['beauty'].keys()))

##	if len(version_names) > 1:
##		html.append('<tr><td><b>Older Versions:</b></td><td>%s</td></tr>' \
##	        % '<br>'.join([v for v in version_names[1:]]))
##	html.append('</table>')

	#html += '<br><br><pre>%s</pre>' % pprint.pformat(version)



def get_tooltip(task):
	if not task:
		return ''
	data = task.copy()


	#data['imageWidth'] = 0#self.imageWidth > 100 and self.imageWidth or 100
	data['summary_dates'] = data['_html_summary_dates']\
	    .replace('</font>','')\
	    .replace('<font color="#808080">','')\
	    .replace('<font color=#C0C0C0>','')

	#summary_dates = get_summary_dates2(data)

	data['summary_frames'] = data['_html_summary_frames']\
	    .replace('</font>','')\
	    .replace('<font color="#808080">','')\
	    .replace('<font color=#C0C0C0>','')


	data.update({
	    'title_width': 100,
	    'td': '<td>',
	    'tdr': '<td align=right>',
	    '/td': '</td>',
	    'tr': '<tr>',
	    '/tr': '</tr>',
	    'f': '<strong>',
	    '/f': '</strong>',
	    'icon_url_status': '',
	    #'size': size_pretty('', data['size']),
	    'age': h.time_ago(data['newest']).replace(' ago',''),
	    'oldest': data['oldest'].strftime('%b %d, %y'),
	    'newest': data['oldest'].strftime('%b %d, %y'),
	    'filetypes': ', '.join(data['filetypes']),
	    'render_passes': ', '.join(data['render_passes']),
	    'path': ('%s/%s'%(data['path_root'],data['path_base'])).replace('footage/','footage\n/'),
	    #'summary_dates': get_summary_dates2(data)
	})
##
##	        table_row('Age', h.time_ago(v['newest']).replace(' ago',''), False),
##	        table_row('Oldest', '%s' % v['oldest'].strftime('%b %d, %y'), False),
##	        table_row('Newest', '%s' % v['newest'].strftime('%b %d, %y'), False),

	html = u'''
	    <table border="0" >
	        <tr>
	          <!-- TITLE -->
	          <td valign ="top" colspan=2>
	              <!-- <img src="[ icon_url_status " width="14" height="14" />
	              {status}-->
	              <strong><font size="+1">{code}</strong></font>
	          </td>
	        </tr>
	        <tr><td valign=top>
	            <table border=0>
	                <tr><td>
	                    <!--{tr}{tdr}{f}Step: </strong>{/f}{/td}{td} {step}{/td}{/tr}
	                    {tr}{tdr}{f}Status: </strong>{/f}{/td}{td} {status}{/td}{/tr}-->

	                    {tr}{tdr}{f}Age: </strong>{/f}{/td}{td} {age}{/td}{/tr}
	                    {tr}{tdr}{f}Newest: </strong>{/f}{/td}{td} {newest}{/td}{/tr}
	                    {tr}{tdr}{f}Oldest: </strong>{/f}{/td}{td} {oldest}{/td}{/tr}

	                    <tr><td></td><td></td></tr>
	                    {tr}{tdr}{f}Length: </strong>{/f}{/td}{td} {length}{/td}{/tr}
	                    {tr}{tdr}{f}In/Out: </strong>{/f}{/td}{td} {source_in}/{source_out}{/td}{/tr}
	                    {tr}{tdr}{f}Size: </strong>{/f}{/td}{td} {size}{/td}{/tr}
	                    {tr}{tdr}{f}File Types: </strong>{/f}{/td}{td} {filetypes}{/td}{/tr}
	                    {tr}{tdr}{f}Passes: </strong>{/f}{/td}{td} {render_passes}{/td}{/tr}

	                </td><td>
	                <!--
	                <table border=0>
	                    {tr}{tdr}{f}Dates: </strong>{/f}{/td}{td} {summary_dates}{/td}{/tr}
	                    {tr}{tdr}{f}Frames: </strong>{/f}{/td}{td} {summary_frames}{/td}{/tr}
	                </table>
	                -->
	            </td></tr>
	        </table>
	    </table>
	    <!--{f}Path: </strong>{/f} {path}-->
	'''.format(**data)
	return html