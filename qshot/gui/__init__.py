TABS2 = True
def getTabModule():
    if TABS2:
        import qshot.gui.pages.tabs as module
    else:
        import qshot.gui.pages.entity_tabs as module
    return module