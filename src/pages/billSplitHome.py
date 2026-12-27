from __future__ import annotations
import flet as ft
import subprocess, sys

from billSplitAPICall  import compressImage, turnImageToText
from billSplitBillCalc import calculateBillAmount, turnTextToDict
from billSplitFunctions import Food, calcByFoodItem, splitEqually
from backend import (
    getContacts, updateContactAmount, addAccountActivity
)
from config import RECEIPT_PHOTO, ROOT
from constants import CURRENT_USER_PHONE

YOU = "You"

class BillSplitFlow(ft.Container):
    """
    Drop-in widget that embeds the complete bill-split flow.
    It never touches the host page’s route or view-stack.
    """

    def __init__(self, host_page: ft.Page):
        super().__init__(expand=True)
        self._p: ft.Page = host_page

        # ingest friend list once (they rarely change during a split)
        self.friends = getContacts(CURRENT_USER_PHONE)

        self.receipt_path: str | None = None
        self.raw_bill_amount: float | None = None
        self.default_foods: dict[str, float] | None = None
        self.tax_val: float = 0.0
        self.tip_val: float = 0.0
        self.selected_friends: list = []      # track Who Ate selection
        self.dict_food_to_user: dict[str, set[str]] = {}

        self._route = "choose"
        self._routes: dict[str, callable[[], ft.View | ft.Control]] = {
            "choose":             self._view_choose,
            "camera":             self._view_camera,
            "uploadImage":        self._view_upload,
            "selectPeople":       self._view_select_people,
            "displayTotal":       self._view_total_amount,
            "splitEqually":       self._view_split_equally,
            "splitByItem":        self._view_split_by_item,
            "displayOverview":    self._view_final_overview,
            "error":              self._view_error,
        }

        # visual root: just keep swapping single child
        self.content = ft.Container(expand=True)
        self._swap()                         # first draw

    def _go(self, dest: str):
        """Internal navigation."""
        self._route = dest
        self._swap()

    def _swap(self):
        """Re-build view for current route."""
        self.content = self._routes[self._route]()
        # Instead of updating this control directly (it’s not on the page yet),
        # update the host page so it will re-render our new self.content.
        self._p.update()

    # 1. CHOOSE HOW TO UPLOAD
    def _view_choose(self):
        appBar = ft.Container(
                    content=ft.Text("Split the Bill", size=24, weight=ft.FontWeight.BOLD),
                    margin=ft.margin.only(top=10, bottom=15))

        camBtn = ft.Container(
                on_click=lambda _: self._go("camera"),
                content=ft.Row(
                [
                    ft.Container(
                        content=ft.Icon(name = ft.Icons.CAMERA_ALT, size=30, 
                                        color=ft.colors.GREEN_ACCENT_400),
                        padding=10,
                        margin=ft.margin.only(right=10),
                    ),
                    ft.Column(
                        [
                            ft.Text("Open Camera", size=16, weight=ft.FontWeight.BOLD),
                            ft.Text("Take a picture of your receipt right now", 
                                    size=12, color=ft.colors.WHITE70),
                        ],
                        spacing=5,
                        expand=True,
                    ),
                ],
                alignment=ft.MainAxisAlignment.START,
            ),
        )
        fileBtn = ft.Container(
                on_click=lambda _: self._go("uploadImage"),
                content=ft.Row(
                [
                    ft.Container(
                        content=ft.Icon(name = ft.Icons.ATTACH_FILE_SHARP, size=30, 
                                        color=ft.colors.GREEN_ACCENT_400),
                        padding=10,
                        margin=ft.margin.only(right=10),
                    ),
                    ft.Column(
                        [
                            ft.Text("Select File", size=16, weight=ft.FontWeight.BOLD),
                            ft.Text("Upload your receipt if it's downloaded in your folder", 
                                    size=12, color=ft.colors.WHITE70),
                        ],
                        spacing=5,
                        expand=True,
                    ),
                ],
                alignment=ft.MainAxisAlignment.START,
            ),
        )
        return ft.Column(
            [appBar,
             camBtn,
             fileBtn,
            ],
            expand=True, spacing=12, horizontal_alignment=ft.CrossAxisAlignment.START
        )

    # 2. CAMERA
    def _view_camera(self):
        img_preview = ft.Image(width=350, height=350, visible=False)
        confirm_btn = ft.ElevatedButton(
            "Confirm Receipt", icon=ft.icons.CHECK_CIRCLE_OUTLINE,
            visible=False, on_click=lambda _: self._go("selectPeople")
        )

        def _load_image():
            try:
                image_path = str(RECEIPT_PHOTO)
                img_preview.src = image_path
                img_preview.visible = True
                confirm_btn.visible = True
                self.receipt_path = image_path
                self._p.update()
            except Exception as ex:
                print("Camera image load error:", ex)

        # keyboard shortcut to simulate camera capture during dev
        self._p.on_keyboard_event = (
            lambda e: _load_image() if e.key == "A" else None
        )

        def _open_cam(_):
            try:
                subprocess.Popen([sys.executable, str(ROOT / "src" / "camera.py"), str(RECEIPT_PHOTO)])
            except Exception as ex:
                print("Camera subprocess error:", ex)

        go_back = ft.ElevatedButton("Back", icon=ft.icons.ARROW_BACK,
                                    on_click=lambda _: self._go("choose"))

        return ft.Column(
            [
                ft.Text("Camera", size=24, weight=ft.FontWeight.BOLD),
                ft.Row(
                    [go_back,
                     ft.ElevatedButton("Open Camera", icon=ft.icons.CAMERA,
                                       on_click=_open_cam)],
                    spacing=10
                ),
                ft.Text("Press ‘A’ after snapping the picture."),
                img_preview,
                confirm_btn,
            ],
            expand=True, spacing=15, horizontal_alignment=ft.CrossAxisAlignment.CENTER
        )

    #  3. FILE UPLOAD 
    def _view_upload(self):
        selected_files = ft.Text("No file selected")
        imgPreview = ft.Image(width=400, height=400, visible=False)
        confirm = ft.ElevatedButton(
            "Confirm Receipt", icon=ft.icons.CHECK_CIRCLE_OUTLINE,
            visible=False, on_click=lambda _: self._go("selectPeople")
        )

        def _on_files(e: ft.FilePickerResultEvent):
            if e.files:
                f = e.files[0]
                selected_files.value = f.name
                imgPreview.src = f.path
                imgPreview.visible, confirm.visible = True, True
                self.receipt_path = f.path
            else:
                selected_files.value = "Cancelled!"
            self._p.update()

        picker = ft.FilePicker(on_result=_on_files)
        self._p.overlay.append(picker)

        appBar = ft.Container(
            content=ft.Text("Upload Image", size=24, weight=ft.FontWeight.BOLD),
            margin=ft.margin.only(top=10, bottom=15))
        
        chooseFilesButton = ft.ElevatedButton(
                "Choose Files...",
                icon=ft.icons.UPLOAD_FILE,
                on_click=lambda _: picker.pick_files(
                        allowed_extensions=["jpg", "jpeg", "png"]
                    ),
                style=ft.ButtonStyle(
                    bgcolor=ft.colors.PRIMARY,
                    color=ft.colors.ON_PRIMARY,
                    shape=ft.RoundedRectangleBorder(radius=8),
                    shadow_color=ft.colors.ON_SURFACE,
                ),
            )
        selectedFilesContainer =  ft.Container(
                content=selected_files,
                alignment=ft.alignment.center_left,
                padding=ft.padding.symmetric(vertical=10, horizontal=15),
                bgcolor="#1E1E1E", 
                border_radius=8,
            )
        rules = ft.Text('''Make sure there is a $ in front of the price on your receipt.''',
                         text_align = ft.MainAxisAlignment)

        return ft.Column(
            [
                appBar,
                chooseFilesButton,
                selectedFilesContainer,
                rules,
                imgPreview,
                confirm,
                ft.ElevatedButton("Back", icon=ft.icons.ARROW_BACK,
                                  on_click=lambda _: self._go("choose")),
            ],
            expand=True, spacing=12, horizontal_alignment=ft.CrossAxisAlignment.CENTER
        )

    #  4. WHO ATE? 
    def _view_select_people(self):
        chk_boxes: list[ft.Checkbox] = []
        friends_selected = ft.Text("No friends selected", size=16)
        counter_txt      = ft.Text("Just you..?", size=20)

        def _update(*_):
            chosen = [c.label for c in chk_boxes if c.value]
            friends_selected.value = ", ".join(chosen) if chosen else "No friends selected"
            counter_txt.value = f"{len(chosen)+1} People"
            friends_selected.update(); counter_txt.update()

        for f in self.friends:
            cb = ft.Checkbox(label=f.name, on_change=_update,
                             fill_color=ft.colors.GREEN, check_color=ft.colors.WHITE)
            chk_boxes.append(cb)

        def _confirm():
            self.selected_friends = [f for f, cb in zip(self.friends, chk_boxes) if cb.value]
            if not self.selected_friends:
                self.selected_friends = self.friends
            self._go("displayTotal")

        confirm_btn = ft.ElevatedButton("Confirm", on_click=lambda _: _confirm())
        return ft.Column(
            [
                ft.Text("Who ate today?", size=24, weight=ft.FontWeight.BOLD),
                counter_txt,
                *chk_boxes,
                friends_selected,
                confirm_btn,
            ],
            expand=True, spacing=10
        )

    #  5. DISPLAY TOTAL + CHOOSE SPLIT MODE 
    def _view_total_amount(self):
        if self.receipt_path:
            try:
                ocr = turnImageToText(compressImage(self.receipt_path))
                self.raw_bill_amount = calculateBillAmount(ocr)
                self.default_foods   = turnTextToDict(ocr)
            except Exception as ex:
                print("OCR error:", ex)
                return self._view_error()

        foods_view = (
            ft.Column([
                ft.Row([
                    ft.Text(food, expand=1),
                    ft.Text(f"${price:.2f}", weight="bold")
                ]) for food, price in (self.default_foods or {}).items()
            ]) if self.default_foods else ft.Text("No items found")
        )

        tax = ft.TextField(
            label="Enter Tax Amount As Percentage",  
            bgcolor="#2F2F2F", 
            border_color=ft.colors.GREEN_ACCENT_400, 
            color=ft.colors.WHITE, 
            hint_style=ft.TextStyle(color=ft.colors.WHITE70)
            )
        tip = ft.TextField(
            label="Enter Tip Amount As Percentage", 
            bgcolor="#2F2F2F", 
            border_color=ft.colors.GREEN_ACCENT_400, 
            color=ft.colors.WHITE, 
            hint_style=ft.TextStyle(color=ft.colors.WHITE70)
        )

        def _save_vals(_):
            try:
                self.tax_val = float(tax.value or 0)
                self.tip_val = float(tip.value or 0)
            except ValueError:
                pass    # ignore half-typed numbers, keep the last valid values

        tax.on_change = tip.on_change = _save_vals

        
        #UI

        appBar = ft.Text(
                "Bill Before Tax & Tip",
                size=23,
                weight=ft.FontWeight.BOLD,
                color=ft.colors.WHITE,
                text_align=ft.TextAlign.CENTER,
            )
        
        splitEquallyButton = ft.Container(
            on_click=lambda _: self._go("splitEqually"),
            content=ft.Row(
                [
                    ft.Container(
                        content=ft.Icon(name = ft.Icons.EQUALIZER_ROUNDED, size=30, color=ft.colors.GREEN_ACCENT_400),
                        padding=10,
                        margin=ft.margin.only(right=10),
                    ),
                    ft.Column(
                        [
                            ft.Text("Split Equally", size=16, weight=ft.FontWeight.BOLD),
                            ft.Text("The Classic American Share", size=12, color=ft.colors.WHITE70),
                        ],
                        spacing=5,
                        expand=True,
                    ),
                ],
                alignment=ft.MainAxisAlignment.START,
            ),
            margin=ft.margin.only(bottom=10),
            padding=15,
            border_radius=10,
            bgcolor="#333333")
        
        splitByItemButton = ft.Container(
            on_click=lambda _: self._go("splitByItem"),
            content=ft.Row(
                [
                    ft.Container(
                        content=ft.Icon(name = ft.Icons.CALL_SPLIT_SHARP, size=30, color=ft.colors.GREEN_ACCENT_400),
                        padding=10,
                        margin=ft.margin.only(right=10),
                    ),
                    ft.Column(
                        [
                            ft.Text("Split By Item", size=16, weight=ft.FontWeight.BOLD),
                            ft.Text("Select Who Ate What", size=12, color=ft.colors.WHITE70),
                        ],
                        spacing=5,
                        expand=True,
                    ),
                ],
                alignment=ft.MainAxisAlignment.START,
            ),
            margin=ft.margin.only(bottom=10),
            padding=15,
            border_radius=10,
            bgcolor="#333333")
        
        buttons = [splitEquallyButton, splitByItemButton]


        return ft.Column(
            [
                appBar,
                ft.Text(
                    f"${self.raw_bill_amount if self.raw_bill_amount  is not None else 'N/A'}",
                    size=40,
                    weight=ft.FontWeight.BOLD,
                    color=ft.colors.GREEN_ACCENT_400,
                ),
                foods_view, 
                tax,
                tip,
                ft.Text(
                    "How would you like to split the bill?",
                    size=18,
                    color=ft.colors.WHITE,
                ),
                ft.Container(
                    content=ft.ListView(
                        controls= buttons,
                        spacing=0,
                        padding=ft.padding.only(bottom=80),
                    ),
                )
            ],
            expand=True, spacing=12
        )

    # 6. SPLIT EQUALLY 
    def _view_split_equally(self):
        total_people = len(self.selected_friends) + 1  # include you
        amount_each = splitEqually(self.raw_bill_amount or 0,
                                   self.tax_val + self.tip_val, total_people)

        def _send_requests(_):
            for fr in self.selected_friends:
                updateContactAmount(CURRENT_USER_PHONE, fr.phone, amount_each)
                updateContactAmount(fr.phone, CURRENT_USER_PHONE, -amount_each)
                addAccountActivity(CURRENT_USER_PHONE,
                                   f"Requested ${amount_each:.2f} from {fr.name}")
            self._go("choose") 

        appBar = ft.Text(
                "Split Complete",
                size=30,
                weight=ft.FontWeight.BOLD,
                color=ft.colors.GREEN_ACCENT_400,
                text_align=ft.TextAlign.CENTER,
            )
        rawBillDisplay = ft.Text(
                f"Before tax & tip: ${self.raw_bill_amount if self.raw_bill_amount is not None else 'N/A'}",
                size=24,
                weight=ft.FontWeight.BOLD,
                color=ft.colors.WHITE,
                text_align=ft.TextAlign.CENTER,
            )
        eachPersonPaysDisplay = ft.Text(
                "Each person pays:",
                size=20,
                color=ft.colors.WHITE70,
                text_align=ft.TextAlign.CENTER,
            )
        amountPerPerson = ft.Text(
                f"${amount_each:.2f}",
                size=40,
                weight=ft.FontWeight.BOLD,
                color=ft.colors.GREEN_ACCENT_400,
                text_align=ft.TextAlign.CENTER,
            )
        sendRequestsButton = ft.ElevatedButton(
                "Send Requests",
                icon=ft.icons.SEND, icon_color = ft.colors.BLACK,
                style=ft.ButtonStyle(
                    bgcolor=ft.colors.GREEN_ACCENT_400,  
                    color=ft.colors.BLACK,
                    padding=10,
                    shape=ft.RoundedRectangleBorder(radius=10),
                    elevation=3,
                ), on_click = _send_requests,
                )

        return ft.Column(
            [
                appBar,
                rawBillDisplay,
                ft.Divider(height=1, color=ft.colors.WHITE12),
                eachPersonPaysDisplay,
                amountPerPerson,
                sendRequestsButton,
            ],
            expand=True, spacing=15, horizontal_alignment=ft.CrossAxisAlignment.CENTER
        )

    # 7. SPLIT BY ITEM 
    def _view_split_by_item(self):
        if not self.default_foods:
            return ft.Text("No items were recognised.")

        selections: dict[str, set[str]] = {name: set() for name in [YOU, *(f.name for f in self.selected_friends)]}

        def _make_friend_row(fname: str):
            eaten_txt = ft.Text("No food selected", size=12)

            def _toggle(food: str, e):
                if food in selections[fname]:
                    selections[fname].remove(food)
                else:
                    selections[fname].add(food)
                eaten_txt.value = ", ".join(selections[fname]) or "No food selected"
                eaten_txt.update()

            checks = [
                ft.Checkbox(label=food, on_change=lambda e, f=food: _toggle(f, e),
                            fill_color=ft.colors.GREEN, check_color=ft.colors.WHITE)
                for food in self.default_foods
            ]
            return ft.Column([ft.Text(fname, weight="bold"), *checks, eaten_txt],
                             spacing=3)

        friend_rows = [_make_friend_row(name) for name in selections]

        def _calculate(_):
            food_to_users = {
                Food(food, 1, price): {u for u, foods in selections.items() if food in foods}
                for food, price in self.default_foods.items()
            }
            self.dict_food_to_user = food_to_users
            self._go("displayOverview")

        appBar = ft.Container(
            content=ft.Text("Split By Item", size=24, weight=ft.FontWeight.BOLD),
            margin=ft.margin.only(top=10, bottom=15))

        return ft.Column(
            [
                appBar,
                ft.Text("Select who ate what", size=20, weight=ft.FontWeight.BOLD),
                ft.Row(friend_rows, scroll=ft.ScrollMode.AUTO, spacing=20),
                ft.ElevatedButton("Calculate", on_click=_calculate),
            ],
            expand=True, spacing=10
        )

    # 8. FINAL OVERVIEW
    def _view_final_overview(self):
        tax_tip = self.tax_val + self.tip_val
        owed_map = calcByFoodItem(self.dict_food_to_user, tax_tip) if self.dict_food_to_user else {}

        def _request_all(_):
            for name, amt in owed_map.items():
                for fr in self.selected_friends:
                    if (fr.name == name):
                        updateContactAmount(CURRENT_USER_PHONE, fr.phone, amt)
                        updateContactAmount(fr.phone, CURRENT_USER_PHONE, -amt)
                        addAccountActivity(CURRENT_USER_PHONE,
                                           f"Requested ${amt:.2f} from {fr.name}")
            self._go("choose")        # finished!

        rows = [ft.Row([ft.Text(n, expand=1), ft.Text(f"${a:.2f}", weight="bold")])
                for n, a in owed_map.items()]
        
        appBar = ft.Text(
                "Split Complete",
                size=30,
                weight=ft.FontWeight.BOLD,
                color=ft.colors.GREEN_ACCENT_400,
                text_align=ft.TextAlign.CENTER,
            )
        rawBill = ft.Container(
                content=ft.Text(
                    f"Before tax & tip: ${self.raw_bill_amount if self.raw_bill_amount is not None else 'N/A'}",
                    size=24,
                    weight=ft.FontWeight.BOLD,
                    color=ft.colors.WHITE,
                )
        )
        requestAllButton = ft.Container(
                content=ft.ElevatedButton(
                    "Request All",
                    icon=ft.icons.SEND,
                    style=ft.ButtonStyle(
                        bgcolor=ft.colors.GREEN_ACCENT_400,
                        color=ft.colors.BLACK,  # Black contrast text
                        padding=10,
                        shape=ft.RoundedRectangleBorder(radius=10),
                        elevation=4,
                    ),
                    on_click=_request_all,
                ),
                alignment=ft.alignment.center,
                padding=ft.padding.symmetric(vertical=20),
            )

        return ft.Column(
            [
                appBar,
                rawBill,
                ft.Column(
                controls=rows,
                spacing=10,
                ),
                requestAllButton,
            ],
            expand=True, spacing=10
        )

    # 9. ERROR
    def _view_error(self):
        return ft.Column(
            [
                ft.Text("Sorry, we couldn't read that receipt.",
                        size=18, color=ft.colors.RED),
                ft.ElevatedButton("Try Again", on_click=lambda _: self._go("choose")),
            ],
            expand=True, spacing=10, horizontal_alignment=ft.CrossAxisAlignment.CENTER
        )


if __name__ == "__main__":
    ft.app(target=lambda p: BillSplitFlow(p),
           assets_dir="assets", upload_dir="assets/uploads")
