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
	<td valign ="top" colspan=2>
      <strong><font size="+1">{code}</strong></font> <!-- TITLE -->
	</tr>
    {shot_title}
</table>
<table border="0">
   <!-- TASK ROWS -->
</table>
''',

##    'Shot':  u'''
##<strong><font size="+1">{code} and anal</strong></font><br>
##    {shot_title}
##<table border="0">
##   <!-- TASK ROWS -->
##</table>
##''',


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

    'elias_gallery':  u'''
    <strong><font size="+1">{code}</strong></font><br>
    <b>Created:</b> {file_modified}<br>
{html}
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
                <!-- TASK ROWS -->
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
        <!-- TASK ROWS -->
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
	          <br>
	          <img src="{transparent}" width="{title_width}" height=1>
	          </td>
	          <!-- ICONS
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

import qshot.icons2 as qicons
import qshot.config_tasks as config_tasks
from qshot.qt import QtGui


"""
This is kind of a mess: there are far too many ways to get the status/step icons
 - step_status_config.get_step_icon() lists ALL step types and returns qshot.Icon instances
 - info.task_rows() generates qrc resources on the fly
 - icons.getStatusIcon() returns urls for existing qrc icons
"""

def task_row(self, task, doc):
	task_data = {'c':'<font color=grey>', '/c': '</font>'}
	task_data['step'], task_data['user'], status\
	    = task['step'].capitalize(), task['usernames'], task['status']

	cached_icons = self._icons['status']
	if status=='wtg':
		cached_icons[status] = task_data['icon'] \
		    = qicons.gui.transparent.fslash
	elif status and not cached_icons.get(status):
		cached_icons[status] = task_data['icon'] = \
		    config_tasks.STATUSES[status].icon.fslash

	task_data['icon'] = cached_icons[status].fslash
	doc.addResource(QtGui.QTextDocument.ImageResource,
	                cached_icons[status].QUrl,
	                cached_icons[status].QPixmap)

	return  ('<tr><td width=70px><b> {c}{step}:{/c} </b></td> '
	         '<td><img src="file:///{icon}"> {user}</td></tr>').format(**task_data)