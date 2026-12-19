
#Import
from maya import cmds
import math


#Fonction pour scale gateau
#cmds.polyCylinder[0]
#cmds.polySphere[0]
#cmds.polyCube[0]


#--------------------------------------------------------------------------------------------------------------------------------------
#CREATION GATEAU
#---------------------------------------------------------------------------------------------------------------------------------------
#Fonction pour creer le gateau! De 1 a 3 etage
def build_cake(tiers=1, base_radius=4.0, tier_height=1.5, radius_step=0.8, subdivisions=24):
    tiers = max(1, min(3, int(tiers)))

    grp_name = cmds.group(empty=True, name="Cake_GRP")
    current_y = 0.0

    cmds.undoInfo(openChunk=True)
    try:
        for i in range(tiers):
            radius = max(0.5, base_radius - (i * radius_step))
            cyl_transform, _ = cmds.polyCylinder(
                name=f"Cake_Tier_{i + 1}",
                radius=radius,
                height=tier_height,
                subdivisionsAxis=subdivisions,
                subdivisionsHeight=1,
                subdivisionsCaps=1,
            )

            # Placer la base de l'étage exactement sur current_y
            cmds.setAttr(f"{cyl_transform}.translateY", current_y + (tier_height * 0.5))
            cmds.parent(cyl_transform, grp_name)
            current_y += tier_height
    finally:
        cmds.undoInfo(closeChunk=True)

    cmds.select(grp_name, replace=True)
    return grp_name
#-----------------------------------------------------------------------------------------------------------------------------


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