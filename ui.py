#UI tableau

#import
import json
import generator
from maya import cmds
import maya.OpenMayaUI as omui
from shiboken6 import wrapInstance
from PySide6.QtCore import Qt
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
    QCheckBox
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

        #Creation du bouton-------------------------------------------------------------------------------------------
        self.create_btn = QPushButton("Create the cake")
        self.create_btn.clicked.connect(self.on_create_clicked)
        layout.addWidget(self.create_btn)
        #-------------------------------------------------------------------------------------------------------------

    def get_selected_cherry_tiers(self):
        return [
            index + 1
            for index, cb in enumerate(self.cherry_checkboxes)
            if cb.isChecked()
        ]   

    

    def on_create_clicked(self):
        tiers = self.tier_spin.value()
        edge_margin=0.25
        cherries_radius=0.22

        generator.build_cake(tiers=tiers)

        selected_cherry_tiers = self.get_selected_cherry_tiers()
        if selected_cherry_tiers:
            generator.cherries_per_tier(
                tiers=tiers,
                edge_margin=edge_margin, 
                target_floors=selected_cherry_tiers,
                cherries_radius=cherries_radius,
            )

        if self.candle_cb.isChecked():
            generator.candles_top_tier(
                nbr_candles=self.candle_spin.value(),
                tiers=tiers,
                edge_margin=edge_margin,
                cherries_radius=cherries_radius,
            )

















# #A modifier-------------------------------------------------------------------------------------------------------------------------
# SLIDER_STEPS = 100
# DEFAULT_RANGE = (0.1, 5.0)
# DEFAULT_PRESETS = [0.5, 1.0, 3.0]
# NODE = "scaler_presets_node"
# ATTR = "scaler_presets"
 
# def slider_to_scale(position, min_scale, max_scale):
#     return min_scale + (max_scale - min_scale) * position / SLIDER_STEPS
 
 
# def scale_to_slider(scale, min_scale, max_scale):
#     ratio = (scale - min_scale) / (max_scale - min_scale)
#     return round(max(0.0, min(1.0, ratio)) * SLIDER_STEPS)
 
 
# def maya_main_window():
#     pointer = omui.MQtUtil.mainWindow()
#     return wrapInstance(int(pointer), QWidget)
 
# class Scaler(QWidget):
 
#     def __init__(self):
#         super().__init__(maya_main_window())
#         self.setWindowFlags(Qt.Window)
#         self.setWindowTitle("GenerateCake")
#         self.scale_min, self.scale_max = DEFAULT_RANGE
#         self.presets = self.read_presets()
#         self.build_ui()
#         self.connect_selection_changed()
 
#     def connect_selection_changed(self):
#         selection_change_event = "SelectionChanged"
#         self.selection_job = cmds.scriptJob(event=[selection_change_event, self.on_selection_changed])
 
#     def on_selection_changed(self):
#         selected_objects = cmds.ls(selection=True, transforms=True)
#         if not selected_objects:
#             return
 
#         attribute_name = f"{selected_objects[0]}.scaleX"
#         scale_value = cmds.getAttr(attribute_name)
#         self.set_silently(self.scale_spinbox, scale_value)
#         self.sync_slider()
 
#     def read_presets(self):
#         if cmds.objExists(NODE):
#             presets_string = cmds.getAttr(f"{NODE}.{ATTR}")
#             print(presets_string)
#             try:
#                 presets_array = json.loads(presets_string)
#                 return presets_array
#             except:
#                 print(f"invalid json : {presets_string}")
#         return DEFAULT_PRESETS
           
 
#     def build_ui(self):
#         main_layout = QVBoxLayout(self)
#         self.build_spinbox(main_layout)
#         self.build_slider(main_layout)
#         self.build_presets(main_layout)
 
#     def build_spinbox(self, main_layout):
#         spinbox_layout = QHBoxLayout()
#         scale_label = QLabel("Scale :")
#         spinbox_layout.addWidget(scale_label)
#         self.scale_spinbox = QDoubleSpinBox()
#         self.scale_spinbox.setRange(0.01, 1000.0)
#         self.scale_spinbox.setSingleStep(0.1)
#         self.scale_spinbox.setValue(1.0)
#         self.scale_spinbox.setKeyboardTracking(False)
#         spinbox_layout.addWidget(self.scale_spinbox)
#         self.scale_spinbox.valueChanged.connect(self.on_value_typed)
#         main_layout.addLayout(spinbox_layout)
 
#     def build_slider(self, main_layout):
#         self.scale_slider = QSlider(Qt.Horizontal)
#         self.scale_slider.setRange(0, SLIDER_STEPS)
#         main_layout.addWidget(self.scale_slider)
#         self.scale_slider.valueChanged.connect(self.on_slider_moved)
#         self.sync_slider()
 
#     def build_presets(self, main_layout):
#         self.presets_layout = QHBoxLayout()
#         main_layout.addLayout(self.presets_layout)
#         self.refresh_presets()
#         edit_layout = QHBoxLayout()
#         add_button = QPushButton("Add preset")
#         remove_button = QPushButton("Remove preset")
#         edit_layout.addWidget(add_button)
#         edit_layout.addWidget(remove_button)
#         add_button.clicked.connect(self.on_add_preset)
#         remove_button.clicked.connect(self.on_remove_preset)
#         main_layout.addLayout(edit_layout)
 
#     def refresh_presets(self):
#         while self.presets_layout.count():
#             item = self.presets_layout.takeAt(0)
#             item.widget().deleteLater()
#         for value in self.presets:
#             button = QPushButton(f"{value:g}")
#             button.clicked.connect(lambda checked=False, v=value: self.on_preset_clicked(v))
#             self.presets_layout.addWidget(button)
 
#     def remember_presets(self):
#         if not cmds.objExists(NODE):
#             cmds.createNode("network", name=NODE)
#             cmds.addAttr(NODE, longName=ATTR, dataType="string")
 
#         preset_string = "["
#         for index in range(len(self.presets)):
#             preset_string += f"{self.presets[index]}"
#             if index < len(self.presets)-1:
#                 preset_string += ","
#         preset_string += "]"
 
#         cmds.setAttr(f"{NODE}.{ATTR}", preset_string, type="string")
 
#     def set_silently(self, widget, value):
#         widget.blockSignals(True)
#         widget.setValue(value)
#         widget.blockSignals(False)
 
#     def sync_slider(self):
#         position = scale_to_slider(self.scale_spinbox.value(), self.scale_min, self.scale_max)
#         self.set_silently(self.scale_slider, position)
 
#     def sync_spinbox(self, position):
#         scale = slider_to_scale(position, self.scale_min, self.scale_max)
#         self.set_silently(self.scale_spinbox, scale)
 
#     def on_slider_moved(self, position):
#         self.sync_spinbox(position)
#         self.apply_scale(self.scale_spinbox.value())
 
#     def on_value_typed(self, value):
#         if value > self.scale_max:
#             self.scale_max = value
#         if value < self.scale_min:
#             self.scale_min = value
#         self.sync_slider()
#         self.apply_scale(value)
 
#     def on_preset_clicked(self, value):
#         self.set_silently(self.scale_spinbox, value)
#         self.on_value_typed(value)
 
#     def on_add_preset(self):
#         value = round(self.scale_spinbox.value(), 2)
#         if value not in self.presets:
#             self.presets.append(value)
#             self.presets.sort()
#             self.refresh_presets()
#             self.remember_presets()
 
#     def on_remove_preset(self):
#         value = round(self.scale_spinbox.value(), 2)
#         if value in self.presets:
#             self.presets.remove(value)
#             self.refresh_presets()
#             self.remember_presets()
 
#     def apply_scale(self, scale):
#         for obj in cmds.ls(selection=True, transforms=True):
#             cmds.setAttr(f"{obj}.scale", scale, scale, scale)
 
#     def closeEvent(self, event):
#         if cmds.scriptJob(exists=self.selection_job):
#             cmds.scriptJob(kill=self.selection_job, force=True)
#         super().closeEvent(event)
 
# def show_tool():
#     global tool_window
#     try:
#         tool_window.close()
#     except Exception:
#         pass
#     tool_window = Scaler()
#     tool_window.show()
 
# show_tool()