# -*- coding: utf-8-*-
import datetime as dt
from qshot.qt import QtGui
import qshot.icons2 as qicons
import qshot.gui.menus


class ViewContextMenu(qshot.gui.menus.ViewContextMenu):
	def add_items(self):
		self.addSeparator()
		self.makeAction(
			'Show in QClock...',
			lambda: self.signal_command.emit(
				'showQClock', {
					'user': self.firstEntity['user'],
					'date': self.firstEntity.get(
						'date', dt.datetime(
							self.firstEntity['year'], self.firstEntity['month'], 1
						)
					)
				}
			),
			qicons.launcher.clock.QIcon
		)
		self.addSeparator()
		self.makeAction(
			'Show User in Tidsbanken...',
			lambda: self.showInTidsbanken('user'),
		)
		self.makeAction(
			'Show Tidsbanken Report...',
			lambda: self.showInTidsbanken('report'),
		)
		self.addSeparator()

	def showInTidsbanken(self, what):
		import webbrowser

		rows = self.selectedEntities()
		users = list(set([row['user.tb'] for row in rows]))
		if 'date' in rows[0].keys():
			dates = sorted([row['date'] for row in rows])
		else:
			from qshot.lib.timedate import days_in_month

			days = days_in_month(rows[0]['year'], rows[0]['month'])
			dates = [
				dt.datetime(rows[0]['year'], rows[0]['month'], 1),
				dt.datetime(rows[0]['year'], rows[0]['month'], days[1]),
			]
		# https://min.tidsbanken.net/timeliste.asp?ans=`35&fra=2023-09-01&til=2023-09-05
		# url = (
		# 	'https://min.tidsbanken.net/rptTimeanalyse_kontodetaljer.asp'
		# 	if if what=='report'
		# 	else 'https://min.tidsbanken.net/timeliste.asp'
		# )
		for user in users[:5]:
			url = '{page}?ans={tb}&fra={start}&til={end}'.format(
				page=(
					'https://min.tidsbanken.net/rptTimeanalyse_kontodetaljer.asp'
					if what == 'report'
					else 'https://min.tidsbanken.net/timeliste.asp'
				),
				tb=user,
				start=dates[0].strftime('%Y-%m-%d'),
				end=dates[-1].strftime('%Y-%m-%d'),
			)
			webbrowser.open_new_tab(url)
		# https://min.tidsbanken.net/rptTimeanalyse_kontodetaljer.asp?tilbaketil=timeliste.asp&ans=131&fra=2023-02-01&til=2023-02-05
		# https://min.tidsbanken.net/timeliste.asp?ans=131&fra=2023-02-01&til=2023-02-05
		# https://min.tidsbanken.net/timeliste.asp?ans=39&fra=2023-01-01&til=2023-01-05
		# https://min.tidsbanken.net/timeliste.asp?fra=18.02.2023&til=26.02.2023&ans=8

	def _delete_or_purge(self, operation):
		self._log.debug(operation)

		slected = self._menuSelectedEntities()
		if any([sl['hours'] for sl in slected]):
			QtGui.QMessageBox.warning(
				qshot.get_app(self).window,
				'Nope, sorry', 'Cannot delete entries that have hours'
			)
			return
		super(ViewContextMenu, self)._delete_or_purge(operation)
