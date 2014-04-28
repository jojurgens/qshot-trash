import time, os

class UserError(Exception):
	pass
class DatabaseError(BaseException):
	pass

print_calls = {
    'sql.find.find_shots': False
}
sql_prettyprint_select = False
sql_echo = False
sql_echo_updates = False

