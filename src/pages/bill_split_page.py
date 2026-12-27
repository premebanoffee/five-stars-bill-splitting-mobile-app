import flet as ft
from .billSplitHome import BillSplitFlow

TITLE = "Bill Splitter"

def build_page(page: ft.Page) -> ft.Container:
    """
    Host-app entry point.  Simply wrap the BillSplitFlow widget so the
    outer navigation shell treats it like any other page.
    """
    return BillSplitFlow(page)
