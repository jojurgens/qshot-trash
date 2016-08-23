# -*- coding: utf-8-*-
_rvlink = """
<br>
<!--
<div style="color:rgb(88,88,88); font-size:11px;padding-bottom:12px">
recipient={recipient}</div><br>

   Copy this link and paste it in
   rvlink:// -l -play S:/rv/0dffa44f-66ff-11e6-a738-006073e00000.rv
   <br>
   rvlink://smptebars.movieproc
</div>
-->"""

NOTE_TEMPLATE = u"""
<!-- main content -->
{comment}
<b>{subject}</b>
<p>{content}</p>

<!-- author/date -->
<div class="author_date" style="color:rgb(110,110,110);">
	{author} - {created_at}
    <span style="color:white">Random text: {random}</span> </div>
<br>
<br>
<span style="color:white">{random}</span>
<table style="background-color:rgb(220,220,220); border: solid 1px rgb(144,144,144); padding:10px" width=100%>
  <tbody>

                           <!--
                           row in grey box with note subject and author <tr>
                             <td colspan=2>
                               <table width=100%><tr>
                                 <td><b>Note: {subject}</b></td>
                                 <td align="right"><i>{author} - {created_at}</i></td>
                               </tr></table>
                             </td>
                           </tr>
                           -->

                           <!-- same thing, more compact
                                <tr>
                                  <td colspan=2>{author} - {created_at} </td>
                                </tr>
                           -->
    <tr>
      <td><strong>Project</strong>:</td>
      <td>{projectname}</td>
    </tr>
    <tr>
      <td><strong>{linked_entity_type}</strong>:</td>
      <td>{link_code}
          <!--<font color=darkgrey>(qshot://{projectname}/{linked_entity_type}/code={link_code})</font>-->
      </td>
    </tr>
    {task_html}
    <tr>
      <td><strong>Type</strong>:</td>
      <td>{type}</td>
    </tr>
      <td><strong>Note id:</strong>:</td><td>{id}</td>
  </tbody>
</table>

{replies_html}

<br>
 <hr>
<br>
<div class="donotreply" style="color:rgb(150,150,150); font-size:small">
  When replying, please add the original author of the note.
  If you reply directly to Qshot, nothing will happen.
  <br><br>
  To quickly locate the original note in Qshot, copy the Note Id above and
  paste it in the search field in the Note page.</div>
<br>
<br>

"""

PREVIOUS_REPLY = """
<br>
                    <!--<div style="color: rgb(110,110,110)">Previous reply:</div><br>-->
<div style="padding-top:1px">
	{previous_reply_content}
</div>
<div class="author_date" style="color:rgb(110,110,110); padding-top:5px">
    <!-- Previous reply author/date -->
    {previous_reply_author} {previous_reply_created_at}
</div>
<p></p>
"""

REPLY_TEMPLATE = u"""
<p>{reply_content}</p>
<div class="author_date" style="color:rgb(110,110,110);">
	{reply_author} - {reply_created_at}
    <span style="color:white">{random}</span> </div>
<br>
<hr>
{previous_reply}

<span style="color:white">{random}</span>
<table style="background-color:rgb(220,220,220); border: solid 1px rgb(144,144,144); padding:10px" width=100%>
  <tbody>
    <tr>
      <td colspan=2>
        <table width=100%><tr>
          <td><b>Note: {subject}</b></td>
          <td align="right"><i>{author} - {created_at}</i></td>
        </tr></table>
      </td>
    </tr>
    <tr>
      <td><strong>Project</strong>:</td>
      <td>{projectname}</td>
    </tr>
    <tr>
      <td><strong>{linked_entity_type}</strong>:</td>
      <td><a href="qshot://odd/Shot/id=56265" target="_blank"> {link_code} <font color=darkgrey>qshot://odd/Shot/id=56265)</font></td>
    </tr>
    {task_html}
    <tr>
      <td><strong>Type</strong>:</td>
      <td>{type}</td>
    </tr>
  </tbody>
</table>
<div>
<br>

"""

def dooda():
	print 123 # set breakpoint

if __name__=='__main__':
	dooda()