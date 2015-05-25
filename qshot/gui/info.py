import qshot.ui.icons.qrc

TAGS = {
    'title_width': 100,
    'td': '<td>',
    'tdr': '<td align=right>',
    '/td': '</td>',
    'tr': '<tr>',
    '/tr': '</tr>',
    'f': '<strong>',
    '/f': '</strong>',
    'icon_url_status': '',
}

HTML = {
    'Shot':  u'''
<table border="0">
  <tr>
    <!-- TITLE -->
	<td valign ="top" colspan=2>
      <strong><font size="+1">{code}</strong></font>
	</tr>
    {shot_title}
    <tr><td><b> {c}Length:{/c} </b></td> <td>{cut_duration} frames</td></tr>
    TASK_ROWS
    {solan}
</table>
''',

    'Assetfile':  u'''
    <strong><font size="+1">{code}</strong></font>
<table border="0" width=200>
  <tr>
    <tr>{tdr}<b> {c}Type:{/c} </b></td> <td>{type}</td></tr>
    <tr>{tdr}<b> {c}Status:{/c} </b></td> <td>{status}</td></tr>
    <tr>{tdr}<b> {c}Link:{/c} </b></td> <td>{asset}</td></tr>
    <tr>{tdr}<b> {c}Modified:{/c} </b></td> <td>{file_modified}</td></tr>
    <tr>{tdr}<b> {c}Size:{/c} </b></td> <td>{file_size}</td></tr>
</table>
{path}
''',

    'Asset':  u'''
<table border="0">
    <tr>
        <td height="252" valign ="top">
            <img src="{url}" width="{imageWidth}" />
        </td>
        <!--<td height="252" valign ="top">
            <img src="{transparent}" width="5" />
            </td>
        -->
        <td valign ="top">
            <!== DATA TABLE -->
            <table border="0" width=22>
                <tr>
                    <!-- TITLE -->
                    <td valign ="top">
                        <!-- <img src="[{icon_url_status}" width="14" height="14" />
                            {status}-->
                        <strong><font size="+1">{code}</strong></font>
                        <br>
                        -------------------------------------------------------
                        <img src="{black_1pix}" width="{title_width}" height=1>
                    </td>
                </tr>
            </table>
            <table>
                <tr><td><strong>{c}Type: {/c}</strong></td><td>{type}</td></tr>
                <tr><td><strong>{c}SubType: {/c}</strong></td><td>{subtype}</td></tr>
            </table>
            <br>
            <table>
                TASK_ROWS
            </table>
        </td>
    </tr>
</table>
''',

   'Task':  u'''
<table border="0">
  <tr>
	<td height="252" valign ="top">
	    <img src="{url}" width="{imageWidth}" />
	</td>
	<!--<td height="252" valign ="top">
	    <img src="{transparent}" width="5" />
	</td>-->
	<td valign ="top">
	    <!== DATA TABLE -->
	    <table border="0" >
	        <tr>
	          <!-- TITLE -->
	          <td valign ="top">
	              <!-- <img src="[{icon_url_status}" width="14" height="14" />
	              {status}-->
	              <strong><font size="+1">{code}</strong></font>
	          <br>
	          <img src="{transparent}" width="{title_width}" height=1>
	          </td>
	        </tr>
	        <tr>
	          <td colspan=0 valign=top><p>
	              <strong>{c}Project:{/c}</strong> {projectname}<br />
	              <strong>{c}Status:{/c}</strong> {status}<br />
	              <strong>{c}Assigned to:{/c}</strong> {usernames}<br />
	              <strong>{c}Start Date:{/c}</strong> {start_date}<br />
	              <strong>{c}Due Date:{/c}</strong> {due_date}<br />
	              </table>
	          </p></td>
	        </tr>
	    </table></td>
	</tr>
</table>
''',

    'User':  u'''
<table border="0">
  <tr>
	<td height="252" valign ="top">
	    <img src="{url}" width="{imageWidth}" />
	</td>
	<!--<td height="252" valign ="top">
	    <img src="{transparent}" width="5" />
	</td>-->
	<td valign ="top">
	    <!== DATA TABLE -->
	    <table border="0" >
	        <tr>
	          <!-- TITLE -->
	          <td valign ="top">
	              <strong><font size="+1">{name}</strong></font>
                  <br>
	          </td>
	        </tr>
	        <tr>
	          <td colspan=0 valign=top><p>
	              <strong>{c}Email:{/c}</strong> {email}<br />
	              <strong>{c}Email Private:{/c}</strong> {email_private}<br />
	              <strong>{c}Phone:{/c}</strong> {phone}<br />
	              </table>
	          </p></td>
	        </tr>
	    </table></td>
	</tr>
</table>
''',

    'Sequence':  u'''
    <strong><font size="+1">{code}</strong></font> - {title}<br>
	<!--<b> {c}Length:{/c} </b> -->{cut_duration} frames/{seconds} sec
        TASK_ROWS
    </table>
    </table></td>
	</tr>
</table>
''',

    'Version':  u'''
<table border="0">
  <tr>
	<td height="252" valign ="top">
	    <img src="{url}" width="{imageWidth}" />
	</td>
	<!--<td height="252" valign ="top">
	    <img src="{transparent}" width="5" />
	</td>-->
	<td valign ="top">
	    <!== DATA TABLE -->
	    <table border="0" >
	        <tr>
	          <!-- TITLE -->
	          <td valign ="top">
	              <!-- <img src="[{icon_url_status}" width="14" height="14" />
	              {status}-->
	              <strong><font size="+1">{shotname} {step} {name}</strong></font>
	          <!-- <br>
	          <img src="{transparent}" width="{title_width}" height=1>
	          </td>
	          ICONS
	              <td valign=bottom align=right>
	                  <img src="[icon_url_status]" width="14" height="14" />
	                  [year]
	                  <br>
                    </td>
            -->
	        </tr>
	        <tr>
	          <td colspan=0 valign=top><p>
                  <table><tr>
                      <td>{_html_summary_dates}</td>
                      <td> </td>
                      <td> </td>
                      <td> </td>
                      <td>{_html_summary_frames}</td>
                  </tr></table>
	             {path_root}/{path_base}
                 </td></tr>
	             </table>
	          </p></td>
	        </tr>
	    </table></td>
	</tr>
</table>''',



    'Take':  u'''
	    <strong><font size="+1">{code} </strong></font>
	    <table border="0" >
	          <tr><td><b><font color=grey>Week</b></font></td>     <td>{Shot>shoot_week}</td></tr>
	          <tr><td><b><font color=grey>Length</b></font></td>   <td>{length_xsheet}/{length_real}</td></tr>
	          <tr><td><b><font color=grey>Animator</b></font></td> <td>{animator}</td></tr>
	          <tr><td><b><font color=grey>DOP</b></font></td>      <td>{lighting_camera}</td></tr>
	          <tr><td><b><font color=grey>Lens</b></font></td>     <td>{lens}</td></tr>
	          <tr><td><b><font color=grey>Aperture</b></font></td> <td>{aperture}</td></tr>
	          <tr><td><b><font color=grey>Shutter</b></font></td>  <td>{shutter}</td></tr>
	          <tr><td><b><font color=grey>Camera</b></font></td>   <td>{camera}</td></tr>
	    </table>''',

    'Movie':  u'''
    <strong><font size="+1">{code}</strong></font>
<table border="0" width=200>
  <tr>
    <tr>{tdr}<b> {c}Step:{/c} </b></td> <td>{step}</td></tr>
    <tr>{tdr}<b> {c}ratio:{/c} </b></td> <td>{ratio}</td></tr>
    <tr>{tdr}<b> {c}file_date:{/c} </b></td> <td>{file_date}</td></tr>
</table>
''',
}

from qshot.config_tasks import STATUSES, STEPS3

def task_row(task):
	task_data = {'c':'<font color=grey>', '/c': '</font>'}
	task_data['step'] = task['step'].capitalize()
	task_data['user'] = task['usernames']
	if task['status']:
		task_data['icon'] = get_status_icon(task['status'])
	else:
		task_data['icon'] = ''

	html = ('<tr><td><b> {c}{step}:{/c} </b></td> '
	         '<td>{icon} {user}</td></tr>').format(**task_data)

	return  STEPS3['Shot'].get(task['step']), html

def get_status_icon(status, html=False):
	"""Return Qt resource or html compatible url path to status icon"""
	if status in (None,'', 'None'):
		status_icon = ''
	else:
		if html:
			status_icon = '<img src="%s">' % STATUSES.get(status).icon.url.replace('\\','/')
		else:
			status_icon = '<img src=":/status/%s">' % status
	return status_icon

def get_step_icon(step, html=False):
	"""Return Qt resource or html compatible url path to status icon"""
	if step in (None,'', 'None'):
		step_icon = ''
	else:
		if html:
			step = STEPS3['Shot'].get(step)
			if step:
				step_icon = '<img src="%s">' % step.icon.url.replace('\\','/')
			else:
				step_icon = ''
		else:
			step_icon = '<img src=":/step/%s">' % step
	return step_icon