#EmyVuillemin TP4 --------------------------------------------------------------------------------------------------------------

#Import
import importlib
from maya import cmds
#import generator
#import ui
from cake_generator import ui, generator
importlib.reload(ui)
importlib.reload(generator)
#----------------------------------------------------------------------------------------------------------------------------


def main():
    global tool_window #Fenetre disparait pas
    try:
        tool_window.close()
    except Exception:
        pass
    
    tool_window = ui.CakeGeneratorUI()
    tool_window.build_ui()
    

    tool_window.show()

main()