import os, time
from sqlalchemy.sql.expression import _BinaryExpression
import qshot
import qshot.sql.model as m
from qshot.api._base import m, sqh, resolve
import qshot.api.find as api_find
import qshot.api.query as api_query
import qshot.config as CONFIG


def get_path(version, fullres=False, splitroot=False):
	# todo: misc overriding project root location though env vars
	if not version['project']:
		return ''
	project_root = version['project']['path_root']
	if version['path_root'] and version['projectname']=='solan2' \
       and 'animatic' in version['path_root']:
		#2014-08-20 solan hack
		project_root = version['path_root']

	if version['path_root'] and version['projectname']=='solan2' \
       and version.path_base and (version.path_base.startswith('//')
                               or version.path_base.startswith('\\\\')):
		# local_shooting HACK - oh man, how ugly
		project_root = ''

	if not version.path_base:
		return ''

	if ':' in version.path_base:
		path = version.path_base
	else:
		if splitroot:
			path = version.path_base
		else:
			path = os.path.normpath(os.path.join(project_root, version.path_base))

	if fullres:
		if 'dpx' in version._filetypes:
			result = path[:-2]+'dpx'
		elif 'exr' in version._filetypes:
			result = path[:-2]+'exr'
		elif 'tif' in version._filetypes:
			result = path[:-2]+'tif'
		else:
			result = path # error!
	elif 'jpg' in version._filetypes:
		result = path[:-2]+'jpg'
	elif 'jpeg' in version._filetypes:
		result = path[:-2]+'jpeg'
	elif 'png' in version._filetypes:
		result = path[:-2]+'png'
	elif version._filetypes:
		# couldnt find any proxy image format; just use whatever is there
		# todo: what if there are several fullres formats - exr AND dpx
		result = path[:-2]+version.filetypes[0]
	else:
		result = ''

	if splitroot:
		return project_root, result
	else:
		return result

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

