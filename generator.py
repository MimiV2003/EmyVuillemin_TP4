
#Import
from maya import cmds
import math

#--------------------------------------------------------------------------------------------------------------------------------------
#CREATION GATEAU
#---------------------------------------------------------------------------------------------------------------------------------------

#Fonction pour creer le gateau! De 1 a 3 etage dans un groupe
def build_cake(tiers=1, base_radius=4.0, tier_height=1.5, radius_step=0.8, subdivisions=24, cake_color=(1.0, 1.0, 1.0),): #Cake color en blanc pour default
    tiers = max(1, min(3, int(tiers)))

    current_y = 0.0
    created_tiers = []

    cmds.undoInfo(openChunk=True)
    try:
        grp_name = cmds.group(empty=True, name="Cake_GRP")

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
            created_tiers.append(cyl_transform)
            current_y += tier_height

        assign_lambert(created_tiers, "Cake_Cream", cake_color)
    finally:
        cmds.undoInfo(closeChunk=True)

    cmds.select(grp_name, replace=True)
    return grp_name
#-----------------------------------------------------------------------------------------------------------------------------

#---------------------------------------------------------------------------------------------------------------------------------
#Creation de cerises sur chaque etage de gateau------------------------------------------------------------------------------------
def cherries_per_tier(nbr_copies=12, tiers=3, base_radius=4.0, tier_height=1.5, radius_step=0.8, edge_margin=0.25, on_top=True, target_floors=None, cherries_radius=0.22, name="Cherries_Cake_GRP", cherry_color=(1.0, 1.0, 1.0),):

    #Etage cible-----------------------------------------------------------
    tiers = max(1, min(3, int(tiers)))
    if target_floors is None:
        target_floors = list(range(1, tiers + 1))
    else:
        target_floors = [t for t in target_floors if 1 <= t <= tiers]
    if not target_floors:
        return []
    
    create_copies = []

    cmds.undoInfo(openChunk=True)
    
    try:

        grp_name = cmds.group(empty=True, name=name)

        for tier_num in target_floors:
            tier_idx = tier_num - 1
            tier_radius = max(0.5, base_radius - (tier_idx * radius_step))
            radius_circle = max(0.1, tier_radius - edge_margin)
            y = (tier_idx + 1) * tier_height if on_top else tier_idx * tier_height

            tier_grp = cmds.group(empty=True, name=f"Cherries_Tier_{tier_num}_GRP")
            tier_grp = cmds.parent(tier_grp, grp_name)[0]

            spheres_tier = []
            for i in range(nbr_copies):
                angle = (2 * math.pi / nbr_copies) * i
                x = radius_circle * math.cos(angle)
                z = radius_circle * math.sin(angle)

                sphere, _ = cmds.polySphere(
                    name=f"Cherry_T{tier_num}_{i + 1}",
                    radius=cherries_radius,
                    subdivisionsX=12,
                    subdivisionsY=8,
                )
                cmds.move(x, y, z, sphere, absolute=True)
                spheres_tier.append(sphere)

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
    
    tiers = max(1, min(3, int(tiers)))
    tier_idx = tiers - 1

    tier_radius = max(0.5, base_radius - (tier_idx * radius_step))
    cherry_circle_radius = max(0.1, tier_radius - edge_margin)

    if circle_radius is not None:
        placement_radius = circle_radius
    elif nbr_candles <= 1:
        placement_radius = 0.0
    else:
        max_candle_extent = max(candle_width, candle_depth) * 0.5
        required_gap = cherries_radius + max_candle_extent + min_clearance
        max_inner_radius = max(0.0, cherry_circle_radius - required_gap)
        placement_radius = min(max_inner_radius, tier_radius * 0.45)

    y_base = tiers * tier_height

    created_candles = []

    cmds.undoInfo(openChunk=True)

    try:
        
        root_group = cmds.group(empty=True, name=name)

        for i in range(nbr_candles):
            if nbr_candles == 1:
                x, z = 0.0, 0.0
            else:
                angle = (2 * math.pi / nbr_candles) * i
                x = placement_radius * math.cos(angle)
                z = placement_radius * math.sin(angle)

            body, _ = cmds.polyCube(
                name=f"Candle_T{tiers}_{i + 1}",
                width=candle_width,
                depth=candle_depth,
                height=candle_height,
            )
            cmds.move(x, y_base + (candle_height * 0.5), z, body, absolute=True)

            parented = cmds.parent(body, root_group)
            created_candles.append(parented[0] if parented else body)

        assign_lambert(created_candles, "Candle_Wax", candle_color)

    finally:
        cmds.undoInfo(closeChunk=True)

    return created_candles
#-----------------------------------------------------------------------------------------------------------------------

#---------------------------------------------------------------------------------------------------------------------
#Mettre de la couleur sur les etages, les cerises et les chandelles---------------------------------------------------
def create_lambert(name, color_rgb):
    shader_name = f"{name}_MAT"
    sg_name = f"{name}_SG"

    if not cmds.objExists(shader_name):
        shader_name = cmds.shadingNode("lambert", asShader=True, name=shader_name)
    if not cmds.objExists(sg_name):
        sg_name = cmds.sets(renderable=True, noSurfaceShader=True, empty=True, name=sg_name)
        cmds.connectAttr(f"{shader_name}.outColor", f"{sg_name}.surfaceShader", force=True)
        
    cmds.setAttr(f"{shader_name}.color", color_rgb[0], color_rgb[1], color_rgb[2], type="double3")
    return shader_name, sg_name


def assign_lambert(transforms, name, color_rgb):
    if not transforms:
        return
    _, sg = create_lambert(name, color_rgb)
    cmds.sets(transforms, edit=True, forceElement=sg)    

