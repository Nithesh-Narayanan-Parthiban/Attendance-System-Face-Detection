import sys
import sqlite3
from PyQt6.QtWidgets import QApplication, QWidget, QVBoxLayout, QPushButton, QTableWidget, QTableWidgetItem, QInputDialog, QMessageBox

class DatabaseViewer(QWidget):
    def __init__(self):
        super().__init__()

        self.init_ui()

        # Establish a connection to the SQLite database
        self.conn = sqlite3.connect("rig.db")  # Change to your actual database path
        self.cursor = self.conn.cursor()

    def init_ui(self):
        self.setWindowTitle("Database Viewer")
        self.setGeometry(100, 100, 600, 400)

        layout = QVBoxLayout()

        # Button for 'members' table
        self.btn_members = QPushButton("Show Members")
        self.btn_members.clicked.connect(self.show_members)
        layout.addWidget(self.btn_members)

        # Button for 'log' table
        self.btn_log = QPushButton("Show Log")
        self.btn_log.clicked.connect(self.show_log)
        layout.addWidget(self.btn_log)

        # Button for 'signin' table (disabled)
        self.btn_signin = QPushButton("Show Signin (Disabled)")
        self.btn_signin.setEnabled(False)  # Disabled button
        layout.addWidget(self.btn_signin)

        # Button to delete specific member record
        self.btn_delete_member = QPushButton("Delete Specific Member Record")
        self.btn_delete_member.clicked.connect(self.delete_member_record)
        layout.addWidget(self.btn_delete_member)

        # Button to delete specific log record
        self.btn_delete_log = QPushButton("Delete Specific Log Record")
        self.btn_delete_log.clicked.connect(self.delete_log_record)
        layout.addWidget(self.btn_delete_log)

        # Button to clear all logs
        self.btn_clear_all_logs = QPushButton("Clear All Logs")
        self.btn_clear_all_logs.clicked.connect(self.clear_all_logs)
        layout.addWidget(self.btn_clear_all_logs)

        # Table to display the data
        self.table = QTableWidget(self)
        layout.addWidget(self.table)

        self.setLayout(layout)

    def show_members(self):
        self.cursor.execute("SELECT * FROM members")
        rows = self.cursor.fetchall()

        # Set up the table with the fetched data
        self.table.setRowCount(len(rows))
        if rows:
            self.table.setColumnCount(len(rows[0]))

        for i, row in enumerate(rows):
            for j, val in enumerate(row):
                self.table.setItem(i, j, QTableWidgetItem(str(val)))

    def show_log(self):
        self.cursor.execute("SELECT * FROM log")
        rows = self.cursor.fetchall()

        # Set up the table with the fetched data
        self.table.setRowCount(len(rows))
        if rows:
            self.table.setColumnCount(len(rows[0]))

        for i, row in enumerate(rows):
            for j, val in enumerate(row):
                self.table.setItem(i, j, QTableWidgetItem(str(val)))

    def delete_member_record(self):
        # Check if a record is selected
        selected_row = self.table.currentRow()
        if selected_row == -1:
            QMessageBox.warning(self, "Selection Error", "Please select a record to delete.")
            return
        
        # Get the primary key value (studentid) from the first column (assuming it's the first column)
        student_id = self.table.item(selected_row, 0).text()
        
        # Confirm deletion
        reply = QMessageBox.question(self, 'Delete Member Record', f"Are you sure you want to delete the member record with student ID {student_id}?",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No, 
                                     QMessageBox.StandardButton.No)
        
        if reply == QMessageBox.StandardButton.Yes:
            # Delete from the members table
            self.cursor.execute("DELETE FROM members WHERE studentid = ?", (student_id,))
            self.conn.commit()

            # Refresh the table view after deletion
            self.show_members()

            # Show success message
            QMessageBox.information(self, "Success", "Member record deleted successfully.")

    def delete_log_record(self):
        # Check if a record is selected
        selected_row = self.table.currentRow()
        if selected_row == -1:
            QMessageBox.warning(self, "Selection Error", "Please select a log record to delete.")
            return
        
        # Get the primary key value (logid) from the first column (assuming it's the first column)
        log_id = self.table.item(selected_row, 0).text()

        # Confirm deletion
        reply = QMessageBox.question(self, 'Delete Log Record', f"Are you sure you want to delete the log record with Log ID {log_id}?",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No, 
                                     QMessageBox.StandardButton.No)

        if reply == QMessageBox.StandardButton.Yes:
            # Delete from the log table
            self.cursor.execute("DELETE FROM log WHERE logid = ?", (log_id,))
            self.conn.commit()

            # Refresh the table view after deletion
            self.show_log()

            # Show success message
            QMessageBox.information(self, "Success", "Log record deleted successfully.")

    def clear_all_logs(self):
        # Confirm clearing all logs
        reply = QMessageBox.question(self, 'Clear All Logs', "Are you sure you want to clear all log records?",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No, 
                                     QMessageBox.StandardButton.No)

        if reply == QMessageBox.StandardButton.Yes:
            # Delete all records from the log table
            self.cursor.execute("DELETE FROM log")
            self.conn.commit()

            # Refresh the table view after deletion
            self.show_log()

            # Show success message
            QMessageBox.information(self, "Success", "All log records cleared successfully.")

if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = DatabaseViewer()
    window.show()
    sys.exit(app.exec())