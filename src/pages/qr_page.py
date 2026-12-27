import flet as ft

TITLE = "My QR Code"

def build_page(page: ft.Page) -> ft.Container:
    return ft.Container(
        expand=True,
        bgcolor=ft.colors.BLACK,
        padding=20,
        content=ft.Column(
            [
                ft.Container(height=40),
                ft.Container(
                    alignment=ft.alignment.center,
                    expand=True,
                    content=ft.Icon(ft.icons.QR_CODE, size=100, color=ft.colors.GREEN_ACCENT_400),
                ),
            ],
            alignment=ft.MainAxisAlignment.START,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=10,
        )
    )
