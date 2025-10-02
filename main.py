# main.py
import flet as ft
from app_manager import AppManager

def main(page: ft.Page):
    # Configuração otimizada para desktop
    page.title = "Sistema de Gestão de Casamentos"
    page.window.width = 1400
    page.window.height = 800
    page.window.min_width = 1200
    page.window.min_height = 700
    page.window.center()
    page.theme_mode = ft.ThemeMode.LIGHT
    page.padding = 25
    page.scroll = ft.ScrollMode.ADAPTIVE
    
    # Iniciar app
    app = AppManager(page)
    app.iniciar_aplicacao()

if __name__ == "__main__":
    ft.app(target=main)