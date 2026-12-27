import flet as ft
from backend import getUser
from constants import CURRENT_USER_PHONE

TITLE = "Profile"

def get_initials(name: str) -> str:
    parts = name.strip().split()
    if not parts:
        return "AA"
    if len(parts)==1:
        return parts[0][0].upper()
    return (parts[0][0]+parts[1][0]).upper()

def build_page(page: ft.Page) -> ft.Container:
    # Refresh user data each time the page is loaded
    user = getUser(CURRENT_USER_PHONE)
    # Use backend avatarInitials if set; otherwise compute from name.
    avatar = user.get("avatarInitials") or get_initials(user.get("name", CURRENT_USER_PHONE))
    name    = user.get("name", CURRENT_USER_PHONE)
    phone   = user.get("phone", CURRENT_USER_PHONE)
    rating  = user.get("rating", "4.8/5 rating")
    venmo   = user.get("venmoUsername", "xxxxx___xx1")
    zelle   = user.get("zelleUsername", "xxxxx___xx1")
    cashapp = user.get("cashappUsername", "xxxxx___xx1")
    
    return ft.Container(
        expand=True,
        padding=20,
        bgcolor=ft.colors.BLACK,
        content=ft.Column(
            [
                ft.Container(height=20),
                # Use backend avatar for the profile page
                ft.Container(
                    alignment=ft.alignment.center,
                    content=ft.CircleAvatar(
                        radius=40,
                        content=ft.Text(
                            avatar,
                            color=ft.colors.WHITE,
                            weight=ft.FontWeight.BOLD
                        ),
                        bgcolor=ft.colors.GREEN_ACCENT_400,
                    ),
                ),
                ft.Container(height=10),
                ft.Text(name, size=18, weight=ft.FontWeight.BOLD,
                        color=ft.colors.WHITE, text_align=ft.TextAlign.CENTER),
                ft.Text(phone, size=14,
                        color=ft.colors.WHITE70, text_align=ft.TextAlign.CENTER),
                ft.Container(height=10),
                ft.Row(
                    [ft.Icon(ft.icons.STAR, color=ft.colors.YELLOW, size=30)]*5,
                    alignment=ft.MainAxisAlignment.CENTER
                ),
                ft.Text(rating, size=14,
                        color=ft.colors.WHITE, text_align=ft.TextAlign.CENTER),
                ft.Container(height=30),
                ft.Column(
                    [
                        ft.TextButton(
                            text=f"Venmo: @{venmo}",
                            style=ft.ButtonStyle(
                                bgcolor=ft.colors.GREEN_ACCENT_400,
                                color=ft.colors.BLUE_500,
                                shape=ft.RoundedRectangleBorder(radius=12),
                            ),
                            width=220,
                        ),
                        ft.TextButton(
                            text=f"Zelle: @{zelle}",
                            style=ft.ButtonStyle(
                                bgcolor=ft.colors.GREEN_ACCENT_400,
                                color=ft.colors.PURPLE_400,
                                shape=ft.RoundedRectangleBorder(radius=12),
                            ),
                            width=220,
                        ),
                        ft.TextButton(
                            text=f"Cashapp: @{cashapp}",
                            style=ft.ButtonStyle(
                                bgcolor=ft.colors.GREEN_ACCENT_400,
                                color=ft.colors.WHITE,
                                shape=ft.RoundedRectangleBorder(radius=12),
                            ),
                            width=220,
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.CENTER,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=12,
                ),
            ],
            alignment=ft.MainAxisAlignment.START,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=10,
        )
    )
