
#Import
from maya import cmds
import math

#--------------------------------------------------------------------------------------------------------------------------------------
#CREATION GATEAU
#---------------------------------------------------------------------------------------------------------------------------------------

#Fonction pour creer le gateau! De 1 a 3 etage dans un groupe
def build_cake(tiers=1, base_radius=4.0, tier_height=1.5, radius_step=0.8, subdivisions=24, cake_color=(1.0, 1.0, 1.0),): #Cake color en blanc pour default
    tiers = max(1, min(3, int(tiers)))#En entier de 1 jusqua 3. (ex: 5 = 3) (ex: -2 = 1)

    current_y = 0.0 #depart du gateau en Y (aide etage s empile sans chevaucher)
    created_tiers = []

    cmds.undoInfo(openChunk=True)
    try:
        grp_name = cmds.group(empty=True, name="Cake_GRP")

        #Chaque cylindre etage du gateau retrecit petit par petit grace au rayon
        for i in range(tiers):
            radius = max(0.5, base_radius - (i * radius_step))#calcule rayon, i augmente = gateau retrecit (min 0.5 pour pas cylindre incorrect)
            cyl_transform, _ = cmds.polyCylinder( #Prends le polyCylinder et peut parenter/couleur. (ignore historique avec _ )
                name=f"Cake_Tier_{i + 1}", #1 au lieu de 0 pour premier etage (plus simple a comprendre)
                radius=radius,
                height=tier_height, #dimension d etage
                subdivisionsAxis=subdivisions, #nbr de segments autour du cylindre
                subdivisionsHeight=1, #geometrie simple
                subdivisionsCaps=1,
            )

            #Placer la base (premier cylindre) de l etage exactement sur current_y (axe Y)
            cmds.setAttr(f"{cyl_transform}.translateY", current_y + (tier_height * 0.5))#Positionne le centre du cylindre en Y. (0.5 pour etre sur la grille et non dans la grille dans Maya)
            cmds.parent(cyl_transform, grp_name)#Organiser dans un groupe
            created_tiers.append(cyl_transform)#nom cylindre dans les etages + aide pour couleur mettre une seule fois tous les etages!
            current_y += tier_height #Aide au prochain etage d etre sur le premier sans de chevauchement

        assign_lambert(created_tiers, "Cake_Cream", cake_color)#La couleur pour le gateau
    finally:
        cmds.undoInfo(closeChunk=True)

    return grp_name
#-----------------------------------------------------------------------------------------------------------------------------

#---------------------------------------------------------------------------------------------------------------------------------
#Creation de cerises sur chaque etage de gateau------------------------------------------------------------------------------------
def cherries_per_tier(nbr_copies=12, tiers=3, base_radius=4.0, tier_height=1.5, radius_step=0.8, edge_margin=0.25, on_top=True, target_floors=None, cherries_radius=0.22, name="Cherries_Cake_GRP", cherry_color=(1.0, 1.0, 1.0),):

    tiers = max(1, min(3, int(tiers)))#Meme chose que build_cake (1 a 3)
    if target_floors is None:
        target_floors = list(range(1, tiers + 1)) #pas etage mettre cerises ==> faire liste etages en partant de 1 (ex: 1er [1], 2e [1,2], 3e [1,2,3])
    else:
        target_floors = [t for t in target_floors if 1 <= t <= tiers] #garde uniquement 1,2,3
    if not target_floors:
        return []
    
    create_copies = []

    cmds.undoInfo(openChunk=True)
    
    try:

        grp_name = cmds.group(empty=True, name=name)

        for tier_num in target_floors:
            tier_idx = tier_num - 1 #repasse en base 0 pour pouvoir faire les maths
            tier_radius = max(0.5, base_radius - (tier_idx * radius_step)) #calcule le rayon de etage en le retrecissant petit par petit (Meme chose que build_cake)
            radius_circle = max(0.1, tier_radius - edge_margin) #decale les cerises vers interieur pour pas les flotter (selon edge_margin)
            y = (tier_idx + 1) * tier_height if on_top else tier_idx * tier_height #sommet ou base

            tier_grp = cmds.group(empty=True, name=f"Cherries_Tier_{tier_num}_GRP")
            tier_grp = cmds.parent(tier_grp, grp_name)[0] #sousgroupe

            spheres_tier = []
            for i in range(nbr_copies):
                angle = (2 * math.pi / nbr_copies) * i #calcul angle por repartir les cerises selon le nbr_copies dans un cercle
                x = radius_circle * math.cos(angle)#x de la cerise sur le cercle (gauche/droite)
                z = radius_circle * math.sin(angle)#v de la cerise sur le cercle (avant/arriere)

                sphere, _ = cmds.polySphere(
                    name=f"Cherry_T{tier_num}_{i + 1}", #nomme cerise selon etage + numero
                    radius=cherries_radius,
                    subdivisionsX=12,
                    subdivisionsY=8,
                )
                cmds.move(x, y, z, sphere, absolute=True)#ecrase valeur
                spheres_tier.append(sphere)#parenter

            #Range cerises dans tier_grp et ajoute noms
            parented = cmds.parent(spheres_tier, tier_grp)
            if parented:
                create_copies.extend(parented)
            else:
                create_copies.extend(spheres_tier)

        assign_lambert(create_copies, "Cherry_Color", cherry_color)

    finally:
        cmds.undoInfo(closeChunk=True)

    return create_copies
#-----------------------------------------------------------------------------------------------------------------------

#---------------------------------------------------------------------------------------------------------------------
#Chandelle sur l etage le plus haut------------------------------------------------------------------------------------
def candles_top_tier(nbr_candles=6, tiers=3, base_radius=4.0, tier_height=1.5, radius_step=0.8, edge_margin=0.25, cherries_radius=0.22, min_clearance=0.35, circle_radius=None, candle_width=0.16, candle_depth=0.16, candle_height=0.7, name="Candles_Cake_GRP", candle_color=(1.0, 1.0, 1.0),):
    
    tiers = max(1, min(3, int(tiers))) #1 a 3
    tier_idx = tiers - 1 #convertit

    tier_radius = max(0.5, base_radius - (tier_idx * radius_step))#rayon dernier etage et retrecit
    cherry_circle_radius = max(0.1, tier_radius - edge_margin)#reconstruit rayon cercle de cerises en retirant le edge_margin (decaler les bougies)

    if circle_radius is not None:
        placement_radius = circle_radius
    elif nbr_candles <= 1: #0 ou 1 bougie = le centre
        placement_radius = 0.0
    else:
        max_candle_extent = max(candle_width, candle_depth) * 0.5 #prend la moitier du coter large de la bougie pour garder une marge
        required_gap = cherries_radius + max_candle_extent + min_clearance #additionne le rayon cerise, la demi-largeur bougie et la marge de securiter
        max_inner_radius = max(0.0, cherry_circle_radius - required_gap)#decale le cercle bougies vers interieur a partir du cercle cerise (pour pas de chevauchement)
        placement_radius = min(max_inner_radius, tier_radius * 0.45)#45% du rayon ==> focus sur le centre

    y_base = tiers * tier_height #hauteur du gateau

    created_candles = []

    cmds.undoInfo(openChunk=True)

    try:
        
        root_group = cmds.group(empty=True, name=name)

        for i in range(nbr_candles):#evite de decaler bougie, garder centrage propre
            if nbr_candles == 1:
                x, z = 0.0, 0.0
            else:
                angle = (2 * math.pi / nbr_candles) * i #Meme chose que les cerises
                x = placement_radius * math.cos(angle)
                z = placement_radius * math.sin(angle)

            body, _ = cmds.polyCube( #renvoie polycube
                name=f"Candle_T{tiers}_{i + 1}", #nomme les bougies
                width=candle_width,
                depth=candle_depth,
                height=candle_height,
            )
            cmds.move(x, y_base + (candle_height * 0.5), z, body, absolute=True)#place bougies au centre et sur la base

            parented = cmds.parent(body, root_group)#sousgroupe
            created_candles.append(parented[0] if parented else body)#parenter

        assign_lambert(created_candles, "Candle_Wax", candle_color)#Couleur bougies

    finally:
        cmds.undoInfo(closeChunk=True)

    return created_candles
#-----------------------------------------------------------------------------------------------------------------------

#---------------------------------------------------------------------------------------------------------------------
#Mettre de la couleur sur les etages, les cerises et les chandelles---------------------------------------------------
#Cree et reutilise un materiau lambert et le shading engine dans maya (met a jour la couleur)
def create_lambert(name, color_rgb):
    shader_name = f"{name}_MAT"#nom du shader
    sg_name = f"{name}_SG"#relie reellement faces/objet (shadingGroup)

    if not cmds.objExists(shader_name): #evite de recreer doublon
        shader_name = cmds.shadingNode("lambert", asShader=True, name=shader_name) #creer le shader Lambert et prend le nom reel
    if not cmds.objExists(sg_name):
        sg_name = cmds.sets(renderable=True, noSurfaceShader=True, empty=True, name=sg_name)#cree un shadingEngine pret avoir objet/face
        cmds.connectAttr(f"{shader_name}.outColor", f"{sg_name}.surfaceShader", force=True)#relie la sortie Lambert a surfaceShader
        
    cmds.setAttr(f"{shader_name}.color", color_rgb[0], color_rgb[1], color_rgb[2], type="double3")#creer shader avec color_rgb et si existe deja ==> ecrase ancienne couleur sur shader existant
    return shader_name, sg_name

#Applique ou mettre a jour le materiau Lambert de couleur sur une liste d objet sinon rien si la liste est vide
def assign_lambert(transforms, name, color_rgb):
    if not transforms:
        return
    _, sg = create_lambert(name, color_rgb) #creer ou recupere shader en ignorant le nom shader(_)
    cmds.sets(transforms, edit=True, forceElement=sg) #sg a tous transforme (force l ajout) (retire ancien sg)
#-------------------------------------------------------------------------------------------------------------------
