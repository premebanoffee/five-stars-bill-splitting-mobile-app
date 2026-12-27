import flet as ft
from backend import getUser, getContacts
from constants import CURRENT_USER_PHONE

def getInitials(name: str) -> str:
    parts = name.strip().split()
    if not parts:
        return "AA"
    if len(parts) == 1:
        return parts[0][0].upper()
    return (parts[0][0] + parts[1][0]).upper()

TITLE = "Contacts"

def build_page(page: ft.Page) -> ft.Container:
    searchTerm = ""
    sortOption = "Name A-Z"

    user = getUser(CURRENT_USER_PHONE)
    pinnedNums = user.get("pinnedContacts", [])
    contactsObjs = getContacts(CURRENT_USER_PHONE)
# Convert Contact objects to dicts expected by the UI.
    allContacts = []
    for c in contactsObjs:
         # Fetch full info for each contact
        contactData = getUser(c.phone)
        avatarText  = contactData.get("avatarInitials") or getInitials(contactData.get("name", c.phone))
        allContacts.append({
            "name": contactData.get("name") or c.phone,
            "balance": c.amount,
            "avatar": avatarText,
            "rating": 4.0,  # default rating if not available
            "pinned": c.phone in pinnedNums
        })

    pinnedRow   = ft.Row(spacing=15, scroll=ft.ScrollMode.AUTO)
    contactsGrid = ft.GridView(
        runs_count=3,
        child_aspect_ratio=1.0,
        spacing=10,
        run_spacing=10,
        padding=ft.padding.only(bottom=80),
        expand=True,
    )

    def balanceColor(b):
        if b > 0: return ft.colors.GREEN_ACCENT_400
        if b < 0: return ft.colors.RED_ACCENT_400
        return ft.colors.WHITE70

    def stars(r):
        full = int(r)
        half = (r - full) >= 0.5
        icons = [ft.Icon(ft.icons.STAR, color=ft.colors.AMBER, size=14) for _ in range(full)]
        if half: icons.append(ft.Icon(ft.icons.STAR_HALF, color=ft.colors.AMBER, size=14))
        icons += [
            ft.Icon(ft.icons.STAR_BORDER, color=ft.colors.WHITE30, size=14)
            for _ in range(5 - full - (1 if half else 0))
        ]
        return ft.Row(icons, spacing=0, alignment=ft.MainAxisAlignment.CENTER)

    def makeContactCard(c):
        return ft.Container(
            content=ft.Column(
                [
                    ft.Container(height=5),
                    ft.CircleAvatar(
                        content=ft.Text(c["avatar"], color=ft.colors.BLACK, size=14),
                        bgcolor=ft.colors.GREEN_ACCENT_400,
                        radius=18
                    ),
                    ft.Text(c["name"].split()[0],
                            weight=ft.FontWeight.BOLD, size=13,
                            overflow=ft.TextOverflow.ELLIPSIS,
                            text_align=ft.TextAlign.CENTER),
                    ft.Text(f"{'+' if c['balance']>0 else ''}${abs(c['balance']):.2f}",
                            color=balanceColor(c["balance"]), size=12,
                            text_align=ft.TextAlign.CENTER),
                    stars(c["rating"]),
                ],
                alignment=ft.MainAxisAlignment.CENTER,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=3,
            ),
            padding=8,
            bgcolor="#333333",
            border_radius=10,
        )

    def makePinned(c):
        return ft.Column(
            [
                ft.CircleAvatar(
                    content=ft.Text(c["avatar"], color=ft.colors.BLACK),
                    bgcolor=ft.colors.GREEN_ACCENT_400, radius=25),
                ft.Text(c["name"].split()[0],
                        size=12, color=ft.colors.WHITE70)
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=4
        )

    def update_display(filtered):
        pinned = [c for c in allContacts if c["pinned"]][:6]
        pinnedRow.controls = [makePinned(c) for c in pinned]
        contactsGrid.controls = [makeContactCard(c) for c in filtered]
        page.update()

    def handleSearchSort(newSearch, newSort):
        nonlocal searchTerm, sortOption
        searchTerm = newSearch.lower()
        sortOption = newSort
        fil = [c for c in allContacts if searchTerm in c["name"].lower()]
        key, rev = "name", False
        if sortOption=="Name Z-A": rev=True
        if sortOption=="Balance High-Low": key="balance"; rev=True
        if sortOption=="Balance Low-High": key="balance"
        if sortOption=="Rating High-Low": key="rating"; rev=True
        if sortOption=="Rating Low-High": key="rating"
        if key=="name":
            fil.sort(key=lambda x:x[key].lower(), reverse=rev)
        else:
            fil.sort(key=lambda x:x[key], reverse=rev)
        update_display(fil)

    searchBar = ft.TextField(
        hint_text="Search Contacts",
        prefix_icon=ft.icons.SEARCH,
        bgcolor=ft.colors.with_opacity(0.1, ft.colors.WHITE),
        border_color=ft.colors.TRANSPARENT,
        focused_border_color=ft.colors.with_opacity(0.5, ft.colors.GREEN_ACCENT_400),
        border_radius=10,
        content_padding=ft.padding.symmetric(horizontal=15, vertical=12),
        text_size=16,
        cursor_color=ft.colors.GREEN_ACCENT_400,
        on_change=lambda e: handleSearchSort(e.control.value, sortOption)
    )
    sortDropdown = ft.Dropdown(
        value=sortOption,
        options=[ft.dropdown.Option(o) for o in [
            "Name A-Z","Name Z-A","Balance High-Low","Balance Low-High",
            "Rating High-Low","Rating Low-High"
        ]],
        width=180,
        content_padding=ft.padding.symmetric(horizontal=10, vertical=5),
        text_size=14,
        border_color=ft.colors.with_opacity(0.3, ft.colors.WHITE),
        border_radius=8,
        on_change=lambda e: handleSearchSort(searchTerm, e.control.value)
    )

    handleSearchSort("", sortOption)

    return ft.Container(
        expand=True,
        padding=ft.padding.only(left=15, right=15, top=10),
        content=ft.Column(
            [
                searchBar,
                ft.Container(height=15),
                ft.Text("Pinned Contacts", weight=ft.FontWeight.BOLD, size=16),
                ft.Container(height=5),
                pinnedRow,
                ft.Container(height=15),
                ft.Row(
                    [ft.Text("All Contacts", weight=ft.FontWeight.BOLD, size=16, expand=True),
                     sortDropdown],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                ft.Container(height=10),
                contactsGrid,
            ],
            spacing=0,
        )
    )
