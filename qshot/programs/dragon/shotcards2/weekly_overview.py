##from qshot import Path
##import shotcard
##import qshot.apps.sm_schedule.schedule_weeks_hakkebakke as schedhakke
##
##
##
##week = 10
##shots = schedhakke.get_shots_by_week2(10)
##
##shots_by_unit = {}
##for date, units in shots.items():
##    for unit, shots in units.items():
##        if shots:
##            shots_by_unit.setdefault(unit, {})
##            shots_by_unit[unit][date] = shots
##
##
##card_htmlfile = Path(__file__).parent / 'shotcard.html'
##card_html = card_htmlfile.read()
##
##html_head, html_card = htmlfile.read().split('<!-- card start-->')
##html_card = html_card.split('<!-- card end-->')[0]
##
##
##sorted_list = []
##HTML = []
##for unit in sorted(shots_by_unit):
##    found_some = []
##    for date in sorted(shots_by_unit[unit]):
##        HTML.append('<h3>Unit %i - Week %i</h3>' % (unit, week))
##        shots = shots_by_unit[unit][date]
##        if shots:
##            HTML.append('<h4>%s</h4>' % date.strftime('%A'))
##
##            for shot in shots:
##                card_data = shotcard.do_shot(shot.extract())
##                HTML.append(html_card.format(**card_data))
####                HTML.append('<h3>Unit %i - Week %i<h3>' % (unit, week))
####
####            found_some.append([unit, date, shot])
####    if found_some:
####        for unit, date, shot in found_some:
####            print 'Week %i - Unit %i, %s, %s' % (week, unit, date.strftime('%A'), shot.code)
####            html = shotcard.do_shot(shot.extract())
####            sorted_list.append([week, unit, date.strftime('%A'), shot.code, html])
####        print '-' * 80
##
##
##Path(r'c:\qvisten_pipeline\qshot-dev\qshot\programs\dragon\shotcards2\weekly_overview.html')\
##    .write('\n'.join(HTML)).startfile()
##
##
##
