from constants import CURRENT_USER_PHONE
import flet as ft
from backend import getUser, updateUserField

TITLE = "Edit Account"

def build_page(page: ft.Page) -> ft.Container:
    user             = getUser(CURRENT_USER_PHONE)
    initialName      = user.get("name", "")
    initialVenmo     = user.get("venmoUsername", "")
    initialZelle     = user.get("zelleUsername", "")
    initialCashapp   = user.get("cashappUsername", "")
    
    nameRef    = ft.Ref[ft.TextField]()
    venmoRef   = ft.Ref[ft.TextField]()
    zelleRef   = ft.Ref[ft.TextField]()
    cashappRef = ft.Ref[ft.TextField]()
    
    def onNameChange(e):
        updateUserField(CURRENT_USER_PHONE, "name", e.control.value)
    
    def onVenmoChange(e):
        updateUserField(CURRENT_USER_PHONE, "venmoUsername", e.control.value)
    
    def onZelleChange(e):
        updateUserField(CURRENT_USER_PHONE, "zelleUsername", e.control.value)
    
    def onCashappChange(e):
        updateUserField(CURRENT_USER_PHONE, "cashappUsername", e.control.value)
    
    def onUpdateClick(e):
        updateUserField(CURRENT_USER_PHONE, "name",             nameRef.current.value)
        updateUserField(CURRENT_USER_PHONE, "venmoUsername",    venmoRef.current.value)
        updateUserField(CURRENT_USER_PHONE, "zelleUsername",    zelleRef.current.value)
        updateUserField(CURRENT_USER_PHONE, "cashappUsername",  cashappRef.current.value)
        page.snack_bar = ft.SnackBar(ft.Text("Account info updated"))
        page.snack_bar.open = True
        page.update()
    
    return ft.Container(   # flet webiste used to learn how to return correctly
        expand=True,
        bgcolor=ft.colors.BLACK,
        padding=20,
        content=ft.Column(
            [
                ft.Text("Edit Account", size=24, color=ft.colors.WHITE, weight=ft.FontWeight.BOLD),
                ft.Container(height=20),
                ft.Text("Name", size=14, color=ft.colors.WHITE70, text_align=ft.TextAlign.LEFT),
                ft.TextField(
                    ref=nameRef,
                    hint_text="Enter your name",
                    value=initialName,
                    width=250,
                    border_color=ft.colors.WHITE30,
                    bgcolor="#333333",
                    color=ft.colors.WHITE,
                    content_padding=ft.padding.symmetric(horizontal=10, vertical=12),
                    on_change=onNameChange,
                ),
                ft.Container(height=15),
                ft.Text("Venmo Username", size=14, color=ft.colors.WHITE70, text_align=ft.TextAlign.LEFT),
                ft.TextField(
                    ref=venmoRef,
                    hint_text="Enter your Venmo username",
                    value=initialVenmo,
                    width=250,
                    border_color=ft.colors.WHITE30,
                    bgcolor="#333333",
                    color=ft.colors.WHITE,
                    content_padding=ft.padding.symmetric(horizontal=10, vertical=12),
                    on_change=onVenmoChange,
                ),
                ft.Container(height=15),
                ft.Text("Zelle Username", size=14, color=ft.colors.WHITE70, text_align=ft.TextAlign.LEFT),
                ft.TextField(
                    ref=zelleRef,
                    hint_text="Enter your Zelle username",
                    value=initialZelle,
                    width=250,
                    border_color=ft.colors.WHITE30,
                    bgcolor="#333333",
                    color=ft.colors.WHITE,
                    content_padding=ft.padding.symmetric(horizontal=10, vertical=12),
                    on_change=onZelleChange,
                ),
                ft.Container(height=15),
                ft.Text("Cashapp Username", size=14, color=ft.colors.WHITE70, text_align=ft.TextAlign.LEFT),
                ft.TextField(
                    ref=cashappRef,
                    hint_text="Enter your Cashapp username",
                    value=initialCashapp,
                    width=250,
                    border_color=ft.colors.WHITE30,
                    bgcolor="#333333",
                    color=ft.colors.WHITE,
                    content_padding=ft.padding.symmetric(horizontal=10, vertical=12),
                    on_change=onCashappChange,
                ),
                ft.Container(height=15),
                ft.ElevatedButton(
                    "Update",
                    on_click=onUpdateClick,
                    width=250,
                    style=ft.ButtonStyle(
                        bgcolor=ft.colors.GREEN_ACCENT_400,
                        color=ft.colors.BLACK,
                        shape=ft.RoundedRectangleBorder(radius=8),
                    ),
                ),
            ],
            spacing=10,
            alignment=ft.MainAxisAlignment.START,
            horizontal_alignment=ft.CrossAxisAlignment.START
        )
    )
