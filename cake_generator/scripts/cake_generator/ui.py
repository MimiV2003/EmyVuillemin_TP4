#UI tableau

#import
import json
#import generator
from cake_generator import generator
from maya import cmds
import maya.OpenMayaUI as omui
from shiboken6 import wrapInstance
from PySide6.QtCore import Qt, QTimer  # Mettre l outil reactif en tout temps.
from PySide6.QtGui import QColor  # Mettre de la couleur sur le gateau.
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QDialog,
    QSpinBox,
    QCheckBox,
    QColorDialog,
)

#----------------------------------------------------------------------------------------------------------


#Main window------------------------------------------------------------------------------------
def maya_main_window():
    pointer = omui.MQtUtil.mainWindow()
    return wrapInstance(int(pointer), QWidget)
#aide a rester dans maya et fermer proprement

#UI pour generer le gateau------------------------------------------------------------------------------------
class CakeGeneratorUI(QDialog):
    def __init__(self, parent= maya_main_window()):
        super().__init__(parent)
        self.setWindowTitle("Cake Generator")
        self.setMinimumWidth(280)

        self.cake_color = (1.0, 1.0, 1.0)#Couleur automatique
        self.cherry_color = (1.0, 1.0, 1.0)
        self.candle_color = (1.0, 1.0, 1.0)

        #Mettre outil en reactif
        self.syncing = False
        self.scene_job = None

        #Garde le live update fluide tout en evitant cmds.delete
        self.timer = QTimer(self)
        self.timer.setSingleShot(True)
        self.timer.setInterval(120)
        self.timer.timeout.connect(self.on_create_clicked)
        #----------------------------------------------------------------------------------------------------

    def build_ui(self):
        
        layout = QVBoxLayout(self)
        #------------------------------------------------------------------------------------

        #Premiere section--------------------------------------------------------------------
        #Etage a gateau-----------------------------------------------------------------------
        tier_layout = QHBoxLayout()
        tier_label = QLabel("Number of floors :")
        self.tier_spin = QSpinBox()
        self.tier_spin.setRange(1, 3)
        self.tier_spin.setValue(3)
        tier_layout.addWidget(tier_label)
        tier_layout.addWidget(self.tier_spin)

        layout.addLayout(tier_layout)#insere ligne complete
        #------------------------------------------------------------------------------------------------------------

        #Deuxieme section--------------------------------------------------------------------------------------------
        #Mettre des cerises selon l etage choisi---------------------------------------------------------------------
        cherry_layout = QHBoxLayout ()
        cherry_layout.addWidget(QLabel("Cherries :"))

        self.cherry_cb_1 = QCheckBox("Floor 1")
        self.cherry_cb_2 = QCheckBox("Floor 2")
        self.cherry_cb_3 = QCheckBox("Floor 3")

        self.cherry_checkboxes = [self.cherry_cb_1, self.cherry_cb_2, self.cherry_cb_3]#les 3 cases a cocher d un coup

        for cb in self.cherry_checkboxes:#en ordre
            cherry_layout.addWidget(cb) #checkboxe cote a cote

        layout.addLayout(cherry_layout)#apparition
        #----------------------------------------------------------------------------------------------------------------------

        #Troisieme section-----------------------------------------------------------------------------------------------------
        #Mettre les bougies seulement sur le plus haut etage-------------------------------------------------------------------

        candle_layout = QHBoxLayout()
        self.candle_cb = QCheckBox("Candles (top tier)")
        self.candle_cb.setChecked(True)

        #Choisir le nbr de bougie entre 1 et 12
        candle_label = QLabel("Count:")
        self.candle_spin = QSpinBox()
        self.candle_spin.setRange(1, 12)
        self.candle_spin.setValue(6)
        self.candle_spin.setEnabled(True)#active spinbox

        self.candle_cb.toggled.connect(self.candle_spin.setEnabled)#si decoche = griser, recoche = actif

        candle_layout.addWidget(self.candle_cb)#case a cocher
        candle_layout.addWidget(candle_label)#etiquette
        candle_layout.addWidget(self.candle_spin)

        layout.addLayout(candle_layout)#apparition
        #----------------------------------------------------------------------------------------------------------------------
        
        #Quatrieme section--------------------------------------------------------------------------------------------
        #Couleur------------------------------------------------------------------------------------------------------
        #Ligne en horizontal avec le label Colors : avec les 3 boutons de chaque objets (Cake, Cherry, Candle)
        color_layout = QHBoxLayout()
        self.cake_color_button = self.color_button("Cake", "cake_color")
        self.cherry_color_button = self.color_button("Cherries", "cherry_color")
        self.candle_color_button = self.color_button("Candles", "candle_color")

        color_layout.addWidget(QLabel("Colors :"))
        color_layout.addWidget(self.cake_color_button)
        color_layout.addWidget(self.cherry_color_button)
        color_layout.addWidget(self.candle_color_button)
        layout.addLayout(color_layout)
        #-----------------------------------------------------------------------------------------------------------------

        #Creation du bouton-------------------------------------------------------------------------------------------
        self.create_btn = QPushButton("Create the cake")
        self.create_btn.clicked.connect(self.on_create_clicked)
        layout.addWidget(self.create_btn)
        #-------------------------------------------------------------------------------------------------------------

        #Update changement dans window-------------------------------------------------------------------------------
        #Branche les changements des etages, les bougies et les cerises dans le schedule_update et enregistre dans scriptJob
        self.tier_spin.valueChanged.connect(self.schedule_update)
        self.candle_cb.toggled.connect(self.schedule_update)
        self.candle_spin.valueChanged.connect(self.schedule_update)

        for cb in self.cherry_checkboxes:
            cb.toggled.connect(self.schedule_update)

        self.scene_job = cmds.scriptJob(event=["NewSceneOpened", self.on_scene_changed])#chaque nouvelle scene, garde le self.scene_job pour supprimer proprement closeEvent()
        #-------------------------------------------------------------------------------------------------------------


    #----------------------------------------------------------------------------------------------------------------    
    #Chaque case son index, garde seulement cases actuellement cocher-------------------------------------------------------------------
    def get_selected_cherry_tiers(self):
        return [
            index + 1 #convertit index 0 a 1
            for index, cb in enumerate(self.cherry_checkboxes)
            if cb.isChecked()
        ]   
    #--------------------------------------------------------------------------------------------------------------
    
    #------------------------------------------------------------------------------------------------------------------
    #Bouton pour mettre de la couleur sur le gateau
    #Creer un QPushButton avec texte et un attache callback local ==> (pick_color) qui ouvre le selecteur de couleur Qt + met a jour etat outil
    def color_button(self, label, attr_name):
        button = QPushButton(label)
        
        def pick_color():
            initial = QColor(255, 255, 255) #255 = #ffffff ==> Default en blanc.
            chosen = QColorDialog.getColor(initial, self, f"Choose {label}")#titre fenetre
            if chosen.isValid():
                rgb = (chosen.redF(), chosen.greenF(), chosen.blueF())
                setattr(self, attr_name, rgb)
                self.apply_shader_color_if_exists(attr_name)
                self.schedule_update()
                button.setToolTip(f"RGB: {rgb[0]:.2f}, {rgb[1]:.2f}, {rgb[2]:.2f}")#valeur normaliser (info bulle du bouton couleur pour afficher composant)

        button.clicked.connect(pick_color)
        return button
    #---------------------------------------------------------------------------------------------------------------------

    #Le bouton por creer le gateau---------------------------------------------------------------------------
    #Lit les reglages de ui, efface ancienne groupe sils existent et regenere
    #Apres cliquer le bouton create, on peut faire le ctrl + z une seule fois
    def on_create_clicked(self):
        tiers = self.tier_spin.value()
        edge_margin=0.25
        cherries_radius=0.22

        cmds.undoInfo(openChunk=True)
        try:
            for grp in ("Cake_GRP", "Cherries_Cake_GRP", "Candles_Cake_GRP"):
                if cmds.objExists(grp):
                    cmds.delete(grp)

            generator.build_cake(tiers=tiers, cake_color=self.cake_color)

            selected_cherry_tiers = [t for t in self.get_selected_cherry_tiers() if t <= tiers]
            if selected_cherry_tiers:
                generator.cherries_per_tier(
                    tiers=tiers,
                    edge_margin=edge_margin, 
                    target_floors=selected_cherry_tiers,
                    cherries_radius=cherries_radius,
                    cherry_color=self.cherry_color,
                )

            if self.candle_cb.isChecked():
                generator.candles_top_tier(
                    nbr_candles=self.candle_spin.value(),
                    tiers=tiers,
                    edge_margin=edge_margin,
                    cherries_radius=cherries_radius,
                    candle_color=self.candle_color,
                )
        finally:
            cmds.undoInfo(closeChunk=True)
    #--------------------------------------------------------------------------------

    #Update----------------------------------------------------------------------------------------------
    def schedule_update(self):
        if not self.syncing:
            self.timer.start()

    #Appliquer couleur si il existe-------------------------------------------------------------------------------
    #Met a jour immediatement la couleur
    def apply_shader_color_if_exists(self, attr_name):
        shaders = {"cake_color": ("Cake_Cream_MAT", self.cake_color), "cherry_color": ("Cherry_Color_MAT", self.cherry_color), "candle_color": ("Candle_Wax_MAT", self.candle_color),}
        mat, rgb = shaders.get(attr_name, (None, None))
        if mat and cmds.objExists(mat):
            cmds.setAttr(f"{mat}.color", rgb[0], rgb[1], rgb[2], type="double3")

    #Scene changer------------------------------------------------------------------------------------------------
    #Renitialise proprement interface lors d un changement de scene
    def on_scene_changed(self):
        self.timer.stop()#annule mise a jour
        self.syncing = True
        try:
            self.tier_spin.setValue(3)#remet nbr etage
        finally:
            self.syncing = False

    #Fermer--------------------------------------------------------------------------------------------
    #Nettoie proprement les ressources maya
    def closeEvent(self, event):
        self.timer.stop()
        if self.scene_job and cmds.scriptJob(exists=self.scene_job):
            cmds.scriptJob(kill=self.scene_job, force=True)
            self.scene_job = None #efface reference
        super().closeEvent(event)
        #---------------------------------------------------------------------------------------------





