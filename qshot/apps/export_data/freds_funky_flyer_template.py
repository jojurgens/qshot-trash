from __future__ import print_function as _print_function

TAB = '    '
HEAD = """<!DOCTYPE html PUBLIC "-//W3C//DTD XHTML 1.0 Transitional//EN" "http://www.w3.org/TR/xhtml1/DTD/xhtml1-transitional.dtd">
<html xmlns="http://www.w3.org/1999/xhtml">
   <head>
      <meta http-equiv="Content-Type" content="text/html; charset=utf-8" />
      <title>Fred's Funky Flyer</title>
      <link href="shotcard.css" rel="stylesheet" type="text/css" />
      <!--
         <style>

         </style>
         -->
   </head>
   <body style="font-family: Arial, Verdana, sans-serif; background-color:white">
"""

MAIN = """
      <!-- card start-->
      <!--
        <h1 class="page_title" style="    text-align: center;
           font-size: 18px;
           margin-block-start: 2px;
           margin-block-end: 2px;">Fred's Funky Flyer</h1>
        -->
      <div style="border: 1px solid black; width:1050px; margin-left:10px">

         <!-- HEADER TABLE -->
         <table width="100%" class="kuk" style="background:lightgreen">
            <tr>
               <td width="692" colspan=2>
                  <table
                     width=100%>
                     <tr>
                        <td width="33%" class="border">
                        <strong>
                            <span style="font-size: 20px;
                                         overflow:hidden">{TITLE}</span></strong></td>

                        <td width="33%"
                           class='lightGreyBorder'
                           id="td_title"><!-- put something here --> </td>

                        <td width="33%"
                           class='lightGreyBorder'
                           id="td_length"><b>
                               <span class="printed"
                                     style="font-size: 16px;
                                            float: right;
                                            text-align:right;">
                                    Printed: {PRINTED}
                                </span><br />
                           </b>
                        </td>
                     </tr>
                  </table>
               </td>
            </tr>
         </table>
         <!-- end header -->
         <!-- MAIN TABLE -->
         <table class="kuk" width="99.5%" style="margin-left:3px;table-layout:fixed;border: 1px solid grey;">
            <tr>
               <td>"""

FOOTER = """
               </td>
            </tr>
         </table>
      </div>
      <!-- card end-->
"""

SEQ_BOX = """
    <!--SEQ_BOX-->
    <table class="kuk_column_top"
           width="24.7%"
           height="100px"
           style="margin-left:3px;
                  table-layout:fixed;
                  border: 1px solid grey;
                  float:left;
                  clear:none;">
        <tbody><tr>
            <td width="100%" valign="top">
                <!-- Thumbnail/shortname table -->
                <table width="100%"
                       height="100%">
                    <tbody><tr>
                        <!-- thumbnail -->
                        <td width="100%"
                            class="border"
                            style="padding:5px">
                               <img src="{THUMBNAIL}" width="100%" height="auto">
                         </td>
                    </tr>
                </tbody></table>
                <!-- END Thumbnail/shortname table -->
            </td>
            </tr>
        <tr>
            <td>
                <!-- PROPS -->
                <div class="sequence_number"
                     style="margin-left: 5px;
                            float: left;
                            font-size:14px;
                            font-weight:900;
                            text-align:left;">
                    {SEQUENCE}</div>
                <div class="animator"
                     style="margin-right: 5px;
                            float: right;
                            text-align:right;
                            font-size:14px;
                            font-weight:900;">{ANIMATOR}</div>
            </td>
        </tr>
        <tr>
            <td>
               <span style="font-size: 12px; margin-left: 5px">
                   {SHOTCOUNT} shots - {FRAMES} frames / {SECONDS} seconds
                </span>
            </td>
        </tr>
        <tr>

            <td style="background:transparent">
            {ASSETS}
            </td>
        </tr>
    </tbody>
    </table>""".replace('\n','\n'+(TAB*3))

ASSET_COLUMN = """
    <!-- ASSET_COLUMN-->
    <table class="asset_box"
           width="100%"
           height="515px"
           style="padding:5px;
                  margin:1px;
                  font-size:12px;
                  table-layout:fixed;
                  float:left;
                  clear:none;">
        <tbody>
            <tr>
                <td valign=top>
                    {ASSETS}
                </td>
            </tr>
        </tbody>
    </table>
""".replace('\n','\n'+(TAB*6))


##html = [HEAD, MAIN]
##seq_boxes = []
##for seq in ('q1','q2','q3','q4'):
##    assetnames = list('abcdefghijklmnopqrstuvwxyz')
##    assets = ASSET_COLUMN.format(ASSETS='<br>'.join(assetnames))
##    html.append(SEQ_BOX.format(SEQUENCE = seq,
##                               ANIMATOR = 'bobby',
##                               THUMBNAIL = 'xxxx.jpg',
##                               ASSETS = ASSET_COLUMN.format(ASSETS=assets)))
##html.append(FOOTER)
##
##with open(r'C:\qvisten_pipeline\qshit-dev\qshot\apps\export_data\fred_app.html', 'w') as f:
##    f.write('\n'.join(html))
##
##print(133)
