from PyQt6.QtWidgets import (
            QWidget, 
            QMainWindow, 
            QHBoxLayout, 
            QComboBox)

class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        #se pone el nombre de la ventana
        self.setWindowTitle("ConvergeX")
        self.resize(900,550)

        #contenedor principal
        container = QWidget()
        self.setCentralWidget(container)

        #layout horizontal
        main_layout = QHBoxLayout(container)

        #controles izquierdos
        controls_layout = QHBoxLayout()

        self.method_select = QComboBox()
        self.method_select.addItems([
            "Taylor",
            "Bisección",
            "Newton",
            "Interpolación",
        ])

        self.method_select.currentTextChanged.connect(self.run_method)

    def run_method(self) -> None:
        """
        Obtiene la información ingresada por el usuario
        y la muestra en el panel de resultados.

        En una implementación futura, aquí se ejecutarán
        los algoritmos numéricos correspondientes.
        """

        # Método seleccionado en el ComboBox.
        method = self.method_select.currentText()

        # Función o datos escritos por el usuario.
        expr = self.expression_input.text().strip()

        # Tolerancia ingresada.
        tol = self.tol_input.text().strip()

        # Mostrar la información recopilada en el área
        # de resultados.
        self.result_output.setPlainText(
            f"Método: {method}\n"
            f"Entrada: {expr}\n"
            f"Tolerancia: {tol}"
        )
