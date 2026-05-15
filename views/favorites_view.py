import flet as ft
import sqlite3
import os
from services.session_manager import SessionManager

DB_PATH = "database/otakuzone.db"


def get_favorite_anime(user_id):
    """Get favorite anime with MAL links and episode count"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT 
            a.id,
            a.title,
            a.genre,
            a.category,
            a.image_path,
            a.mal_id,
            a.streaming_url,
            (
                SELECT COUNT(*)
                FROM episodes e
                WHERE e.anime_id = a.id
            ) as episode_count
        FROM anime a
        JOIN favorites f ON a.id = f.anime_id
        WHERE f.user_id = ?
        ORDER BY a.title
    """, (user_id,))

    data = cursor.fetchall()
    conn.close()
    return data


def main(page: ft.Page):
    page.title = "OtakuZone - Favorites"
    page.bgcolor = "#0f0f0f"
    page.scroll = "auto"

    page.window_width = 400
    page.window_height = 700
    page.window_resizable = False

    session = SessionManager(page)

    if not session.is_logged_in():
        page.go("/")
        return

    user_id = session.get_user_id()

    favorites = get_favorite_anime(user_id)

    # =========================================================
    # NAVIGATION
    # =========================================================

    def go_back(e):
        page.go("/home")

    def open_detail(anime_id):
        page.go(f"/detail/{anime_id}")

    # =========================================================
    # HEADER
    # =========================================================

    header = ft.Container(
        content=ft.Row(
            [
                ft.IconButton(
                    icon=ft.Icons.ARROW_BACK,
                    icon_color="white",
                    on_click=go_back,
                ),

                ft.Text(
                    "My Favorites",
                    size=22,
                    weight="bold",
                    color="white",
                ),
            ],
            alignment="start",
            vertical_alignment="center",
        ),
        padding=ft.padding.symmetric(horizontal=10, vertical=10),
    )

    # =========================================================
    # EMPTY STATE
    # =========================================================

    if not favorites:
        page.add(
            header,

            ft.Container(
                content=ft.Column(
                    [
                        ft.Icon(
                            ft.Icons.FAVORITE_BORDER,
                            size=80,
                            color="#444",
                        ),

                        ft.Text(
                            "No favorite anime yet",
                            size=18,
                            color="white",
                            weight="bold",
                        ),

                        ft.Text(
                            "Browse anime and add them to favorites.",
                            size=13,
                            color="#aaaaaa",
                            text_align="center",
                        ),
                    ],
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=10,
                ),
                alignment=ft.alignment.center,
                padding=50,
            )
        )
        return

    # =========================================================
    # FAVORITES LIST
    # =========================================================

    anime_items = ft.Column(
        spacing=12,
        width=400,
    )

    for anime in favorites:
        (
            anime_id,
            title,
            genre,
            category,
            image_path,
            mal_id,
            streaming_url,
            episode_count
        ) = anime

        # =====================================================
        # IMAGE
        # =====================================================

        if image_path and os.path.exists(image_path):
            anime_image = ft.Container(
                content=ft.Image(
                    src=image_path,
                    width=90,
                    height=125,
                    fit=ft.ImageFit.COVER,
                ),
                width=90,
                height=125,
                border_radius=10,
                clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
            )

        else:
            anime_image = ft.Container(
                width=90,
                height=125,
                bgcolor="#1f1f1f",
                border_radius=10,
                alignment=ft.alignment.center,
                content=ft.Icon(
                    ft.Icons.IMAGE,
                    color="#666",
                    size=40,
                ),
            )

        # =====================================================
        # GENRE CHIPS
        # =====================================================

        genres = [g.strip() for g in genre.split(",") if g.strip()]

        if category:
            genres.append(category)

        display_genres = genres[:3]

        genre_chips = []

        for g in display_genres:
            genre_chips.append(
                ft.Container(
                    content=ft.Text(
                        g,
                        size=9,
                        color="white",
                    ),
                    bgcolor="#222",
                    border_radius=20,
                    padding=ft.padding.symmetric(
                        horizontal=8,
                        vertical=4,
                    ),
                )
            )

        # =====================================================
        # SOURCE LABELS
        # =====================================================

        source_labels = []

        if mal_id:
            source_labels.append(
                ft.Container(
                    content=ft.Text(
                        "MAL API",
                        size=9,
                        color="white",
                        weight="bold",
                    ),
                    bgcolor="#2e51a2",
                    border_radius=20,
                    padding=ft.padding.symmetric(
                        horizontal=8,
                        vertical=4,
                    ),
                )
            )

        if streaming_url:
            source_labels.append(
                ft.Container(
                    content=ft.Text(
                        "Streaming",
                        size=9,
                        color="white",
                        weight="bold",
                    ),
                    bgcolor="#E50914",
                    border_radius=20,
                    padding=ft.padding.symmetric(
                        horizontal=8,
                        vertical=4,
                    ),
                )
            )

        # =====================================================
        # CARD
        # =====================================================

        card = ft.GestureDetector(
            mouse_cursor=ft.MouseCursor.CLICK,

            on_tap=lambda e, aid=anime_id: open_detail(aid),

            content=ft.Container(
                content=ft.Row(
                    [
                        anime_image,

                        ft.Container(width=12),

                        ft.Column(
                            [
                                ft.Text(
                                    title,
                                    size=15,
                                    weight="bold",
                                    color="white",
                                    max_lines=2,
                                    overflow=ft.TextOverflow.ELLIPSIS,
                                    width=240,
                                ),

                                ft.Text(
                                    f"{episode_count} Episodes",
                                    size=11,
                                    color="#bbbbbb",
                                ),

                                ft.Row(
                                    genre_chips,
                                    wrap=True,
                                    spacing=6,
                                    run_spacing=6,
                                ),

                                ft.Row(
                                    source_labels,
                                    wrap=True,
                                    spacing=6,
                                ),
                            ],
                            spacing=8,
                            expand=True,
                            alignment=ft.MainAxisAlignment.START,
                        ),
                    ],
                    alignment="start",
                    vertical_alignment="start",
                ),

                bgcolor="#18191A",
                border_radius=12,
                padding=12,
            )
        )

        anime_items.controls.append(card)

    # =========================================================
    # PAGE LAYOUT
    # =========================================================

    layout = ft.Column(
        [
            header,

            ft.Container(
                content=anime_items,
                padding=ft.padding.symmetric(horizontal=10),
            ),
        ],
        spacing=10,
    )

    page.add(layout)


if __name__ == "__main__":
    ft.app(target=main)