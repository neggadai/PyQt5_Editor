import sys
from pathlib import Path
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QTextEdit, QAction, QFileDialog, QMessageBox,
    QFontDialog, QColorDialog, QLabel, QWidget, QVBoxLayout
)
from PyQt5.QtGui import QPixmap
from PyQt5.QtCore import QMimeData, Qt


class TextEditor(QMainWindow):
    file_path = ''
    first_save = True
    changes_made = False

    def __init__(self):
        super().__init__()

        self.setWindowTitle("Text Editor")

        central_widget = QWidget()
        layout = QVBoxLayout(central_widget)

        self.editor = QTextEdit()
        self.clip = QApplication.clipboard()

        self.label = QLabel()
        self.label.setAlignment(Qt.AlignCenter)
        self.label.setScaledContents(True)

        layout.addWidget(self.editor, stretch=2)
        layout.addWidget(self.label, stretch=3)

        self.setCentralWidget(central_widget)
        self.resize(500, 600)

        self.init_menus()
        self.init_toolbars()
        self.init_status()
        self.setup_actions()

    
        image_path = Path(__file__).parent / "first_image.png"
        if image_path.exists():
            self.set_image(str(image_path), self.label)
        else:
            print(f"⚠ Изображение {image_path} не найдено, пропускаем.")

        self.editor.textChanged.connect(self.mark_unsaved)

    def init_menus(self):
        self.menu_file = self.menuBar().addMenu("Файл")
        self.menu_edit = self.menuBar().addMenu("Редактировать")
        self.menu_info = self.menuBar().addMenu("О программе")

    def init_toolbars(self):
        self.toolbar_file = self.addToolBar("Файл")
        self.toolbar_edit = self.addToolBar("Редактирование")

    def init_status(self):
        self.statusBar().showMessage("Готов к работе")

    def setup_actions(self):
        home_dir = str(Path.home()) 

        self.act_new = QAction("Новый", self)
        self.act_new.setShortcut("Ctrl+N")
        self.act_new.triggered.connect(self.create_new)

        self.act_open = QAction("Открыть", self)
        self.act_open.setShortcut("Ctrl+O")
        self.act_open.triggered.connect(lambda: self.open_file(home_dir))

        self.act_save = QAction("Сохранить", self)
        self.act_save.setShortcut("Ctrl+S")
        self.act_save.triggered.connect(lambda: self.save(self.editor.toHtml()))

        self.act_save_as = QAction("Сохранить как", self)
        self.act_save_as.setShortcut("Ctrl+Shift+S")
        self.act_save_as.triggered.connect(lambda: self.save_as(self.editor.toHtml(), home_dir))

        self.act_exit = QAction("Выход", self)
        self.act_exit.setShortcut("Ctrl+Q")
        self.act_exit.triggered.connect(self.exit_editor)

        self.act_cut = QAction("Вырезать", self)
        self.act_cut.setShortcut("Ctrl+X")
        self.act_cut.triggered.connect(self.cut_text)

        self.act_copy = QAction("Копировать", self)
        self.act_copy.setShortcut("Ctrl+C")
        self.act_copy.triggered.connect(self.copy_text)

        self.act_paste = QAction("Вставить", self)
        self.act_paste.setShortcut("Ctrl+V")
        self.act_paste.triggered.connect(self.paste_text)

        self.act_font = QAction("Шрифт", self)
        self.act_font.setShortcut("Ctrl+T")
        self.act_font.triggered.connect(self.change_font)

        self.act_color = QAction("Цвет", self)
        self.act_color.setShortcut("Ctrl+R")
        self.act_color.triggered.connect(self.change_color)

        self.act_about = QAction("О Qt", self)
        self.act_about.triggered.connect(lambda: QMessageBox.aboutQt(self, "О Qt"))

        self.menu_file.addActions([self.act_new, self.act_open, self.act_save, self.act_save_as])
        self.menu_file.addSeparator()
        self.menu_file.addAction(self.act_exit)

        self.menu_edit.addActions([self.act_cut, self.act_copy, self.act_paste])
        self.menu_edit.addSeparator()
        self.menu_edit.addActions([self.act_font, self.act_color])

        self.menu_info.addAction(self.act_about)

        for action in [self.act_new, self.act_open, self.act_save, self.act_save_as]:
            self.toolbar_file.addAction(action)

        for action in [self.act_cut, self.act_copy, self.act_paste, self.act_font, self.act_color]:
            self.toolbar_edit.addAction(action)

    def mark_unsaved(self):
        self.changes_made = True

    def create_new(self):
        if self.changes_made:
            answer = QMessageBox.question(self, "Сохранить?", "Сохранить изменения перед созданием нового файла?",
                                          QMessageBox.Yes | QMessageBox.No | QMessageBox.Cancel)
            if answer == QMessageBox.Yes:
                self.save(self.editor.toHtml())
            elif answer == QMessageBox.Cancel:
                return
        self.editor.clear()
        self.changes_made = False
        self.first_save = True
        self.file_path = ''

    def open_file(self, home_dir):
        if self.changes_made:
            result = QMessageBox.question(self, "Сохранить?", "Сохранить текущие изменения?",
                                          QMessageBox.Yes | QMessageBox.No | QMessageBox.Cancel)
            if result == QMessageBox.Yes:
                self.save(self.editor.toHtml())
            elif result == QMessageBox.Cancel:
                return

        file_name, _ = QFileDialog.getOpenFileName(self, "Открыть файл", home_dir, "HTML/TXT (*.html *.txt *.log)")
        if file_name:
            with open(file_name, 'r', encoding='utf-8') as f:
                content = f.read()
                self.editor.setText(content)
                self.file_path = file_name
                self.first_save = False
                self.changes_made = False

    def save(self, data):
        if self.first_save:
            self.save_as(data, str(Path.home()))
        else:
            with open(self.file_path, 'w', encoding='utf-8') as f:
                f.write(data)
            self.changes_made = False

    def save_as(self, data, home_dir):
        path, _ = QFileDialog.getSaveFileName(self, "Сохранить как", home_dir, "HTML/TXT (*.html *.txt *.log)")
        if path:
            with open(path, 'w', encoding='utf-8') as f:
                f.write(data)
            self.file_path = path
            self.first_save = False
            self.changes_made = False

    def exit_editor(self):
        if self.changes_made:
            user_choice = QMessageBox.question(self, "Выход", "Сохранить изменения перед выходом?",
                                               QMessageBox.Yes | QMessageBox.No | QMessageBox.Cancel)
            if user_choice == QMessageBox.Yes:
                self.save(self.editor.toHtml())
                self.close()
            elif user_choice == QMessageBox.No:
                self.close()
        else: 
            self.close()
            
    def closeEvent(self, event):
        if self.changes_made:
            reply = QMessageBox.question(self, "Выход", "Сохранить изменения перед выходом?",
                                         QMessageBox.Yes | QMessageBox.No | QMessageBox.Cancel)
            if reply == QMessageBox.Yes:
                self.save(self.editor.toHtml())
                event.accept()
            elif reply == QMessageBox.No:
                event.accept()
            else:
                event.ignore()

    def cut_text(self):
        cursor = self.editor.textCursor()
        if cursor.hasSelection:
            mime = QMimeData()
            mime.setHtml(cursor.selection().toHtml())
            self.clip.setMimeData(mime)
            cursor.removeSelectedText()

    def copy_text(self):
        cursor = self.editor.textCursor()
        if cursor.hasSelection:
            mime = QMimeData()
            mime.setHtml(cursor.selection().toHtml())
            self.clip.setMimeData(mime)

    def paste_text(self):
        mime = self.clip.mimeData()
        if mime and mime.hasHtml:
            self.editor.insertHtml(mime.html())
        if mime and mime.hasText:
            self.editor.insertPlainText(mime.text())
    def change_font(self):
        selected_font, ok = QFontDialog.getFont()
        if ok:
            self.editor.setFont(selected_font)

    def change_color(self):
        color = QColorDialog.getColor()
        if color.isValid():
            self.editor.setTextColor(color)

    def set_image(self, image, canva):
        pixmapImage = QPixmap(image)
        pixmapImage = pixmapImage.scaled(500, 700,
                                         Qt.AspectRatioMode.KeepAspectRatio,
                                         Qt.TransformationMode.SmoothTransformation
                                         )
        canva.setPixmap(pixmapImage)
        canva.resize(500, 700)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = TextEditor()
    window.show()
    sys.exit(app.exec_())
