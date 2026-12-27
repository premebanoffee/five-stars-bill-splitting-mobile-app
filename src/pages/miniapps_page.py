import flet as ft

TITLE = "Mini Apps"

# title logic created using chat GPT


def build_page(page: ft.Page) -> ft.Container:
    miniApps = [
        # icon,                 title,            description,                      destinationRoute
        (ft.icons.ATTACH_MONEY, "Bill Splitter",   "Split bills easily using receipts", "/bill-split"),
        (ft.icons.SCALE,        "Price Estimator", "Estimate prices for various items", "/price-estimator"),
    ]

    cardsList = []
    for icon, title, description, destinationRoute in miniApps:
        cardsList.append(
            ft.Container(
                on_click=(lambda e, r=destinationRoute: page.go(r)),
                content=ft.Row(
                    [
                        ft.Icon(icon, size=30, color=ft.colors.GREEN_ACCENT_400),
                        ft.Column(
                            [
                                ft.Text(title,       size=16, weight=ft.FontWeight.BOLD),
                                ft.Text(description, size=12, color=ft.colors.WHITE70)
                            ],
                            spacing=5, expand=True
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.START,
                ),
                margin=ft.margin.only(bottom=10),
                padding=15,
                border_radius=10,
                bgcolor="#333333",
                width=page.window.width - 30 if page.window.width else 360,
            )
        )

    return ft.Container(
        expand=True,
        padding=ft.padding.symmetric(horizontal=15, vertical=10),
        content=ft.ListView(controls=cardsList, spacing=10, padding=ft.padding.only(bottom=80))
    )
