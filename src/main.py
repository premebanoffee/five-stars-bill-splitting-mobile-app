import flet as ft
from backend import getUserInfo

from constants import CURRENT_USER_PHONE


from pages.miniapps_page        import build_page as build_miniapps,       TITLE as TITLE_MINIAPPS
from pages.action_page          import build_page as build_action,         TITLE as TITLE_ACTION
from pages.contacts_page        import build_page as build_contacts,       TITLE as TITLE_CONTACTS
from pages.profile_page         import build_page as build_profile,        TITLE as TITLE_PROFILE
from pages.qr_page              import build_page as build_qr,             TITLE as TITLE_QR
from pages.account_info_page    import build_page as build_account_info,   TITLE as TITLE_ACCOUNT_INFO
from pages.account_history_page import build_page as build_account_history,TITLE as TITLE_ACCOUNT_HISTORY
from pages.bill_split_page      import build_page as build_bill_split,     TITLE as TITLE_BILL_SPLIT
from pages.price_estimator_page import build_page as build_price_estimator, TITLE as TITLE_PRICE_ESTIMATOR

# chat GPT was used to create the logic of page routing 
# to have each page in a different file that is imorted back into the main file


ROUTES = {
    "miniapps": (build_miniapps,       TITLE_MINIAPPS,       ft.icons.APPS),
    "action":   (build_action,         TITLE_ACTION,         ft.icons.ADD),
    "contacts": (build_contacts,       TITLE_CONTACTS,       ft.icons.PEOPLE),
}

DRAWER_ROUTES = {
    "profile":         (build_profile,        TITLE_PROFILE),
    "qr":              (build_qr,             TITLE_QR),
    "account-info":    (build_account_info,   TITLE_ACCOUNT_INFO),
    "account-history": (build_account_history,TITLE_ACCOUNT_HISTORY),
    "bill-split":      (build_bill_split,     TITLE_BILL_SPLIT),
    "price-estimator": (build_price_estimator,TITLE_PRICE_ESTIMATOR),
}

#logic of routing using dictionaries was created using chat GPT

avatarTextRef = ft.Ref[ft.Text]()
avatarRef     = ft.Ref[ft.CircleAvatar]()
drawerTextRef = ft.Ref[ft.Text]()
drawerRef     = ft.Ref[ft.CircleAvatar]()
drawerNameRef = ft.Ref[ft.Text]()

def getInitials(name: str) -> str:
    parts = name.strip().split()
    if not parts:
        return "AA"
    if len(parts) == 1:
        return parts[0][0].upper()
    return (parts[0][0] + parts[1][0]).upper()

mainUserPhone = CURRENT_USER_PHONE
mainUser      = getUserInfo(mainUserPhone)
mainInitials  = mainUser.get("avatarInitials") or getInitials(mainUser.get("name", ""))

def main(page: ft.Page):
    page.title           = "Five Stars"
    page.window.width    = 390
    page.window.height   = 844
    page.window.resizable= False
    page.theme_mode      = ft.ThemeMode.DARK
    page.padding         = 0

    drawerOffset = ft.Ref[ft.Container]()
    overlayRef   = ft.Ref[ft.Container]()
    drawerOpen   = False

    def toggleDrawer(e=None):
        nonlocal drawerOpen
        drawerOpen = not drawerOpen
        off = 0 if drawerOpen else -1
        drawerOffset.current.offset = ft.transform.Offset(off, 0)
        overlayRef.current.visible  = drawerOpen
        drawerOffset.current.update()
        overlayRef.current.update()

    # code for slide-out menu that pops out once profile picture is selected
    drawer = ft.Container(
        ref=drawerOffset,
        width=250,
        height=page.window.height,
        bgcolor=ft.colors.BLACK,
        offset=ft.transform.Offset(-1, 0),
        animate_offset=ft.animation.Animation(400, "easeInOut"),
        padding=20,
        content=ft.Column([             # flet main page was used to learn how to create this UI
            ft.CircleAvatar(
                ref=drawerRef,
                content=ft.Text(mainInitials, ref=drawerTextRef, color=ft.colors.WHITE),
                radius=25,
                bgcolor=ft.colors.GREEN_ACCENT_400
            ),
            ft.Text(mainUser.get("name",""), ref=drawerNameRef, color=ft.colors.WHITE, weight=ft.FontWeight.BOLD),
            ft.Divider(color=ft.colors.WHITE24),
            ft.ListTile(
                title=ft.Text("Profile", color=ft.colors.WHITE),
                leading=ft.Icon(ft.icons.PERSON, color=ft.colors.WHITE),
                on_click=lambda e: [toggleDrawer(), page.go("profile")]
            ),
            ft.ListTile(
                title=ft.Text("My QR Code", color=ft.colors.WHITE),
                leading=ft.Icon(ft.icons.QR_CODE, color=ft.colors.WHITE),
                on_click=lambda e: [toggleDrawer(), page.go("qr")]
            ),
            ft.ListTile(
                title=ft.Text("Edit Account", color=ft.colors.WHITE),
                leading=ft.Icon(ft.icons.EDIT, color=ft.colors.WHITE),
                on_click=lambda e: [toggleDrawer(), page.go("account-info")]
            ),
            ft.ListTile(
                title=ft.Text("Account History", color=ft.colors.WHITE),
                leading=ft.Icon(ft.icons.HISTORY, color=ft.colors.WHITE),
                on_click=lambda e: [toggleDrawer(), page.go("account-history")]
            ),
            ft.ListTile(
                title=ft.Text("Log Out", color=ft.colors.RED_ACCENT),
                leading=ft.Icon(ft.icons.LOGOUT, color=ft.colors.RED_ACCENT),
                on_click=lambda e: print("Log out pressed")
            ),
        ], spacing=10)
    )

    # transparent shape that darkens screen outside of slide-out menu
    overlay = ft.Container(
        ref=overlayRef,
        expand=True,
        visible=False,
        bgcolor=ft.colors.BLACK54,
        on_click=toggleDrawer
    )

    # top of page with profile picture and page title
    titleRef = ft.Ref[ft.Text]()
    avatarBtn = ft.GestureDetector(
        on_tap=toggleDrawer,
        content=ft.CircleAvatar(
            ref=avatarRef,
            content=ft.Text(mainInitials, ref=avatarTextRef, color=ft.colors.WHITE),
            radius=20,
            bgcolor=ft.colors.GREEN_ACCENT_400
        )
    )
    topBar = ft.Container(
        height=60,
        padding=ft.padding.symmetric(horizontal=16),
        bgcolor="#202020",
        content=ft.Row([avatarBtn, ft.Container(expand=True), ft.Text("", ref=titleRef, size=20, weight=ft.FontWeight.BOLD)], alignment=ft.MainAxisAlignment.SPACE_BETWEEN)
    )

    # navigation bar at the bottom of the screen to switch between main pages
    contentCt = ft.Ref[ft.Container]()
    pageView  = ft.Container(expand=True, ref=contentCt)

    activeColor   = "#A5D6A7"
    inactiveColor = ft.colors.WHITE60
    shadowActive  = ft.BoxShadow(3, 5, 15, ft.colors.GREEN_ACCENT_400)

    navButtons = []
    for route, (_, _, icon) in ROUTES.items():
        btn = ft.IconButton(icon=icon, data=route, icon_size=28, on_click=lambda e: page.go(e.control.data))
        navButtons.append(btn)

    bottomBar = ft.Container(
        height=70,
        bgcolor="#202020CC",
        padding=ft.padding.symmetric(vertical=10),
        content=ft.Row(navButtons, alignment=ft.MainAxisAlignment.SPACE_AROUND)
    )

    def _highlightNav(route):
        for btn in navButtons:
            btn.icon_color = activeColor if btn.data == route else inactiveColor
            btn.shadow     = shadowActive if btn.data == route else None

    def _switchPage(route):
        if route in ROUTES:
            builder, title, _ = ROUTES[route]
        else:
            builder, title     = DRAWER_ROUTES[route]
        contentCt.current.content = builder(page)
        titleRef.current.value   = title
        _highlightNav(route)
        freshUser     = getUserInfo(mainUserPhone)
        freshInitials = freshUser.get("avatarInitials") or getInitials(freshUser.get("name",""))
        avatarTextRef.current.value = freshInitials
        avatarRef.current.update()
        drawerTextRef.current.value = freshInitials
        drawerRef.current.update()
        drawerNameRef.current.value = freshUser.get("name","")
        drawerNameRef.current.update()
        page.update()

    page.on_route_change = lambda e: _switchPage(e.route.lstrip("/"))

    page.add(
        ft.Stack([
            ft.Column([topBar, pageView, bottomBar], expand=True),
            overlay,
            drawer
        ], expand=True)
    )

    _switchPage("action")

if __name__ == "__main__":
    ft.app(target=main)