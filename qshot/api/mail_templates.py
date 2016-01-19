# -*- coding: utf-8-*-

PREVIOUS_REPLY = """
<br>
<div style="color: rgb(110,110,110)">Previous reply:</div><br>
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

<!-- RV
<div style="color:rgb(88,88,88); font-size:11px;padding-bottom:12px">
recipient={recipient}<br>
	<b>Rv Link:</b>
    S:/pipeline/qube/temp/rv_jo/2016-01-16/13/baa4a9e1-bc4f-11e5-957e-d4bed993c8ff.rv
</div>
-->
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