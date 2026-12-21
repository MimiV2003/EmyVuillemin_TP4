from maya import cmds

def init():
    from cake_generator import shelf
    shelf.create_shelf()

if not cmds.about(batch=True):
    cmds.evalDeferred(init, lowestPriority=True)