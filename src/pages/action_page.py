import flet as ft
from backend import getContacts, updateContactAmount, getUser
from constants import CURRENT_USER_PHONE
import threading

TITLE = "Send / Request"

#title logic was created using Chat GPT

def build_page(page: ft.Page) -> ft.Container:
    currentAmount = "0"
    selectedMode  = "send"

    amountDisplay = ft.Text(
        "$0",
        size=56,
        weight=ft.FontWeight.W_300,
        color=ft.colors.WHITE,
        text_align=ft.TextAlign.CENTER,
    )
    personSearch = ft.TextField(
        hint_text="To: Name, $Cashtag, Phone, Email",
        prefix_icon=ft.icons.SEARCH,
        bgcolor=ft.colors.with_opacity(0.1, ft.colors.WHITE),
        border_radius=10,
        content_padding=ft.padding.symmetric(horizontal=15, vertical=12),
        text_size=16,
        cursor_color=ft.colors.GREEN_ACCENT_400,
    )
    modeToggle = ft.SegmentedButton(
        allow_empty_selection=False,
        show_selected_icon=False,
        selected={"send"},
        on_change=None,  
        segments=[
            ft.Segment(value="send",    label=ft.Text("Send")),
            ft.Segment(value="request", label=ft.Text("Request")),
        ],
        style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=8)),
    )
    
    payButton = ft.ElevatedButton(   # chat was used to edit the spacing of the send button
        text="Send",
        on_click=None,  
        style=ft.ButtonStyle(
            shape=ft.RoundedRectangleBorder(radius=10),
            padding=ft.padding.symmetric(vertical=14),
        ),
        bgcolor=ft.colors.GREEN_ACCENT_400,
        color=ft.colors.BLACK,
        width=(page.window.width or 390) - 40,
        disabled=True,
    )

    user = getUser(CURRENT_USER_PHONE)
    contactsObjs = getContacts(CURRENT_USER_PHONE)
    contactsList = [{"name": c.name, "phone": c.phone, "balance": c.amount} for c in contactsObjs]

    def updateAmount(e):
        nonlocal currentAmount
        d = e.control.data
        if d == "backspace":
            currentAmount = currentAmount[:-1] if len(currentAmount) > 1 else "0"
        elif d == "." and "." not in currentAmount:
            currentAmount += "."
        elif d.isdigit():
            currentAmount = d if currentAmount == "0" else (currentAmount + d)[:10]
        if "." in currentAmount:
            p, q = currentAmount.split(".", 1)
            currentAmount = f"{p}.{q[:2]}"
        amountDisplay.value = f"${currentAmount}"
        try:
            payButton.disabled = float(currentAmount) <= 0
        except ValueError:
            payButton.disabled = True
        page.update()

    def handleModeChange(e):
        nonlocal selectedMode
        sel = e.control.selected
        selectedMode = next(iter(sel)) if sel else "send"
        payButton.text = "Send" if selectedMode == "send" else "Request"
        page.update()

    def onPayClick(e):     
        nonlocal currentAmount

        target_phone = personSearch.value.strip()
        if not target_phone:
            page.snack_bar = ft.SnackBar(ft.Text("Please enter a valid phone number."))
            page.snack_bar.open = True
            page.update()
            return

        try:
            amount = float(currentAmount)
            if amount <= 0:
                raise ValueError("Amount must be greater than zero.")
        except ValueError:
            page.snack_bar = ft.SnackBar(ft.Text("Please enter a valid amount."))
            page.snack_bar.open = True
            page.update()
            return
        
        confirmPhoneExists = None
        for c in contactsList:
            if c["phone"] == target_phone:
                confirmPhoneExists = target_phone

        if confirmPhoneExists == None:
            page.snack_bar = ft.SnackBar(ft.Text(f"No contact found with phone number: {target_phone}"))
            page.snack_bar.open = True
            page.update()
            return

        try:
            if selectedMode == "send":
                updateContactAmount(CURRENT_USER_PHONE, target_phone, -amount)
            else:
                updateContactAmount(CURRENT_USER_PHONE, target_phone, amount)
            print("updateContactAmount call finished.")
        except Exception as backend_error:
            print(f"Error calling backend updateContactAmount: {backend_error}")
            page.snack_bar = ft.SnackBar(ft.Text(f"Backend Error: {backend_error}"))
            page.snack_bar.open = True
            page.update()
            return

        original_text = payButton.text
        payButton.text = "Sent!"
        payButton.disabled = True
        page.update()

        def resetButton():
            payButton.text = original_text
            payButton.disabled = False
            page.update()

        timer = threading.Timer(3.0, resetButton) 
        timer.start() 
        print("3-second timer started.")  

        currentAmount = "0"
        amountDisplay.value = "$0"
        payButton.disabled = True
        page.update()


    modeToggle.on_change = handleModeChange
    payButton.on_click     = onPayClick

    runs, hsp, vsp, ar = 3, 8, 6, 1.4
    keys = ["1","2","3","4","5","6","7","8","9",".","0","backspace"]
    btns = []
    for ch in keys:
        ctrl = (
            ft.IconButton(
                icon=ft.icons.BACKSPACE_OUTLINED,
                data=ch,
                on_click=updateAmount,
                style=ft.ButtonStyle(
                    shape=ft.CircleBorder(),
                    padding=20,
                    bgcolor=ft.colors.with_opacity(0.15, ft.colors.WHITE),
                    overlay_color=ft.colors.with_opacity(0.1, ft.colors.WHITE),
                ),
            ) if ch == "backspace"
            else ft.TextButton(
                content=ft.Text(ch, style=ft.TextStyle(size=24, weight=ft.FontWeight.W_300, color=ft.colors.WHITE)),
                data=ch,
                on_click=updateAmount,
                style=ft.ButtonStyle(
                    shape=ft.CircleBorder(),
                    padding=20,
                    bgcolor=ft.colors.with_opacity(0.15, ft.colors.WHITE),
                    overlay_color=ft.colors.with_opacity(0.1, ft.colors.WHITE),
                ),
            )
        )
        btns.append(ft.Container(ctrl, alignment=ft.alignment.center))

    rows  = (len(btns) + runs - 1) // runs
    avail = (page.window.width or 390) - 40
    cellW = (avail - hsp * (runs - 1)) / runs
    gridH = int(rows * (cellW / ar) + vsp * (rows - 1))

    numpad = ft.GridView(
        runs_count=runs,
        controls=btns,
        spacing=hsp,
        run_spacing=vsp,
        child_aspect_ratio=ar,
        expand=False,
        padding=0,
    )

    return ft.Container(     # used flet website to learn how to return the page correctly
        expand=True,
        padding=ft.padding.only(left=20, right=20, top=10),
        content=ft.Column(
            [
                ft.Column(
                    [
                        personSearch,
                        ft.Container(height=8),
                        modeToggle,
                        ft.Container(height=8),
                        ft.Container(amountDisplay, alignment=ft.alignment.center),
                    ],
                    spacing=6,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                ft.Container(numpad, height=gridH),
                ft.Container(payButton, alignment=ft.alignment.center),
            ],
            spacing=0,
            expand=True,
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        ),
    )
