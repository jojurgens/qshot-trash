

class Credentials(object):
	@classmethod
	def qshot_test(cls):
		from qshot.sql.database import DATABASE_SETTINGS
		ip = DATABASE_SETTINGS['mysql_hostname']
		user = DATABASE_SETTINGS['mysql_user']
		pw = DATABASE_SETTINGS['mysql_password']
		db = 'qshot4_dev'
		return [ip, user, pw, db]

	@classmethod
	def fm(cls):
		raise RuntimeError('slkdlsdlskldkd')
		ip = "10.40.10.1"
		user = "qa_filemaker_jo"
		pw = "j0k3RKhy10eEvpfinTE4rqsL"
		db = "qa_filemaker"
		return [ip, user, pw, db]

	@classmethod
	def fm_test(cls):
		raise RuntimeError('slkdlsdlskldkd')
		x = cls.fm()
		x[-1] = 'qa_filemaker_test'
		return x

