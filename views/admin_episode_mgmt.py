import flet as ft
import sqlite3
import webbrowser
from theme import primary_button

DB_PATH = "database/otakuzone.db"

# ===== DATABASE FUNCTIONS =====

def get_episodes(anime_id):
    """Get all episodes for a specific anime"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT 
            id,
            episode_number,
            title,
            trailer_url,
            external_link,
            duration,
            upload_date
        FROM episodes
        WHERE anime_id = ?
        ORDER BY episode_number
    """, (anime_id,))

    data = cursor.fetchall()
    conn.close()

    return data


def get_next_episode_number(anime_id):
    """Get next episode number"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT MAX(episode_number)
        FROM episodes
        WHERE anime_id = ?
    """, (anime_id,))

    row = cursor.fetchone()
    conn.close()

    return (row[0] or 0) + 1


def episode_exists(anime_id, episode_number):
    """Check if episode already exists"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id
        FROM episodes
        WHERE anime_id = ?
        AND episode_number = ?
    """, (anime_id, episode_number))

    exists = cursor.fetchone() is not None
    conn.close()

    return exists


def add_episode(
    anime_id,
    episode_number,
    title,
    trailer_url,
    external_link,
    duration=None
):
    """Add episode"""

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO episodes (
            anime_id,
            episode_number,
            title,
            trailer_url,
            external_link,
            duration
        )
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        anime_id,
        episode_number,
        title,
        trailer_url,
        external_link,
        duration
    ))

    conn.commit()
    conn.close()


def update_episode(
    episode_id,
    title,
    trailer_url,
    external_link,
    duration
):
    """Update episode"""

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE episodes
        SET
            title = ?,
            trailer_url = ?,
            external_link = ?,
            duration = ?
        WHERE id = ?
    """, (
        title,
        trailer_url,
        external_link,
        duration,
        episode_id
    ))

    conn.commit()
    conn.close()


def delete_episode(episode_id):
    """Delete episode"""

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        DELETE FROM episodes
        WHERE id = ?
    """, (episode_id,))

    conn.commit()
    conn.close()


def get_anime_info(anime_id):
    """Get anime title"""

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT title
        FROM anime
        WHERE id = ?
    """, (anime_id,))

    row = cursor.fetchone()
    conn.close()

    return row[0] if row else "Unknown Anime"


# ===== MAIN VIEW =====

def episode_management_view(page: ft.Page, anime_id: int):

    anime_title = get_anime_info(anime_id)

    episodes_list = ft.Column(spacing=10)

    # ===== REFRESH =====

    def refresh_episodes():

        episodes_list.controls.clear()

        header = ft.Row(
            [
                ft.Text(
                    "Ep#",
                    width=60,
                    weight="bold",
                    color="white"
                ),

                ft.Text(
                    "Title",
                    width=220,
                    weight="bold",
                    color="white"
                ),

                ft.Text(
                    "Duration",
                    width=100,
                    weight="bold",
                    color="white"
                ),

                ft.Text(
                    "Links",
                    width=180,
                    weight="bold",
                    color="white"
                ),

                ft.Text(
                    "Actions",
                    width=120,
                    weight="bold",
                    color="white"
                ),
            ]
        )

        episodes_list.controls.append(header)
        episodes_list.controls.append(
            ft.Divider(color="#E50914")
        )

        episodes = get_episodes(anime_id)

        if not episodes:

            episodes_list.controls.append(
                ft.Container(
                    content=ft.Column(
                        [
                            ft.Icon(
                                ft.Icons.VIDEO_LIBRARY_OUTLINED,
                                size=60,
                                color="#444"
                            ),

                            ft.Text(
                                "No episodes yet",
                                size=16,
                                color="#b3b3b3"
                            ),

                            ft.Text(
                                "Click Add Episode",
                                size=12,
                                color="#666"
                            ),
                        ],
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=10,
                    ),
                    alignment=ft.alignment.center,
                    padding=50,
                )
            )

        else:

            for ep in episodes:

                (
                    ep_id,
                    ep_num,
                    ep_title,
                    trailer_url,
                    external_link,
                    duration,
                    upload_date
                ) = ep

                link_buttons = ft.Row(
                    [
                        ft.IconButton(
                            icon=ft.Icons.PLAY_ARROW,
                            icon_color="#E50914",
                            tooltip="Watch Trailer",
                            on_click=lambda e,
                            url=trailer_url:
                                webbrowser.open(url)
                                if url else None
                        ),

                        ft.IconButton(
                            icon=ft.Icons.OPEN_IN_NEW,
                            icon_color="#00C853",
                            tooltip="Open Legal Stream",
                            on_click=lambda e,
                            url=external_link:
                                webbrowser.open(url)
                                if url else None
                        ),
                    ],
                    spacing=5,
                )

                row = ft.Row(
                    [
                        ft.Text(
                            str(ep_num),
                            width=60,
                            color="white",
                            weight="bold"
                        ),

                        ft.Text(
                            ep_title or "Untitled",
                            width=220,
                            color="#b3b3b3"
                        ),

                        ft.Text(
                            duration or "N/A",
                            width=100,
                            color="#E50914"
                        ),

                        ft.Container(
                            content=link_buttons,
                            width=180
                        ),

                        ft.Row(
                            [
                                ft.IconButton(
                                    icon=ft.Icons.EDIT,
                                    icon_color="#E50914",
                                    tooltip="Edit",
                                    on_click=lambda e,
                                    episode=ep:
                                        open_episode_form(episode)
                                ),

                                ft.IconButton(
                                    icon=ft.Icons.DELETE,
                                    icon_color="red",
                                    tooltip="Delete",
                                    on_click=lambda e,
                                    ep_id=ep_id,
                                    ep_num=ep_num:
                                        confirm_delete(ep_id, ep_num)
                                ),
                            ],
                            spacing=5,
                        ),
                    ]
                )

                episodes_list.controls.append(row)

        page.update()

    # ===== DELETE =====

    def confirm_delete(ep_id, ep_num):

        def delete_confirmed(e):
            delete_episode(ep_id)

            dialog.open = False
            page.update()

            refresh_episodes()

        def cancel_delete(e):
            dialog.open = False
            page.update()

        dialog = ft.AlertDialog(
            modal=True,

            title=ft.Text("Confirm Delete"),

            content=ft.Text(
                f"Delete Episode {ep_num}?"
            ),

            actions=[
                ft.TextButton(
                    "Cancel",
                    on_click=cancel_delete
                ),

                ft.ElevatedButton(
                    "Delete",
                    bgcolor="red",
                    color="white",
                    on_click=delete_confirmed
                ),
            ],
        )

        page.overlay.append(dialog)
        dialog.open = True
        page.update()

    # ===== FORM =====

    def open_episode_form(episode=None):

        is_edit_mode = episode is not None

        if is_edit_mode:

            (
                ep_id,
                ep_num,
                ep_title,
                trailer_url,
                external_link,
                duration,
                upload_date
            ) = episode

        else:

            ep_num = get_next_episode_number(anime_id)
            ep_title = ""
            trailer_url = ""
            external_link = ""
            duration = ""

        episode_number_field = ft.TextField(
            label="Episode Number",
            value=str(ep_num),
            width=350,
            border_color="#E50914",
            disabled=is_edit_mode,
        )

        title_field = ft.TextField(
            label="Episode Title",
            value=ep_title,
            width=350,
            border_color="#E50914",
        )

        duration_field = ft.TextField(
            label="Duration",
            value=duration,
            width=350,
            border_color="#E50914",
        )

        trailer_field = ft.TextField(
            label="YouTube Trailer URL",
            value=trailer_url,
            width=350,
            border_color="#E50914",
        )

        streaming_field = ft.TextField(
            label="Legal Streaming URL",
            value=external_link,
            width=350,
            border_color="#E50914",
        )

        form_message = ft.Text(
            value="",
            size=12,
            text_align="center"
        )

        # ===== SAVE =====

        def save_episode(e):

            ep_number = episode_number_field.value.strip()
            ep_title_val = title_field.value.strip()
            ep_duration = duration_field.value.strip()
            trailer_val = trailer_field.value.strip()
            stream_val = streaming_field.value.strip()

            if not ep_number or not ep_title_val:

                form_message.value = (
                    "Episode number and title are required"
                )

                form_message.color = "red"

                page.update()
                return

            try:
                ep_number = int(ep_number)

            except:

                form_message.value = (
                    "Episode number must be numeric"
                )

                form_message.color = "red"

                page.update()
                return

            if (
                not is_edit_mode
                and episode_exists(anime_id, ep_number)
            ):

                form_message.value = (
                    f"Episode {ep_number} already exists"
                )

                form_message.color = "red"

                page.update()
                return

            if is_edit_mode:

                update_episode(
                    ep_id,
                    ep_title_val,
                    trailer_val,
                    stream_val,
                    ep_duration
                )

            else:

                add_episode(
                    anime_id,
                    ep_number,
                    ep_title_val,
                    trailer_val,
                    stream_val,
                    ep_duration
                )

            dialog.open = False

            page.update()

            refresh_episodes()

        # ===== CLOSE =====

        def close_dialog(e):

            dialog.open = False
            page.update()

        dialog = ft.AlertDialog(
            modal=True,

            title=ft.Container(
                ft.Text(
                    (
                        f"Edit Episode {ep_num}"
                        if is_edit_mode
                        else "Add New Episode"
                    ),
                    size=18,
                    weight="bold",
                    color="white"
                ),
                alignment=ft.alignment.center,
            ),

            content=ft.Container(
                content=ft.Column(
                    [
                        episode_number_field,
                        title_field,
                        duration_field,
                        trailer_field,
                        streaming_field,
                        form_message,
                    ],
                    spacing=10,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    scroll=ft.ScrollMode.AUTO,
                ),

                width=380,
                height=420,
            ),

            actions=[
                ft.TextButton(
                    "Cancel",
                    on_click=close_dialog
                ),

                ft.ElevatedButton(
                    "Save",
                    bgcolor="#E50914",
                    color="white",
                    on_click=save_episode
                ),
            ],

            actions_alignment=ft.MainAxisAlignment.END,
        )

        page.overlay.append(dialog)

        dialog.open = True

        page.update()

    # ===== BACK =====

    def go_back(e):
        page.go("/admin")

    # ===== HEADER =====

    header = ft.Row(
        [
            ft.IconButton(
                icon=ft.Icons.ARROW_BACK,
                icon_color="white",
                tooltip="Back",
                on_click=go_back,
            ),

            ft.Text(
                anime_title,
                size=22,
                weight="bold",
                color="white"
            ),
        ],

        alignment=ft.MainAxisAlignment.START,
        vertical_alignment=ft.CrossAxisAlignment.CENTER,
        expand=True,
        height=60,
    )

    title_and_add_row = ft.Row(
        [
            ft.Text(
                "Manage Episodes",
                size=16,
                weight="bold",
                color="white"
            ),

            ft.Container(expand=True),

            primary_button(
                "Add Episode",
                on_click=lambda e: open_episode_form(),
                width=150
            ),
        ]
    )

    layout = ft.Column(
        [
            ft.Container(
                header,
                bgcolor="#18191A",
                padding=ft.padding.symmetric(
                    horizontal=20,
                    vertical=10
                )
            ),

            title_and_add_row,

            ft.Divider(color="#E50914"),

            episodes_list,
        ],

        spacing=10,
        expand=True,
        scroll="auto",
    )

    refresh_episodes()

    return layout