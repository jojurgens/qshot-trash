

class CommandError(Exception):
	pass
class FileMissingError(Exception):
	pass
class FolderMissingError(Exception):
	pass


_ERROR_MESSAGES = {
    'file_and_folder_missing':     "Neither the file '%s' or its parent folder exist",
    'file_missing':                "The file '%s' does not exist",
    'cannot_create_existing_file': "Cannot create '%s'. File already exists"
}