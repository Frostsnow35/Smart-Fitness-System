#coding:utf-8

import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

def main():
    from src.gui.login_window import LoginWindow
    app = LoginWindow()
    app.run()

if __name__ == "__main__":
    main()

