HEADER = """
<!DOCTYPE html PUBLIC "-//W3C//DTD XHTML 1.0 Transitional//EN" "http://www.w3.org/TR/xhtml1/DTD/xhtml1-transitional.dtd">
<html xmlns="http://www.w3.org/1999/xhtml">
<head>
<meta http-equiv="Content-Type" content="text/html; charset=utf-8" />
<title>Untitled Document</title>
<style type="text/css">
body {
	font-family:Arial, Geneva, sans-serif;
}
#seqname {
	font-size:24px;
	font-weight: 200
}
#seq_length {
	font-size:16px;
	text-align:right;
}
 # shotname {
 font-size: 18px;
}
#puppets_location {
	text-align:right;
	font-size:12px;
}
</style>
</head>

<body>
"""

SEQ_HEADER = u"""
<table width="100%" border="0">
  <tr>
    <td valign=right id="seqname"><strong> {seqname} - {seqtitle}
      </h2>
      </strong></td>
    <td id="seq_length" valign=bottom>{seq_frames} f / {seq_seconds} sec</td>
  </tr>
</table>
<p>&nbsp;</p>
"""

SHOT = u"""
<table width="100%" height="100" border="0"  style="font-family:Arial, Geneva, sans-serif; font-size:14px; ">
  <tr>
    <td width="136"><table width="100%" border="0">
        <tr>
          <td id="shotname" colspan=3><strong> {code} </strong>{title} {i}</td>
          <td width="205" style="text-align:right;"><strong> {frames} f</strong></td>
        </tr>
        <tr>
          <td width="225"valign top><br />
            <img src="file:///{thumbnail}" width="128" height="72" /></td>
          <td colspan=2></td>
          <td  valign=top  id="puppets_location"> {location}<br/>
            {puppets} </td>
        </tr>
      </table></td>
  </tr>
</table>
"""

##SEQ_HEADER = u"""
##<table width="100%" border="0">
##  <tr>
##    <td valign=right id="seqname"><strong> {seqname} - {seqtitle}
##      </h2>
##      </strong></td>
##    <td id="seq_length" valign=bottom>{seq_frames} f / {seq_seconds} sec</td>
##  </tr>
##</table>
##<p>&nbsp;</p>
##"""
##
##SHOT = u"""
##<table width="100%" height="100" border="0"  style="font-family:Arial, Geneva, sans-serif; font-size:14px; ">
##  <tr>
##    <td width="136"><table width="100%" border="0">
##        <tr>
##          <td id="shotname" colspan=3><strong> {code} </strong> - {title} {i}</td>
##          <td width="205" style="text-align:right;"><strong> {frames} f</strong></td>
##        </tr>
##        <tr>
##          <td width="225"valign top><br />
##            <img src="file:///{thumbnail}" width="128" height="72" /></td>
##          <td colspan=2></td>
##          <td  valign=top  id="puppets_location"> {location}<br/>
##            {puppets} </td>
##        </tr>
##      </table></td>
##  </tr>
##</table>
##"""