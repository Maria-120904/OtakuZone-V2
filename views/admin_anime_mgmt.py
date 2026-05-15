import flet as ft
import sqlite3
from theme import primary_button
from services.session_manager import SessionManager

DB_PATH = "database/otakuzone.db"

GENRE_CHOICES = [
    "Action",
    "Supernatural",
    "Fantasy",
    "Adventure",
    "Sports",
    "Psychological",
    "Horror",
    "Superhero",
    "Romance",
    "Drama",
    "Mystery",
    "Historical",
    "Sci-Fi",
    "Comedy"
]

CATEGORY_CHOICES = [
    "Movie",
    "Ongoing",
    "Completed",
    "Upcoming",
    "Popular",
    "TV Series",
    "Last Update"
]


# ===== DATABASE =====

def get_all_anime():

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
    """)

    data = cursor.fetchall()

    conn.close()

    return data


def add_anime(
    title,
    genre,
    category,
    description,
    image_url,
    trailer_url,
    streaming_link,
    rating
):

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO anime (
            title,
            genre,
            category,
            description,
            image_url,
            trailer_url,
            streaming_link,
            rating
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        title,
        genre,
        category,
        description,
        image_url,
        trailer_url,
        streaming_link,
        rating
    ))

    conn.commit()
    conn.close()


def update_anime(
    anime_id,
    title,
    genre,
    category,
    description,
    image_url,
    trailer_url,
    streaming_link,
    rating
):

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE anime
        SET
            title = ?,
            genre = ?,
            category = ?,
            description = ?,
            image_url = ?,
            trailer_url = ?,
            streaming_link = ?,
            rating = ?
        WHERE id = ?
    """, (
        title,
        genre,
        category,
        description,
        image_url,
        trailer_url,
        streaming_link,
        rating,
        anime_id
    ))

    conn.commit()
    conn.close()


def delete_anime(anime_id):

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        DELETE FROM anime
        WHERE id = ?
    """, (anime_id,))

    conn.commit()
    conn.close()


# ===== MAIN VIEW =====

def anime_management_view(page: ft.Page):

    session = SessionManager(page)

    if (
        not session.is_logged_in()
        or session.get_role() != "admin"
    ):

        return ft.Text(
            "Unauthorized",
            color="red"
        )

    anime_list_view = ft.Column(spacing=10)

    # ===== REFRESH =====

    def refresh_anime_list():

        anime_list_view.controls.clear()

        header_row = ft.Row(
            [
                ft.Text(
                    "Title",
                    width=180,
                    weight="bold",
                    color="white"
                ),

                ft.Text(
                    "Genre",
                    width=150,
                    weight="bold",
                    color="white"
                ),

                ft.Text(
                    "Category",
                    width=120,
                    weight="bold",
                    color="white"
                ),

                ft.Text(
                    "Episodes",
                    width=80,
                    weight="bold",
                    color="white"
                ),

                ft.Text(
                    "Rating",
                    width=80,
                    weight="bold",
                    color="white"
                ),

                ft.Text(
                    "Actions",
                    width=150,
                    weight="bold",
                    color="white"
                ),
            ]
        )

        anime_list_view.controls.append(header_row)

        anime_list_view.controls.append(
            ft.Divider(color="#E50914")
        )

        animes = get_all_anime()

        if not animes:

            anime_list_view.controls.append(
                ft.Text(
                    "No anime found.",
                    color="#b3b3b3",
                    italic=True
                )
            )

        for a in animes:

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
            ) = a

            row = ft.Row(
                [
                    ft.Text(
                        title,
                        width=180,
                        color="white"
                    ),

                    ft.Text(
                        genre,
                        width=150,
                        color="#b3b3b3"
                    ),

                    ft.Text(
                        category,
                        width=120,
                        color="#E50914"
                    ),

                    ft.Text(
                        str(episode_count),
                        width=80,
                        color="white"
                    ),

                    ft.Text(
                        str(rating or "N/A"),
                        width=80,
                        color="#00E676"
                    ),

                    ft.Row(
                        [
                            ft.IconButton(
                                icon=ft.Icons.MOVIE,
                                icon_color="#00ff00",
                                tooltip="Manage Episodes",

                                on_click=lambda e,
                                aid=anime_id:
                                    page.go(
                                        f"/admin/episodes/{aid}"
                                    )
                            ),

                            ft.IconButton(
                                icon=ft.Icons.EDIT,
                                icon_color="#E50914",
                                tooltip="Edit",

                                on_click=lambda e,
                                anime=a:
                                    open_edit_form(anime)
                            ),

                            ft.IconButton(
                                icon=ft.Icons.DELETE,
                                icon_color="red",
                                tooltip="Delete",

                                on_click=lambda e,
                                aid=anime_id,
                                t=title:
                                    confirm_delete(aid, t)
                            ),
                        ],

                        spacing=5,
                    ),
                ]
            )

            anime_list_view.controls.append(row)

        page.update()

    # ===== DELETE =====

    def confirm_delete(anime_id, anime_title):

        def delete_confirmed(e):

            delete_anime(anime_id)

            dialog.open = False

            page.update()

            refresh_anime_list()

        def cancel_delete(e):

            dialog.open = False
            page.update()

        dialog = ft.AlertDialog(
            modal=True,

            title=ft.Text("Confirm Delete"),

            content=ft.Text(
                f"Delete '{anime_title}'?"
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

    # ===== FORMS =====

    def open_add_form(e=None):
        open_anime_form()

    def open_edit_form(anime):
        open_anime_form(anime)

    def open_anime_form(anime=None):

        is_edit_mode = anime is not None

        if is_edit_mode:

            (
                anime_id,
                anime_title,
                anime_genres_str,
                anime_categories_str,
                anime_description,
                anime_image_url,
                anime_trailer_url,
                anime_streaming_link,
                anime_rating,
                episode_count
            ) = anime

            anime_genres = [
                g.strip()
                for g in anime_genres_str.split(",")
            ]

            anime_categories = [
                c.strip()
                for c in anime_categories_str.split(",")
            ]

        else:

            anime_title = ""
            anime_description = ""
            anime_image_url = ""
            anime_trailer_url = ""
            anime_streaming_link = ""
            anime_rating = ""

            anime_genres = []
            anime_categories = []

        # ===== FIELDS =====

        title = ft.TextField(
            label="Title",
            width=350,
            border_color="#E50914",
            value=anime_title,
        )

        description = ft.TextField(
            label="Description",
            width=350,
            multiline=True,
            min_lines=3,
            max_lines=5,
            border_color="#E50914",
            value=anime_description,
        )

        image_url = ft.TextField(
            label="Image URL",
            width=350,
            border_color="#E50914",
            value=anime_image_url,
        )

        trailer_url = ft.TextField(
            label="YouTube Trailer URL",
            width=350,
            border_color="#E50914",
            value=anime_trailer_url,
        )

        streaming_link = ft.TextField(
            label="Legal Streaming Link",
            width=350,
            border_color="#E50914",
            value=anime_streaming_link,
        )

        rating = ft.TextField(
            label="Rating (e.g. 8.9)",
            width=350,
            border_color="#E50914",
            value=str(anime_rating),
        )

        # ===== CHECKBOXES =====

        category_checks = [
            ft.Checkbox(
                label=c,
                value=c in anime_categories
            )
            for c in CATEGORY_CHOICES
        ]

        genre_checks = [
            ft.Checkbox(
                label=g,
                value=g in anime_genres
            )
            for g in GENRE_CHOICES
        ]

        form_message = ft.Text(
            value="",
            size=12,
            text_align="center"
        )

        # ===== SAVE =====

        def save_anime(e):

            t = title.value.strip()

            genres = [
                cb.label
                for cb in genre_checks
                if cb.value
            ]

            categories = [
                cb.label
                for cb in category_checks
                if cb.value
            ]

            desc = description.value.strip()

            img = image_url.value.strip()

            trailer = trailer_url.value.strip()

            stream = streaming_link.value.strip()

            rate = rating.value.strip()

            if (
                not t
                or not genres
                or not categories
            ):

                form_message.value = (
                    "Title, genre, and category are required"
                )

                form_message.color = "red"

                page.update()

                return

            if is_edit_mode:

                update_anime(
                    anime_id,
                    t,
                    ", ".join(genres),
                    ", ".join(categories),
                    desc,
                    img,
                    trailer,
                    stream,
                    rate
                )

            else:

                add_anime(
                    t,
                    ", ".join(genres),
                    ", ".join(categories),
                    desc,
                    img,
                    trailer,
                    stream,
                    rate
                )

            dialog.open = False

            page.update()

            refresh_anime_list()

        # ===== CLOSE =====

        def close_dialog(e):

            dialog.open = False
            page.update()

        # ===== DIALOG =====

        dialog = ft.AlertDialog(
            modal=True,

            title=ft.Container(
                ft.Text(
                    (
                        "Edit Anime"
                        if is_edit_mode
                        else "Add New Anime"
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
                        title,

                        ft.Text(
                            "Category",
                            color="#E50914",
                            weight="bold"
                        ),

                        ft.Column(
                            category_checks,
                            spacing=2
                        ),

                        ft.Text(
                            "Genre",
                            color="#E50914",
                            weight="bold"
                        ),

                        ft.Column(
                            genre_checks,
                            spacing=2
                        ),

                        description,

                        image_url,

                        trailer_url,

                        streaming_link,

                        rating,

                        form_message,
                    ],

                    spacing=10,

                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,

                    scroll=ft.ScrollMode.AUTO,
                ),

                width=380,
                height=520,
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
                    on_click=save_anime
                ),
            ],

            actions_alignment=ft.MainAxisAlignment.END,
        )

        page.overlay.append(dialog)

        dialog.open = True

        page.update()

    # ===== HEADER =====

    title_and_add_row = ft.Row(
        [
            ft.Text(
                "Manage Anime",
                size=16,
                weight="bold",
                color="white"
            ),

            ft.Container(expand=True),

            primary_button(
                "Add Anime",
                open_add_form,
                width=150
            ),
        ]
    )

    # ===== LAYOUT =====

    layout = ft.Column(
        [
            title_and_add_row,

            ft.Divider(color="#E50914"),

            anime_list_view,
        ],

        spacing=10,

        expand=True,

        scroll="auto"
    )

    refresh_anime_list()

    return layout