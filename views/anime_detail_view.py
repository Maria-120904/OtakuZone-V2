import flet as ft
import sqlite3
import webbrowser
from theme import set_theme
from services.session_manager import SessionManager

DB_PATH = "database/otakuzone.db"


# =========================================================
# DATABASE FUNCTIONS
# =========================================================

def get_anime_by_id(anime_id):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            a.id,
            a.title,
            a.genre,
            a.category,
            a.description,
            a.image_url,
            a.trailer_url,
            a.streaming_link,
            a.rating,
            (
                SELECT COUNT(*)
                FROM episodes
                WHERE anime_id = a.id
            ) as episode_count
        FROM anime a
        WHERE a.id = ?
    """, (anime_id,))

    data = cursor.fetchone()

    conn.close()

    return data


def get_episode_links(anime_id, episode_number):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            title,
            trailer_url,
            external_link,
            duration
        FROM episodes
        WHERE anime_id = ?
        AND episode_number = ?
    """, (anime_id, episode_number))

    data = cursor.fetchone()

    conn.close()

    return data


def is_favorite(user_id, anime_id):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id
        FROM favorites
        WHERE user_id = ?
        AND anime_id = ?
    """, (user_id, anime_id))

    fav = cursor.fetchone()

    conn.close()

    return fav is not None


def toggle_favorite(user_id, anime_id):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    if is_favorite(user_id, anime_id):

        cursor.execute("""
            DELETE FROM favorites
            WHERE user_id = ?
            AND anime_id = ?
        """, (user_id, anime_id))

    else:

        cursor.execute("""
            INSERT INTO favorites (user_id, anime_id)
            VALUES (?, ?)
        """, (user_id, anime_id))

    conn.commit()
    conn.close()


# =========================================================
# MAIN VIEW
# =========================================================

def main(page: ft.Page, anime_id=None):

    set_theme(page)

    page.title = "OtakuZone - Anime Detail"
    page.scroll = "auto"

    page.window_width = 400
    page.window_height = 700
    page.window_resizable = False

    session = SessionManager(page)

    if not session.is_logged_in():
        page.go("/")
        return

    user_id = session.get_user_id()

    if anime_id is None:
        page.add(
            ft.Text(
                "Anime not found.",
                color="red"
            )
        )
        return

    anime = get_anime_by_id(anime_id)

    if not anime:
        page.add(
            ft.Text(
                "Anime not found.",
                color="red"
            )
        )
        return

    (
        anime_id,
        title,
        genre,
        category,
        description,
        image_url,
        trailer_url,
        streaming_link,
        rating,
        episode_count
    ) = anime

    fav_state = is_favorite(user_id, anime_id)

    current_episode = [None]
    episode_boxes = []

    # =========================================================
    # FAVORITE
    # =========================================================

    def handle_favorite(e):

        nonlocal fav_state

        toggle_favorite(user_id, anime_id)

        fav_state = not fav_state

        favorite_btn.controls[0].icon_color = (
            "red" if fav_state else "white"
        )

        page.update()

    # =========================================================
    # BACK
    # =========================================================

    def go_back(e):
        page.go("/home")

    # =========================================================
    # DESCRIPTION TOGGLE
    # =========================================================

    description_expanded = False

    def toggle_description(e):

        nonlocal description_expanded

        description_expanded = not description_expanded

        if description_expanded:

            description_icon.name = ft.Icons.KEYBOARD_ARROW_UP
            description_text.visible = True

        else:

            description_icon.name = ft.Icons.KEYBOARD_ARROW_DOWN
            description_text.visible = False

        page.update()

    # =========================================================
    # HEADER
    # =========================================================

    header = ft.Row(
        [
            ft.IconButton(
                icon=ft.Icons.ARROW_BACK,
                on_click=go_back
            ),

            ft.Text(
                title,
                size=20,
                weight="bold",
                color="white",
                width=320,
                overflow=ft.TextOverflow.ELLIPSIS,
                no_wrap=True
            ),
        ],

        alignment="start",
        vertical_alignment="center",
        width=400,
    )

    # =========================================================
    # IMAGE
    # =========================================================

    if image_url:

        initial_image = ft.Image(
            src=image_url,
            width=page.window_width,
            height=240,
            fit="cover",
        )

    else:

        initial_image = ft.Container(
            width=page.window_width,
            height=240,
            bgcolor="red",
        )

    media_container = ft.Container(
        content=initial_image,
        width=page.window_width,
        height=240,
        border_radius=6,
        clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
    )

    # =========================================================
    # EPISODE TITLE DISPLAY
    # =========================================================

    episode_title_display = ft.Container(
        content=ft.Text(
            "",
            size=14,
            weight="bold",
            color="white",
        ),

        alignment=ft.alignment.center_left,

        padding=ft.padding.symmetric(
            vertical=8,
            horizontal=20
        ),

        width=360,
        visible=False,
    )

    # =========================================================
    # FAVORITE BUTTON
    # =========================================================

    favorite_btn = ft.Column(
        [
            ft.IconButton(
                icon=ft.Icons.FAVORITE,
                icon_color=(
                    "red" if fav_state else "white"
                ),
                on_click=handle_favorite
            ),

            ft.Text(
                "Favorite",
                size=12,
                color="white"
            ),
        ],

        horizontal_alignment="center",
        width=100,
    )

    # =========================================================
    # SHARE BUTTON
    # =========================================================

    def share_anime(e):

        share_text = f"""
Anime: {title}

Watch Trailer:
{trailer_url or "No trailer available"}

Watch Anime:
{streaming_link or "No streaming link available"}
"""

        page.set_clipboard(share_text)

        snack = ft.SnackBar(
            content=ft.Text(
                "Anime info copied to clipboard!"
            ),
            bgcolor="#E50914"
        )

        page.overlay.append(snack)

        snack.open = True

        page.update()

    share_btn = ft.Column(
        [
            ft.IconButton(
                icon=ft.Icons.SHARE,
                icon_color="white",
                on_click=share_anime
            ),

            ft.Text(
                "Share",
                size=12,
                color="white"
            ),
        ],

        horizontal_alignment="center",
        width=100,
    )

    # =========================================================
    # TRAILER BUTTON
    # =========================================================

    def open_trailer(e):

        if trailer_url:
            webbrowser.open(trailer_url)

    trailer_btn = ft.Column(
        [
            ft.IconButton(
                icon=ft.Icons.PLAY_ARROW,
                icon_color="#E50914",
                on_click=open_trailer
            ),

            ft.Text(
                "Trailer",
                size=12,
                color="white"
            ),
        ],

        horizontal_alignment="center",
        width=100,
    )

    # =========================================================
    # GENRES
    # =========================================================

    genres = [
        g.strip()
        for g in genre.split(",")
        if g.strip()
    ]

    if category:
        genres.append(category)

    genre_category_line = " | ".join(genres)

    # =========================================================
    # DESCRIPTION
    # =========================================================

    description_icon = ft.Icon(
        name=ft.Icons.KEYBOARD_ARROW_DOWN,
        color="white",
        size=18
    )

    description_text = ft.Text(
        description,
        size=14,
        color="white",
        selectable=True,
        width=360,
        visible=False
    )

    description_row = ft.GestureDetector(
        content=ft.Row(
            [
                ft.Text(
                    "Description",
                    size=14,
                    color="white",
                    weight="bold"
                ),

                description_icon,
            ],

            alignment="start",
            vertical_alignment="center",
        ),

        on_tap=toggle_description,
        mouse_cursor="click",
    )

    # =========================================================
    # DIALOG HELPER
    # =========================================================

    def show_message(title_text, content_text):

        dialog = ft.AlertDialog(
            title=ft.Text(title_text),

            content=ft.Text(content_text),

            actions=[
                ft.TextButton(
                    "OK",
                    on_click=lambda e: close_dialog(dialog)
                )
            ],
        )

        page.overlay.append(dialog)

        dialog.open = True

        page.update()

    def close_dialog(dialog):

        dialog.open = False
        page.update()

    # =========================================================
    # PLAY EPISODE
    # =========================================================

    def play_episode(episode_number):

        episode_data = get_episode_links(
            anime_id,
            episode_number
        )

        if not episode_data:

            show_message(
                "Episode Not Available",
                f"Episode {episode_number} links are unavailable."
            )

            return

        (
            ep_title,
            trailer_link,
            external_link,
            duration
        ) = episode_data

        current_episode[0] = episode_number

        episode_title_display.content.value = (
            f"Episode {episode_number}: "
            f"{ep_title or 'Untitled'}"
        )

        episode_title_display.visible = True

        # Highlight active episode

        for i, box in enumerate(episode_boxes):

            ep_num = i + 1

            if ep_num == episode_number:

                box.style = ft.ButtonStyle(
                    bgcolor="#E50914",

                    shape=ft.RoundedRectangleBorder(
                        radius=4
                    ),
                )

            else:

                box.style = ft.ButtonStyle(
                    bgcolor={
                        ft.ControlState.DEFAULT: "#444444",
                        ft.ControlState.HOVERED: "#E50914",
                    },

                    shape=ft.RoundedRectangleBorder(
                        radius=4
                    ),
                )

        page.update()

        # Open streaming link

        if external_link:

            webbrowser.open(external_link)

        elif trailer_link:

            webbrowser.open(trailer_link)

        else:

            show_message(
                "No Link Available",
                "This episode currently has no streaming link."
            )

    # =========================================================
    # HANDLE EPISODE CLICK
    # =========================================================

    def handle_episode_click(episode_number):

        play_episode(episode_number)

    # =========================================================
    # EPISODE BUTTONS
    # =========================================================

    for i in range(episode_count):

        ep_num = i + 1

        btn = ft.ElevatedButton(
            content=ft.Text(
                str(ep_num),
                color="white",
                size=13,
                weight="bold"
            ),

            style=ft.ButtonStyle(
                bgcolor={
                    ft.ControlState.DEFAULT: "#444444",
                    ft.ControlState.HOVERED: "#E50914",
                },

                shape=ft.RoundedRectangleBorder(
                    radius=4
                ),
            ),

            width=36,
            height=36,
            data=ep_num,
        )

        btn.on_click = (
            lambda e:
            handle_episode_click(e.control.data)
        )

        episode_boxes.append(btn)

    # =========================================================
    # EPISODES GRID
    # =========================================================

    episodes_grid = ft.GridView(
        controls=episode_boxes,

        max_extent=44,

        child_aspect_ratio=1,

        spacing=8,

        run_spacing=8,

        padding=ft.padding.only(
            top=4,
            bottom=4
        ),

        width=360,

        expand=False,
    )

    # =========================================================
    # INFO SECTION
    # =========================================================

    info = ft.Column(
        [
            ft.Text(
                genre_category_line,
                size=14,
                color="#b3b3b3",
                width=360
            ),

            ft.Text(
                f"Rating: {rating or 'N/A'}",
                size=14,
                color="#E50914",
                weight="bold"
            ),

            description_row,

            description_text,

            ft.Divider(color="#E50914"),

            ft.Text(
                "Episodes",
                size=18,
                weight="bold",
                color="white",
                width=360
            ),

            episodes_grid,
        ],

        spacing=6,
        width=400,
    )

    # =========================================================
    # ACTIONS
    # =========================================================

    actions = ft.Row(
        [
            favorite_btn,
            share_btn,
            trailer_btn
        ],

        alignment="spaceAround",
        width=360,
    )

    # =========================================================
    # WATCH LEGALLY BUTTON
    # =========================================================

    def open_streaming_link(e):

        if streaming_link:

            webbrowser.open(streaming_link)

        else:

            show_message(
                "No Streaming Link",
                "This anime has no legal streaming link yet."
            )

    watch_legally_btn = ft.ElevatedButton(
        "Watch Legally",

        icon=ft.Icons.OPEN_IN_NEW,

        bgcolor="#E50914",

        color="white",

        width=250,

        on_click=open_streaming_link
    )

    # =========================================================
    # MAIN LAYOUT
    # =========================================================

    layout = ft.Column(
        [
            header,

            media_container,

            episode_title_display,

            ft.Container(
                actions,
                alignment=ft.alignment.center,
                width=400,
            ),

            ft.Container(
                watch_legally_btn,
                alignment=ft.alignment.center,
                padding=10,
            ),

            ft.Container(
                info,
                alignment=ft.alignment.center,
                padding=10,
                width=400,
            ),
        ],

        width=400,

        alignment="start",

        horizontal_alignment="center",

        scroll="auto",

        spacing=10,
    )

    page.add(layout)


if __name__ == "__main__":
    ft.app(target=main)