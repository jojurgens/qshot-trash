# -*- coding: utf-8-*-

TEMPLATE = u"""
<!DOCTYPE html PUBLIC "-//W3C//DTD XHTML 1.0 Transitional//EN" "http://www.w3.org/TR/xhtml1/DTD/xhtml1-transitional.dtd">
<html xmlns="http://www.w3.org/1999/xhtml">
	<head>
		<meta http-equiv="Content-Type" content="text/html; charset=utf-8" />
		<title>ShotCards</title>
		<link href="shotcard.css" rel="stylesheet" type="text/css" />
		<!--
			<style>

			</style>
			-->
	</head>
	<body style="font-family: Arial, Verdana, sans-serif; background-color:white">
		<!-- card start-->
		<div style="border: 1px solid black; width:710px; margin-left:10px">

			<!-- Name, title length HEADER TABLE -->
			<table width="710" class=kuk >
				<tr>
					<td width="692" colspan=2>
						<table style="border: 1px solid grey;
							border-collapse: collapse;
							background-color: white"
							width=100%>
							<tr>
								<td width="229" class="border"><strong><span style="font-size: 34px; overflow:hidden">{code}</span></strong></td>
								<td
									class='lightGreyBorder'
									id=td_title><span id="title">{title}</span></td>
								<td
									width="128"
									class='lightGreyBorder'
									id=td_length><b><span class="printed">Printed: {printed}</span><br />
							    {length}</b></td>
							</tr>
						</table>
					</td>
				</tr>
			</table>
			<!-- end header -->

			<!-- MAIN TABLE -->
		  <table class=kuk width=710 style="table-layout:fixed;">
				<tr>
					<td colspan=2 rowspan=2 valign=top>
						<!-- Thumbnail/shortname table -->
						<table style="border: 1px solid grey;
							border-collapse: collapse;
							background-color: white"
							width=100%
							height=100%>
							<tr>
								<!-- thumbnail -->
								<td width="230"
									class="border"
									style="padding:5px"><img src="{thumbnail}"
									width="222" height="124"></td>
								<!-- printed/shortname -->
								<td width="137">
									<!--

									<div id="BANG_props">{props}</div>
									 printed -->
                                  <div style="font-size:{props_fontsize}px; height:120px; overflow: hidden">
                                     {props}
								  </div></td>
							</tr>
						</table>
						<!-- END Thumbnail/shortname table -->
					</td>
					<td colspan=2>
						<!-- LAYERS -->
						<div class="SINGLE_LINE BANG_layer">{extra_layers}</div>
					</td>
				</tr>
				<tr>
					<td>
						<!-- PROPS -->
						<div class="SINGLE_LINE BANG_props">
							{set_comments}</div>
						<span></span>
					</td>
					<td width="132">
						<!-- RIG -->
						<div id=rig>{rig}</div>
					</td>
				</tr>
				<tr>
					<!-- PUPPETS -->
					<td colspan=4>
						<div id=BANG_Puppets> {puppets} </div>
					</td>
					<!--<td id=td_group colspan=2>
						-group
						<div id=BANG_group>{group}</div>
					</td>-->
				</tr>
				<tr >
					<td width="210" height="32" id="td_bottomRow">
						<!-- SET -->
						<div id=div_bottomRow style="background-color:{set_color}"> <b> {set}</b> </div>
					</td>
					<td width="165" id="td_bottomRow" style="padding:0px">
						<!-- dialogue vfx tod-->
						<div id=div_bottomRow style="height:18px; overflow:hidden;">
							<table style="table-layout:fixed; font-size:14px; padding:0px" border=0>
								<tr>
									<td width=28px style="padding:1px; color:green;"><b>{dl}</b></td>
									<td width=1px></td>
									<td width=25px  style="padding:1px; padding-left:8px; color:blue;"><b>{fx}</b></td>
									<td width=1px></td>
									<td width=90px%px  style="padding:1px;">{tod}</td>
								</tr>
							</table>
					  </div>
				  </td>
					<td width="175" id="td_bottomRow">
						<!-- CAMERA MOVE
						why won't the stupid style sheet work for this -->
						<div id=div_bottomRow style="background-color: {moco_color}; height:18px; overflow:hidden;">
							<b> {moco}</b> <!--style="background-color: {set_color}"-->
						</div>
					</td>
					<td width="132"  id="td_bottomRow">
						<div id=div_bottomRow style="height:18px; overflow:hidden;">{group}</div>
					</td>
			</table>
		</div>
		<!-- card end-->
		<br />
		<br />
		<br />
	</body>
</html>
"""
import sys, time
#from qshot import Path
import shotcard
reload(shotcard)
import qshot.sm.gui.sm_schedule.schedule_weeks_hakkebakke as schedhakke

tm = time.time()
html_head, html_card = TEMPLATE.split('<!-- card start-->')
html_card = html_card.split('<!-- card end-->')[0]

header = u"""
<div style="border: 1px solid black;
            width:710px;
            margin:10px;
            background-color:#90ee90">
<h3>&nbsp Unit %i - Week %i<h3>
</div>"""


def get_shots_by_unit(week):
    shots = schedhakke.get_shots_by_week(week)

    shots_by_unit = {}
    for date, units in shots.items():
        for unit, shots in units.items():
            if shots:
                shots_by_unit.setdefault(unit, {})
                shots_by_unit[unit][date] = [s.extract() for s in shots]
    return shots_by_unit


def main(week, startfile=True):
    tm = time.time()
    shots_by_unit = get_shots_by_unit(week)
    print 'FETCH SHOTS', round(time.time()-tm, 3)

    # wtf
##    card_htmlfile = Path(__file__).parent / 'shotcard.html'
##    card_html = card_htmlfile.readshots_by_unit = getattr
    html_head, html_card = TEMPLATE.split('<!-- card start-->')
    html_card = html_card.split('<!-- card end-->')[0]

    sorted_list = []
    pages = []
    def add_page(pages, unit, week, force=False):
        if force or not pages or len(pages[-1]['shots'])==3:
            pages.append({'unit':unit,
                          'shots':[],
                          'html':[header % (unit, week)]})

    for unit in sorted(shots_by_unit):
        add_page(pages, unit, week, force=True)
        for date in sorted(shots_by_unit[unit]):
            shots = shots_by_unit[unit][date]
            if shots:
                pages[-1]['html'].append((u'<br><div style="margin-left:12px; '
                                         'color: #0000ff"><b>%s</b></div>') % date.strftime('%A'))
                for shot in shots:
                    print '----',shot.get('extra_layers')
                    add_page(pages, unit, week)
                    card_data = get_shotcard_html_data(shot)
                    pages[-1]['shots'].append(shot)
                    pages[-1]['html'].append(html_card.format(**card_data))
    HTML = []
    for page in pages:
        HTML.extend(page['html'])
        HTML.append((u'<hr style="page-break-after:always; '
                     'background-color: solid transparent">'))

    from qshot import Path
    HTML = html_head + '\n'.join(HTML)
    f = Path(__file__).parent / 'weekly_overview.html'
    f.write(HTML)
    if startfile:
        f.startfile()
    return f

def get_shotcard_html_data(shotdata):
    card_data = shotcard.do_shot(shotdata)
    if card_data.get('extra_layers'):
	card_data['extra_layers'] = ' * '.join(card_data['extra_layers'])
    else:
	card_data['extra_layers'] = ''
    return card_data

if __name__=='__main__':
    main(sys.argv[1])