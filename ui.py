#UI tableau

#import
import json
import generator
from maya import cmds
import maya.OpenMayaUI as omui
from shiboken6 import wrapInstance
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor #Essai de mettre de la couleur sur le gateau
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QDoubleSpinBox,
    QSlider,
    QPushButton,
    QDialog,
    QSpinBox,
    QCheckBox,
    QColorDialog,
 )

def maya_main_window():
    pointer = omui.MQtUtil.mainWindow()
    return wrapInstance(int(pointer), QWidget)

#UI pour generer le gateau------------------------------------------------------------------------------------
class CakeGeneratorUI(QDialog):
    def __init__(self, parent= maya_main_window()):
        super().__init__(parent)
        self.setWindowTitle("Cake Generator")
        self.setMinimumWidth(280)
        self.cake_color = (1.0, 1.0, 1.0)
        self.cherry_color = (1.0, 1.0, 1.0)
        self.candle_color = (1.0, 1.0, 1.0)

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
        layout.addLayout(tier_layout)

        #------------------------------------------------------------------------------------------------------------
        #Deuxieme section--------------------------------------------------------------------------------------------
        #Mettre des cerises selon l etage choisi---------------------------------------------------------------------

        cherry_layout = QHBoxLayout ()
        cherry_layout.addWidget(QLabel("Cherries :"))

        self.cherry_cb_1 = QCheckBox("Floor 1")
        self.cherry_cb_2 = QCheckBox("Floor 2")
        self.cherry_cb_3 = QCheckBox("Floor 3")

        self.cherry_checkboxes = [self.cherry_cb_1, self.cherry_cb_2, self.cherry_cb_3]

        for cb in self.cherry_checkboxes:
            cherry_layout.addWidget(cb)

        layout.addLayout(cherry_layout)

        #----------------------------------------------------------------------------------------------------------------------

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
        self.candle_spin.setEnabled(True)

        self.candle_cb.toggled.connect(self.candle_spin.setEnabled)

        candle_layout.addWidget(self.candle_cb)
        candle_layout.addWidget(candle_label)
        candle_layout.addWidget(self.candle_spin)
        layout.addLayout(candle_layout)
        #----------------------------------------------------------------------------------------------------------------------
        
        #Quatrieme section--------------------------------------------------------------------------------------------
        #Couleur------------------------------------------------------------------------------------------------------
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


    #----------------------------------------------------------------------------------------------------------------    
    #Aide a bien placer les checkboxes des cerises-------------------------------------------------------------------
    def get_selected_cherry_tiers(self):
        return [
            index + 1
            for index, cb in enumerate(self.cherry_checkboxes)
            if cb.isChecked()
        ]   
    #--------------------------------------------------------------------------------------------------------------
    
    #------------------------------------------------------------------------------------------------------------------
    #Essayer bouton pour mettre de la couleur sur le gateau
    def color_button(self, label, attr_name):
        button = QPushButton(label)
        
        def pick_color():
            initial = QColor(255, 255, 255) #255 = #ffffff ==> Default en blanc.
            chosen = QColorDialog.getColor(initial, self, f"Choose {label}")
            if chosen.isValid():
                rgb = (chosen.redF(), chosen.greenF(), chosen.blueF())
                setattr(self, attr_name, rgb)
                button.setToolTip(f"RGB: {rgb[0]:.2f}, {rgb[1]:.2f}, {rgb[2]:.2f}")

        button.clicked.connect(pick_color)
        return button
    #---------------------------------------------------------------------------------------------------------------------

    #Le bouton por creer le gateau---------------------------------------------------------------------------
    def on_create_clicked(self):
        tiers = self.tier_spin.value()
        edge_margin=0.25
        cherries_radius=0.22

        generator.build_cake(tiers=tiers, cake_color=self.cake_color)

        selected_cherry_tiers = self.get_selected_cherry_tiers()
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





