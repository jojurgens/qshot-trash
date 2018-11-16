# This kind'a overlaps with qshot.commands - really not certain how to (and if)
# separate actions that rely on the gui, straightforward commands and more
# complex stuff.
#
# Maybe the logic should be that commands are straightforward functions that
# do just one thing, whereas actions are more complex, do more and support
# threading, gui callbacks and so on.


from create_files import create_mayafile