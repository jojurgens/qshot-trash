import win32api
import win32file
import win32con

def get_drives():
    """Get a list of drive letters for all local drives."""
    drives = []
    bitmask = win32api.GetLogicalDrives()
    for letter in map(chr, range(65, 91)):
        if bitmask & 1:
            drives.append(letter)
        bitmask >>= 1
    return drives

def get_drive_info(drive):
    """Get information about a specific drive."""
    drive_info = {}
    try:
        drive_type = win32file.GetDriveType("{}:\\".format(drive))
        if drive_type == win32con.DRIVE_FIXED:
            free_bytes, total_bytes, total_free_bytes = win32file.GetDiskFreeSpaceEx("{}:\\".format(drive))
            drive_info['Drive'] = "{}:".format(drive)
            drive_info['Total Space'] = round(total_bytes / (1024.0**3), 2)
            drive_info['Free Space']  = round(free_bytes / (1024.0**3), 2)
        else:
            return None
    except Exception as e:
        return None
    return drive_info

def print_table(drives_info):
    """Print drive information in a table format."""
    print("\n\n     {:<10} {:<15} {:<15}".format('Drive', 'Total Space', 'Free Space'))
    for info in drives_info:
        if info:
            print("     {Drive:<10} {Total Space:<15} {Free Space:<15}\n".format(**info))


if __name__ == "__main__":
    drives = get_drives()
    drives_info = [get_drive_info(drive) for drive in drives]
    print_table(drives_info)
    raw_input('')
