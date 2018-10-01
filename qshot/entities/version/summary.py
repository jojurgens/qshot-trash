import os
os_path_getsize = os.path.getsize
#from qshot import Path
import qshot.lib.helpers as h
import qshot.entities.version.version as _version
import qshot.lib.qpath.pathstr as pathstr
import qshot.config
import qshot.configg.gui


def get_version_summary(version, all_versions=None):
	'''get_version_summary() is used by the Shot page. get_version_summary2() is
	used by the Version page, and by the tooltips on summaries in the Shot page.
	Gonna clean this up soon enough.'''
	#if version is None:
	#	return ''
	code = version['code']
	if version['projectname'] != 'rulletrappen':
		#in ('pelle2','solan','big_buck_bunny','kongsberg'):
		code = version['code']
	else:
		code = version['code']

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

	newest_str = version['newest']#.str#strftime("%Y-%m-%d %H:%M")
	newest_age = h.time_ago(version['newest'], '')
	basename = os.path.basename(version['path_base']).split('.%')[0]

	if code.startswith('-'):
		code = code[1:]
	# TODO: show step if mixed steps -  (%(step)s)
	#KODE = version['code']
	#NAME=version['name']
	#html = [('<font color=LightBlue>{code}</font>{status} {KODE} - {NAME}').format(**locals())]
	title_color = ('lightBlue','blue')[qshot.configg.gui.SCHEME=='light']
	if version.get(qshot.C.VERSION_HACK_this_is_the_step_we_want) is False:
		title_color = 'grey'
	html = [('<font color={title_color}>{code}</font>{status}').format(**locals())]
	if errors:
		html.append(errors)

	html.append('<table width=200><tr>')
	try:
		html.append('<td width=90>%s</td>' '<td width=150>%s</td>'\
			        % (get_summary_frames(version), get_summary_dates(version)))
	except Exception as err:
		print err
	html.append('</table>')

	return '\n'.join(html)



def get_version_summary2(v):
	'''get_version_summary() is used by the Shot page. get_version_summary2() is
	used by the Version page, and by the tooltips on summaries in the Shot page.
	Gonna clean this up soon enough.'''
	def table_row(k, v):
		return ('<tr><td><b><font color="#808080">%s:</font></b></td><td>'
	            '<font color=#C0C0C0>%s</font></td></tr>') % (k, v)

	size_pretty = ''
	if v['size']:
		size_pretty = pathstr.size_pretty('', v['size'])


	v['_html_summary_data'] = {
	    'age': h.time_ago(v['newest']).replace(' ago','')
	}

	summary_frames = [
                table_row('Length',     v['length']),
                table_row('Size',       size_pretty),
                table_row('Missing',    v['missing_frameranges'] or 0)
        ]
	v['_html_summary_frames'] = '<table>%s</table>' % '\n'.join(summary_frames)


	newest = oldest = 'ERROR'
	if v['oldest']:
		oldest = v['oldest'].strftime('%b %d, %y')
	if v['newest']:
		newest = v['newest'].strftime('%b %d, %y')
	summary_dates = [
                table_row('Age', v['_html_summary_data']['age']),
                table_row('Oldest', '%s' % oldest),
                table_row('Newest', '%s' % newest)]
	v['_html_summary_dates'] = '<table>%s</table>' % '\n'.join(summary_dates)

	return v


def table_row(k, v, colors=True, grey=False):
	if grey:
		return ('<tr><td><font color="grey">%s:</font></td>'
		        '<td><font color=grey>%s</font></td></tr>') % (k, v)
	elif colors:
		return ('<tr><td><b><font color="#808080">%s:</font></b></td>'
		        '<td><font color=#C0C0C0>%s</font></td></tr>') % (k, v)
	else:
		return ('<tr><td><b>%s:</b></td>'
		        '<td>%s</td></tr>') % (k, v)


def size_pretty(path, size=None, round_kb=0, round_mb=0, round_gb=1):
	'''Returns file size formatted as ``14kb``, ``2mb``, etc.'''
	if not size:
		return ''
	#size = size and size or os_path_getsize(path)
	suffixes = [("bytes",2**10), ("kb",2**20), ("mb",2**30), ("gb",2**40), ("tb",2**50)]
	rounds_ = {'bytes': 0, 'kb': round_kb, 'mb': round_mb, 'gb': round_gb}
	for suf, lim in suffixes:
		if size > lim:
			continue
		else:
			calculated_size = size / float(lim/2**10)
			round_ = rounds_[suf]
			if rounds_[suf]==0:
				return int(calculated_size).__str__()+' '+suf
			return round(calculated_size, round_).__str__()+' '+suf


def get_summary_frames(v):
	# used by shotlist Version summmary cell
	size = size_pretty('', v['size'])
	grey = not v.get(qshot.C.VERSION_HACK_this_is_the_step_we_want)
	summary_frames = [
	        table_row('Size',       size, grey=grey),
	        table_row('Length',     v['length'], grey=grey),
	        table_row('Missing',    v['missing_frameranges'] or 0, grey=grey)
	]
	summary_frames = '<table>%s</table>' % '\n'.join(summary_frames)
	return summary_frames



def get_summary_dates(v):
	grey = not v.get(qshot.C.VERSION_HACK_this_is_the_step_we_want)
	summary_dates = [
	        table_row('Age', h.time_ago(v['newest']).replace(' ago',''), grey=grey),
	        table_row('Oldest', '%s' % v['oldest'].strftime('%b %d, %y'), grey=grey),
	        table_row('Newest', '%s' % v['newest'].strftime('%b %d, %y'), grey=grey),
	        table_row('Range', '%s s' % v['days'], grey=grey),
	        ]
	summary_dates = '<table>%s</table>' % '\n'.join(summary_dates)
	return summary_dates


##def get_summary_dates2(v):
##	summary_dates = [
##	        table_row('Age', h.time_ago(v['newest']).replace(' ago',''), False),
##	        table_row('Oldest', '%s' % v['oldest'].strftime('%b %d, %y'), False),
##	        table_row('Newest', '%s' % v['newest'].strftime('%b %d, %y'), False)]
##	summary_dates = '<table>%s</table>' % '\n'.join(summary_dates)
##	return summary_dates



def get_tooltip(task):
	if not task:
		return ''
	data = task.copy()


	#data['imageWidth'] = 0#self.imageWidth > 100 and self.imageWidth or 100
	#if '_html_summary_dates' in data:
	data['summary_dates'] = data['_html_summary_dates']\
        .replace('</font>','')\
        .replace('<font color="#808080">','')\
        .replace('<font color=#C0C0C0>','')

	data['summary_frames'] = data['_html_summary_frames']\
	    .replace('</font>','')\
	    .replace('<font color="#808080">','')\
	    .replace('<font color=#C0C0C0>','')


	if 'filetypes' not in data:
		data['filetypes'] = data['_filetypes'].split(',') if data['_filetypes'] else ''
	if 'render_passes' not in data:
		data['render_passes'] = data['_render_passes'].split(',') if data['_render_passes'] else ''
	data.update({
	    'title_width': 100,
	    'td':  '<td>',
	    'tdr': '<td align=right>',
	    '/td': '</td>',
	    'tr':  '<tr>',
	    '/tr': '</tr>',
	    'f':   '<strong>',
	    '/f':  '</strong>',
	    'icon_url_status': '',
	    #'size':          data['size'],
	    'size_pretty':   size_pretty('', data['size']),
	    'age':           h.time_ago(data['newest']).replace(' ago',''),
	    'oldest':        data['oldest'].strftime('%b %d, %y - %H:%M'),
	    'newest':        data['oldest'].strftime('%b %d, %y - %H:%M'),
	    'filetypes':     ', '.join(data['filetypes']),
	    'render_passes': ', '.join(data['render_passes']),
	    'path':          ('%s/%s'%(data['path_root'],data['path_base'])).replace('footage/','footage\n/'),
	    #'summary_dates': get_summary_dates2(data)
	})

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
	                    {tr}{tdr}{f}Size: </strong>{/f}{/td}{td} {size_pretty}{/td}{/tr}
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