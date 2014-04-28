import time, os

class UserError(Exception):
	pass
class DatabaseError(BaseException):
	pass

print_calls = {
    'sql.find.find_shots - args': False,
    'sql.find.find_shots - query': False
}
sql_echo = False
sql_echo_updates = False