from __future__ import division
import os
os_path_getsize = os.path.getsize
import datetime as dt
import qshot
from qshot import api
import qshot.lib.helpers as h
from qshot.lib.qpath import pathstr
import qshot.config
import qshot.entities.version.page.version_columns as ver_cols

_SQLITE = os.getenv('QSHOT_SQLITE')

def get_version_summary(version, all_versions=None):
	'''get_version_summary() is used by the Shot page. get_version_summary2() is
	used by the Version page, and by the tooltips on summaries in the Shot page.
	Gonna clean this up soon enough.'''
	# oh man, the above comment is from 2014!

	code = version['code']
	step = version['step']
	"""
	# Deprecated: Showing status and errors
	status = version['status']
	if status is None:
		status = ''
	elif status not in ('','ok'):
		status = (' <font color=yellow>(%s)</font>' % status)
	"""

	if version.get(qshot.constants.VERSION_HACK_this_is_the_step_we_want, None) is False:
		# When specific step is selected in SHotList, versions with different stes are grey
		title_color = 'grey'
		html = [('<font color={title_color}>{code}</font>').format(**locals())]
	else:
		try:
			version_celldata = ver_cols.dataSetter_code(None, None, None, version)
			html = [version_celldata['display']]
		except:
			title_color = ('lightBlue','blue')[qshot._GUI_STYLE=='light']
			html = [('<font color={title_color}>{code}</font>').format(**locals())]

	html.append('<table width=200><tr>')
	html.append('<td width=90>%s</td>' '<td width=150>%s</td>'\
                % (get_summary_frames(version), get_summary_dates(version)))

	html.append('</table>')
	html.append(('\n<b><font color="grey">FileTypes:</font></b>'
				 ' <font color=grey>%s</font>') % version['_filetypes'])
	if version.get('movie_date'):
		html.append(('<br>\n<b><font color="grey">Movie Date:</font></b>'
					 ' <font color=grey>%s</font>') % version['movie_date'].strftime('%b %d, %y'))

	data = locals().copy()
	for k in ('html','title_color','all_versions','version'):
		data.pop(k, None)
	return '\n'.join(html), data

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
        #table_row('Missing',    v['missing_frameranges'] or 0),
        table_row('Filetypes', v['_filetypes'] or '')
]
	v['_html_summary_frames'] = '<table>%s</table>' % '\n'.join(summary_frames)

	newest = oldest = 'ERROR'
	if _SQLITE:
		if v['oldest']:
			v['oldest'] = dt.datetime.strptime(v['oldest'].split('.')[0], '%Y-%m-%d %H:%M:%S')
		if v['newest']:
			v['newest'] = dt.datetime.strptime(v['newest'].split('.')[0], '%Y-%m-%d %H:%M:%S')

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

def table_row2(k, v, color=''):
	if color:
		return (
			'<tr><td><font color="grey">{k}:</font></td>'
			'<td><font color={color}>{v}</font></td></tr>'
			).format(**locals())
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
			calculated_size = size / (lim / 2 ** 10)
			round_ = rounds_[suf]
			if rounds_[suf]==0:
				return int(calculated_size).__str__()+' '+suf
			return round(calculated_size, round_).__str__()+' '+suf

def get_summary_frames(v):
	'''get_version_summary() is used by the Shot page. get_version_summary2() is
	used by the Version page, and by the tooltips on summaries in the Shot page.
	This function gets called by get_version_summary() (shot page) while get_version_summary2()
	does the same ting on its own. Gonna clean this up soon enough.'''
	size = size_pretty('', v['size'])
	if qshot.constants.VERSION_HACK_this_is_the_step_we_want in v:
		grey = not v.get(qshot.constants.VERSION_HACK_this_is_the_step_we_want)
	else:
		grey = ''
	summary_frames = [
		table_row('Size',       size, grey=grey),
		table_row('Length',     v['length'], grey=grey),
		#table_row('Missing',    v['missing_frameranges'] or 0, grey=grey),
	]
	summary_frames = '<table>%s</table>' % '\n'.join(summary_frames)
	return summary_frames

def get_summary_dates(v):
	'''get_version_summary() is used by the Shot page. get_version_summary2() is
	used by the Version page, and by the tooltips on summaries in the Shot page.
	This function gets called by get_version_summary() (shot page) while get_version_summary2()
	does the same ting on its own. Gonna clean this up soon enough.'''
	if qshot.constants.VERSION_HACK_this_is_the_step_we_want in v:
		grey = not v.get(qshot.constants.VERSION_HACK_this_is_the_step_we_want)
	else:
		grey = ''
	#grey = not v.get(qshot.constants.VERSION_HACK_this_is_the_step_we_want)
	age = h.time_ago(v['newest']).replace(' ago','')

	summary_dates = []
	if age in ('Today', 'Yesterday') and not grey:
		summary_dates.append(table_row2('Age', age, 'yellow'))
	else:
		summary_dates.append(table_row('Age', age, grey=grey))

	date = v['newest'].strftime('%b %d, %y')
	summary_dates.append(table_row('Newest', '%s' % date, grey=grey))

	summary_dates = '<table>%s</table>' % '\n'.join(summary_dates)
	return summary_dates


def get_tooltip(version):
	if not version or version=='deferred_load':
		return ''
	if 'filetypes' not in version:
		more_data = api.execute_query(
			'SELECT _filetypes, _render_passes, path_root, path_base, '
			'source_in, source_out '
			'FROM Version WHERE id=%i' % version['id'])

		if isinstance(version, dict):
			version.update(more_data[0])
		else:
			version.update_data(more_data[0])

	if isinstance(version, dict):
		data = version.copy()
	else:
		data = version.__dict__.copy()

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
	    'size_pretty':   size_pretty('', data['size']),
	    'age':           h.time_ago(data['newest']).replace(' ago',''),
	    'oldest':        data['oldest'].strftime('%b %d, %y - %H:%M'),
	    'newest':        data['oldest'].strftime('%b %d, %y - %H:%M'),
	    'filetypes':     data['_filetypes'] or '',
	    'render_passes': data['_render_passes'] or '',
	    'path':          ('%s/%s'%(data['path_root'],data['path_base'])).replace('footage/','footage\n/')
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
