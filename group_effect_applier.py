from krita import Krita
from PyQt5.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QLineEdit,
    QPushButton,
)
from PyQt5.QtCore import QEventLoop, QTimer


# ------------------------------------------------------------------------
# Globals (kept minimal, used to store selected nodes between callbacks)
# ------------------------------------------------------------------------

target_group = None
effect_layer = None

app = Krita.instance()
doc = app.activeDocument()


# ------------------------------------------------------------------------
# Utility
# ------------------------------------------------------------------------

def sleep(milliseconds):
    """Non-blocking sleep using Qt event loop."""
    loop = QEventLoop()
    QTimer.singleShot(milliseconds, loop.quit)
    loop.exec()


# ------------------------------------------------------------------------
# Selection Logic
# ------------------------------------------------------------------------

def select_layers():
    """
    Reads currently selected nodes in Krita.

    - First selected group layer becomes the target group.
    - First non-group layer becomes the effect layer.
    """
    global target_group, effect_layer

    window = app.activeWindow()
    if not window:
        return

    view = window.activeView()
    if not view:
        return

    selected_nodes = view.selectedNodes()

    for layer in selected_nodes:
        if layer.type() == "grouplayer":
            target_group = layer
            textbox_group.setText("GROUP: " + layer.name())
        else:
            effect_layer = layer
            textbox_effect.setText("EFFECT: " + layer.name())


# ------------------------------------------------------------------------
# Execution Logic
# ------------------------------------------------------------------------

def execute():
    """
    Applies the selected effect layer to all visible child nodes
    inside the selected target group.

    Behavior depends on:
    - Whether child is a group layer
    - Whether effect layer is a paint layer
    - Or another layer type (filter, etc.)
    """
    global target_group, effect_layer

    if not target_group or not effect_layer or not doc:
        print("Missing target group or effect layer.")
        return

    print("executing")

    child_nodes = target_group.childNodes()
    visible_children = [
        node for node in child_nodes if node.visible()
    ]

    for child_node in reversed(visible_children):

        # Case 1: Child is a group → just duplicate effect into it
        if child_node.type() == "grouplayer":
            duplicated = effect_layer.duplicate()
            duplicated.setInheritAlpha(True)
            child_node.addChildNode(duplicated, None)

        # Case 2: Effect layer is a paint layer → duplicate and merge directly
        elif effect_layer.type() == "paintlayer":
            duplicated = effect_layer.duplicate()
            target_group.addChildNode(duplicated, child_node)
            duplicated.setInheritAlpha(True)
            duplicated.mergeDown()

        # Case 3: Complex case (e.g., filter layer)
        else:
            layer_name = child_node.name()

            # Create temporary group to avoid merge bugs
            temp_group = doc.createGroupLayer(layer_name)
            target_group.addChildNode(temp_group, child_node)
            target_group.removeChildNode(child_node)

            # Re-parent original child into temp group
            temp_group.addChildNode(child_node, None)

            # Duplicate effect layer into temp group
            duplicated = effect_layer.duplicate()
            duplicated.setInheritAlpha(True)
            temp_group.addChildNode(duplicated, child_node)

            # Create empty paint layer above temp group to merge result
            empty = doc.createNode(layer_name, "paintlayer")
            target_group.addChildNode(empty, temp_group)

            empty.mergeDown()

    # Hide original effect layer after execution
    effect_layer.setVisible(False)

    dialog.close()


# ------------------------------------------------------------------------
# UI Setup
# ------------------------------------------------------------------------

dialog = QDialog()
dialog.setWindowTitle("Effect Applier")
dialog.setModal(False)

layout_main = QVBoxLayout()
layout_textboxes = QVBoxLayout()
layout_buttons = QVBoxLayout()

# Textboxes
textbox_group = QLineEdit(dialog)
textbox_effect = QLineEdit(dialog)

layout_textboxes.addWidget(textbox_group)
layout_textboxes.addWidget(textbox_effect)

# Buttons
button_select = QPushButton("Select", dialog)
button_execute = QPushButton("Execute", dialog)

layout_buttons.addWidget(button_select)
layout_buttons.addWidget(button_execute)

# Connect signals
button_select.clicked.connect(select_layers)
button_execute.clicked.connect(execute)

# Final layout
layout_main.addLayout(layout_textboxes)
layout_main.addLayout(layout_buttons)
dialog.setLayout(layout_main)

dialog.exec_()
