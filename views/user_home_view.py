import flet as ft
import sqlite3
import webbrowser

from theme import set_theme
from services.session_manager import SessionManager

DB_PATH = "database/otakuzone.db"


# ===== DATABASE =====

def get_all_anime():

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            id,
            title,
            genre,
            category,
            image_url,
            rating,
            trailer_url
        FROM anime
    """)

    anime_list = cursor.fetchall()

    conn.close()

    return anime_list


# ===== MAIN =====

def main(page: ft.Page):

    set_theme(page)

    page.title = "OtakuZone - Home"

    page.scroll = "auto"

    page.window_width = 400
    page.window_height = 700
    page.window_resizable = False

    # ===== SESSION =====

    session = SessionManager(page)

    if not session.is_logged_in():

        page.go("/")
        return

    # ===== SIDEBAR =====

    sidebar_open = False

    def show_anime_detail(anime):

        page.go(f"/detail/{anime[0]}")

    # ===== CATEGORY =====

    category_names = [
        "All",
        "Movie",
        "Ongoing",
        "Completed",
        "Upcoming",
        "Popular",
        "TV Series",
        "Last Update"
    ]

    selected_category = "All"

    anime_items = ft.GridView(
        max_extent=180,

        child_aspect_ratio=0.65,

        spacing=10,

        run_spacing=10,

        padding=ft.padding.symmetric(
            horizontal=10,
            vertical=8
        ),

        width=400,

        expand=True,
    )

    # ===== UPDATE LIST =====

    def update_anime_list(
        keyword="",
        selected_cat="All"
    ):

        anime_items.controls.clear()

        anime_data = get_all_anime()

        keyword = keyword.lower()

        found = False

        for anime in anime_data:

            (
                anime_id,
                title,
                genre,
                category,
                image_url,
                rating,
                trailer_url
            ) = anime

            # ===== SEARCH FILTER =====

            if (
                keyword
                and keyword not in title.lower()
            ):

                continue

            # ===== CATEGORY FILTER =====

            if selected_cat != "All":

                anime_categories = [
                    c.strip().lower()
                    for c in (category or "").split(",")
                ]

                if (
                    selected_cat.lower()
                    not in anime_categories
                ):

                    continue

            found = True

            # ===== IMAGE =====

            if image_url:

                image = ft.Container(
                    content=ft.Image(
                        src=image_url,
                        fit=ft.ImageFit.COVER,
                    ),

                    height=150,

                    border_radius=ft.border_radius.only(
                        top_left=12,
                        top_right=12
                    ),

                    clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
                )

            else:

                image = ft.Container(
                    content=ft.Icon(
                        ft.Icons.IMAGE,
                        size=48,
                        color="#444"
                    ),

                    height=150,

                    bgcolor="#18191A",

                    border_radius=ft.border_radius.only(
                        top_left=12,
                        top_right=12
                    ),

                    alignment=ft.alignment.center,
                )

            # ===== TITLE =====

            title_text = ft.Container(
                ft.Text(
                    title,
                    size=13,
                    weight="bold",
                    color="white",
                    max_lines=2,
                    overflow="ellipsis"
                ),

                padding=ft.padding.only(
                    left=8,
                    right=8,
                    top=6,
                    bottom=2
                )
            )

            # ===== GENRES =====

            genres = ", ".join([
                g.strip()
                for g in genre.split(",")
            ])

            genre_text = ft.Container(
                ft.Text(
                    genres,
                    size=10,
                    color="#b3b3b3",
                    max_lines=2,
                    overflow="ellipsis"
                ),

                padding=ft.padding.only(
                    left=8,
                    right=8,
                    top=2,
                    bottom=2
                )
            )

            # ===== RATING =====

            rating_row = ft.Container(
                content=ft.Row(
                    [
                        ft.Icon(
                            ft.Icons.STAR,
                            size=14,
                            color="#FFD700"
                        ),

                        ft.Text(
                            str(rating or "N/A"),
                            size=11,
                            color="white"
                        ),
                    ],

                    spacing=4,
                ),

                padding=ft.padding.only(
                    left=8,
                    bottom=4
                )
            )

            # ===== TRAILER BUTTON =====

            trailer_btn = ft.TextButton(
                "Trailer",

                icon=ft.Icons.PLAY_ARROW,

                style=ft.ButtonStyle(
                    color="#E50914",
                ),

                on_click=lambda e,
                url=trailer_url:
                    webbrowser.open(url)
                    if url else None
            )

            # ===== CARD =====

            card = ft.Container(
                content=ft.Column(
                    [
                        image,

                        title_text,

                        genre_text,

                        rating_row,

                        ft.Container(
                            trailer_btn,
                            alignment=ft.alignment.center_right,
                            padding=ft.padding.only(
                                right=5,
                                bottom=5
                            )
                        ),
                    ],

                    spacing=0,
                ),

                bgcolor="#18191A",

                border_radius=12,

                padding=0,

                on_click=lambda e,
                a=anime:
                    show_anime_detail(a),

                height=280,
            )

            anime_items.controls.append(card)

        if not found:

            anime_items.controls.append(
                ft.Text(
                    f"No anime found in '{selected_cat}' category.",
                    color="white",
                    size=14,
                    width=360
                )
            )

        page.update()

    # ===== SEARCH =====

    def search_anime(e):

        update_anime_list(
            search_input.value,
            selected_category
        )

    # ===== LOGOUT =====

    def handle_logout(e):

        session.logout()

        page.go("/")

    # ===== SIDEBAR =====

    def toggle_nav(e):

        nonlocal sidebar_open

        sidebar_open = not sidebar_open

        sidebar_overlay.visible = sidebar_open

        page.update()

    def close_nav(e):

        nonlocal sidebar_open

        sidebar_open = False

        sidebar_overlay.visible = False

        page.update()

    # ===== SIDEBAR CONTENT =====

    sidebar_content = ft.Container(
        content=ft.Column(
            [
                ft.Container(
                    ft.Row(
                        [
                            ft.Text(
                                "Menu",
                                size=18,
                                weight="bold",
                                color="white"
                            ),

                            ft.IconButton(
                                icon=ft.Icons.CLOSE,
                                on_click=close_nav,
                                icon_color="white",
                            ),
                        ],

                        alignment="spaceBetween",
                    ),

                    padding=ft.padding.only(
                        left=12,
                        right=8,
                        top=10,
                        bottom=10
                    ),
                ),

                # HOME

                nav_button(
                    "Home",
                    ft.Icons.HOME,
                    lambda e:
                        [close_nav(e), page.go("/home")]
                ),

                # FAVORITES

                nav_button(
                    "Favorite",
                    ft.Icons.FAVORITE,
                    lambda e:
                        [close_nav(e), page.go("/favorites")]
                ),

                # PROFILE

                nav_button(
                    "Profile",
                    ft.Icons.PERSON,
                    lambda e:
                        [close_nav(e), page.go("/profile")]
                ),

                # LOGOUT

                nav_button(
                    "Logout",
                    ft.Icons.LOGOUT,
                    lambda e:
                        [close_nav(e), handle_logout(e)]
                ),
            ],

            spacing=5,
        ),

        width=170,

        height=700,

        bgcolor="#1a1a1a",

        border=ft.border.only(
            right=ft.BorderSide(1, "#E50914")
        ),

        padding=ft.padding.only(top=5),
    )

    # ===== OVERLAY =====

    sidebar_overlay = ft.Stack(
        [
            ft.GestureDetector(
                content=ft.Container(
                    bgcolor="black54",
                    width=400,
                    height=700,
                ),

                on_tap=close_nav,
            ),

            ft.Container(
                content=sidebar_content,
                left=0,
                top=0,
            ),
        ],

        width=400,
        height=700,

        visible=False,
    )

    # ===== SEARCH BAR =====

    search_input = ft.TextField(
        hint_text="Search anime...",

        expand=True,

        on_submit=search_anime,

        text_style=ft.TextStyle(color="white"),

        cursor_color="#E50914",

        border_color="#222",

        bgcolor="#18191A",

        height=40,

        content_padding=ft.padding.symmetric(
            horizontal=12,
            vertical=0
        ),
    )

    # ===== HEADER =====

    header = ft.Column(
        [
            ft.Row(
                [
                    ft.IconButton(
                        icon=ft.Icons.MENU,
                        on_click=toggle_nav
                    ),

                    search_input,

                    ft.IconButton(
                        icon=ft.Icons.ACCOUNT_CIRCLE,

                        on_click=lambda e:
                            page.go("/profile")
                    ),
                ],

                alignment="spaceBetween",
            ),

            ft.Divider(
                color="#E50914",
                height=1
            ),
        ],

        spacing=10,

        width=400,
    )

    # ===== CATEGORY BUTTONS =====

    category_buttons = []

    def on_category_click(e, name):

        nonlocal selected_category

        selected_category = name

        for btn in category_buttons:

            btn.bgcolor = (
                "#E50914"
                if btn.data == selected_category
                else "black"
            )

        update_anime_list(
            search_input.value,
            selected_category
        )

        page.update()

    for name in category_names:

        btn = ft.ElevatedButton(
            content=ft.Text(
                name,
                size=9,
                color="white"
            ),

            style=ft.ButtonStyle(
                shape=ft.RoundedRectangleBorder(
                    radius=16
                ),

                padding=ft.padding.symmetric(
                    horizontal=16,
                    vertical=0
                ),

                bgcolor=(
                    "#E50914"
                    if name == "All"
                    else "black"
                ),

                color="white",
            ),

            height=36,

            data=name,

            on_click=lambda e,
            n=name:
                on_category_click(e, n),
        )

        category_buttons.append(btn)

    category_grid = ft.GridView(
        controls=category_buttons,

        max_extent=90,

        child_aspect_ratio=2.5,

        runs_count=2,

        spacing=10,

        run_spacing=10,

        padding=ft.padding.symmetric(
            horizontal=10,
            vertical=0
        ),

        width=400,

        expand=False,
    )

    # ===== INITIAL LOAD =====

    update_anime_list(
        selected_cat=selected_category
    )

    # ===== MAIN CONTENT =====

    main_content = ft.Column(
        [
            header,

            ft.Container(
                category_grid,

                margin=ft.margin.only(
                    top=10,
                    bottom=2
                ),

                width=400,
            ),

            anime_items,
        ],

        width=400,

        spacing=0,

        scroll="auto",
    )

    # ===== PAGE =====

    page.add(
        ft.Stack(
            [
                main_content,
                sidebar_overlay,
            ],

            width=400,

            height=700,
        )
    )


# ===== NAV BUTTON =====

def nav_button(text, icon, on_click):

    return ft.Container(
        ft.GestureDetector(
            content=ft.Row(
                [
                    ft.Icon(
                        icon,
                        color="white",
                        size=18
                    ),

                    ft.Text(
                        text,
                        color="white",
                        size=13,
                        weight="bold"
                    ),
                ],

                spacing=10,
            ),

            on_tap=on_click,

            mouse_cursor="click",
        ),

        border_radius=8,

        padding=ft.padding.symmetric(
            horizontal=12,
            vertical=8
        ),
    )


if __name__ == "__main__":

    ft.app(target=main)