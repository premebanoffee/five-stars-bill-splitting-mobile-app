import flet as ft
from backend import getAccountActivity
from constants import CURRENT_USER_PHONE

TITLE = "Account Transactions"

def build_page(page: ft.Page) -> ft.Container:
    accountActivity = getAccountActivity(CURRENT_USER_PHONE)
    
    def transactionEntry(dateText, titleText, emoji=""):
        return ft.Column(
            [
                ft.Text(dateText, color=ft.colors.WHITE70, size=14),
                ft.Text(f"{titleText} {emoji}", color=ft.colors.WHITE, size=18, weight=ft.FontWeight.BOLD),
                ft.Divider(thickness=1, color=ft.colors.WHITE24),
            ],
            spacing=5
        )
    
    controlsList = []
    if accountActivity:
        for dateStr, description in accountActivity:
            controlsList.append(transactionEntry(dateStr, description))
    else:
        controlsList.append(ft.Text("No recent transactions", color=ft.colors.WHITE70))
    
    return ft.Container(
        expand=True,
        width=page.width,
        bgcolor=ft.colors.BLACK,
        padding=20,
        content=ft.Column(controlsList, scroll=ft.ScrollMode.AUTO, spacing=0)
    )