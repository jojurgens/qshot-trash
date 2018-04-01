import time
import warnings
import qshot




# @093 Signals to App experiment
def App_send_note_mail(data):
	print 'APP SLOT: send_note_email'

def App_connect_signals(app, signals):
	for name, signal in signals:
		if name == 'sign2018_send_note_mail':
			signal.connect(App_send_note_mail)
			return
	raise NotImplementedError('app signals')