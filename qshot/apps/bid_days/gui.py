import os
import qshot.api
from qshot.qt import all as qt
from qshot.qt import qtwidgets2 as qtw

class TransferBidDialog(qt.QDialog):
	def __init__(self, parent, project_id, test_db=False):
		super(TransferBidDialog, self).__init__(parent)
		self.setWindowTitle('Transfer Bid Days')
		self.resize(300, 200)

		sequences = qshot.api.find('Sequence', project_id=project_id, map_entity=True)
		seqnames = ['%s - %s' % (q.code, q.title) for q in sequences]
		self.sequences = {'%s - %s' % (q.code, q.title): q.id for q in sequences}
		self.test_db = test_db

		with qtw.VBoxLayout(self):
			with qtw.HBoxLayout():
				qtw.Label(self, 'Step:', width=80)
				self.step_layout = qtw.RadioButton('Layout', checked=True)
				self.step_anim = qtw.RadioButton('Animation')
				qtw.SpacerItem(self, expandWidth=True)
			with qtw.HBoxLayout():
				qtw.Label('Transfer from:', self, width=80)
				self.seq1 = qtw.ComboBox(self, items=[''] + seqnames)
			with qtw.HBoxLayout():
				qtw.Label('Transfer to:', self, width=80)
				self.seq2 = qtw.ComboBox(self, items=[''] + seqnames)
			with qtw.HBoxLayout():
				qtw.Label('Transfer days:', self, width=80)
				self.transferDays = qtw.DoubleSpinBox(self, width=100)
				qtw.SpacerItem(self, expandWidth=True)
				if self.test_db:
					qtw.Label(self, 'Using test database', styleSheet='color:yellow')
			self.okButton = qtw.PushButton('Transfer', clicked=self.transfer)
			self.cancelButton = qtw.PushButton('Close', clicked=self.close)

	def transfer(self):
		command = (
			# transfer_bid.py -step str -seq1 int -seq2 int -value float
			r'C:\Python37\python.exe {script} -step {step}'
			' -seq1 {seq1} -seq2 {seq2} -value {value} -keep_open {test_db}'
			.format(
				script = os.path.join(os.path.dirname(__file__), 'transfer_bid.py'),
				step = 'layout' if self.step_layout.isChecked() else 'anim',
				seq1 = self.sequences[self.seq1.currentText()],
				seq2 = self.sequences[self.seq2.currentText()],
				value = self.transferDays.value(),
				test_db = '-testdb' if self.test_db else ''
			)
		).strip()
		os.system('start ' + command)

if __name__=='__main__':
	qapp = qt.QApplication([])
	widget = TransferBidDialog(None, 1476, test_db=True)
	widget.show()
	qapp.exec_()