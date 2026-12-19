#EmyVuillemin TP4 --------------------------------------------------------------------------------------------------------------

#Import
import ui
import generator
import random
from maya import cmds
import importlib
importlib.reload(ui)
importlib.reload(generator)
#----------------------------------------------------------------------------------------------------------------------------


def main():
    global tool_window #Fenetre disparait pas
    try:
        tool_window.close()
    except Exception:
        pass
    #tool_window = ui.Scaler()
    
    tool_window = ui.CakeGeneratorUI()
    tool_window.build_ui()
    

    tool_window.show()

#Doit faire un ctrl + z ----------------------------------------------
cmds.undoInfo(openChunk=True)

main()