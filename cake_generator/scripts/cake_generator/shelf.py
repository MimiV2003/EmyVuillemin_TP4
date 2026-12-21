from maya import cmds
from maya import mel

def create_shelf():
    shelf_name = "Cake_Generator"
    top_shelf = mel.eval("$tmp = $gShelfTopLevel")

    if cmds.shelfLayout(shelf_name, exists=True):
        buttons = cmds.shelfLayout(shelf_name, query=True, childArray=True) or []
        for button in buttons:
            cmds.deleteUI(button)
    else:
        shelf_name = cmds.shelfLayout(shelf_name, parent=top_shelf)

    cmds.shelfButton(
        parent=shelf_name,
        label="Cake Generator",
        annotation="Creates cakes",
        image1="cake.png",
        imageOverlayLabel="Cake",
        command="import cake_generator.main; cake_generator.main.main()",
        sourceType="python",
    )