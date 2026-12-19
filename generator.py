
#Import
from maya import cmds
import math


#Fonction pour scale gateau
#cmds.polyCylinder[0]
#cmds.polySphere[0]
#cmds.polyCube[0]

#Generer des cerises autour du gateau----------------------------------------------------------------------------------------
def creer_cercle(nbr_copies=12, rayon=5.0, nom_groupe="cercle_copies"):
    
    selection = cmds.ls(selection=True)
    if not selection:
        cmds.warning("Selectionner d'abord un objet.")
        return []
    objet = selection[0]
    groupe = cmds.group(em=True, name=nom_groupe)
    copies_creer = []
    
    for i in range(nbr_copies):
        angle = (2 * math.pi / nbr_copies) * i
        x = rayon * math.cos(angle)
        z = rayon * math.sin(angle)
        
        copie = cmds.duplicate(objet)[0]
        copie = cmds.parent(copie, groupe)[0]
        cmds.move(x, 0, z, copie, absolute=True)
        cmds.rotate(0, -math.degrees(angle), 0, copie, absolute=True)
        copies_creer.append(copie)
        
    return copies_creer


#Fonction pour chandelle