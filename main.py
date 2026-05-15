import flet as ft
from dotenv import load_dotenv

# =========================================================
# LOAD ENV VARIABLES
# =========================================================

load_dotenv()

# =========================================================
# IMPORT VIEWS
# =========================================================

from views.login_view import main as login_view
from views.signup_view import main as signup_view
from views.user_home_view import main as user_home
from views.favorites_view import main as favorites_view
from views.anime_detail_view import main as anime_detail_view
from views.admin_view import main as admin_view
from views.profile_view import main as profile_view
from views.forgot_password_view import main as forgot_password_view
from views.two_factor_verify_view import main as two_factor_verify_view
from views.email_verification_view import main as email_verification_view

from services.session_manager import SessionManager


# =========================================================
# MAIN APP
# =========================================================

def main(page: ft.Page):

    # =====================================================
    # PAGE CONFIG
    # =====================================================

    page.title = "OtakuZone"
    page.theme_mode = ft.ThemeMode.DARK

    page.window.width = 400
    page.window.height = 700
    page.window.resizable = False

    session = SessionManager(page)

    # =====================================================
    # WINDOW HELPERS
    # =====================================================

    def set_mobile_window():
        page.window.width = 400
        page.window.height = 700
        page.window.resizable = False
        page.window.maximized = False
        page.update()

    def set_admin_window():
        page.window.width = 1920
        page.window.height = 1080
        page.window.resizable = True
        page.window.maximized = True
        page.update()

    # =====================================================
    # ROUTER
    # =====================================================

    def navigate(route):

        user_id = session.get_user_id()
        role = session.get_role()

        # =================================================
        # WINDOW BEHAVIOR
        # =================================================

        if route.startswith("/admin"):

            if role == "admin":
                set_admin_window()

        elif route in ["/home", "/favorites"]:

            if role != "admin":
                set_mobile_window()

        elif route.startswith("/detail/"):

            set_mobile_window()

        elif route == "/profile":

            if role == "admin":
                set_admin_window()
            else:
                set_mobile_window()

        elif route in [
            "/",
            "/login",
            "/signup",
            "/forgot-password",
            "/2fa-verify",
            "/verify-email",
        ]:
            set_mobile_window()

        # =================================================
        # CLEAR PAGE
        # =================================================

        page.controls.clear()

        # =================================================
        # ROUTES
        # =================================================

        # LOGIN
        if route in ["/", "/login"]:
            login_view(page)

        # SIGNUP
        elif route == "/signup":
            signup_view(page)

        # FORGOT PASSWORD
        elif route == "/forgot-password":
            forgot_password_view(page)

        # EMAIL VERIFICATION
        elif route == "/verify-email":

            email = page.session.get("verification_email")
            name = page.session.get("verification_name")

            if email and name:
                email_verification_view(page, email, name)
            else:
                page.go("/signup")

        # TWO FACTOR VERIFY
        elif route == "/2fa-verify":

            user_data = page.session.get("2fa_user_data")

            if user_data:
                two_factor_verify_view(page)
            else:
                page.go("/login")

        # USER HOME
        elif route == "/home":

            if user_id:
                user_home(page)
            else:
                page.go("/login")

        # FAVORITES
        elif route == "/favorites":

            if user_id:
                favorites_view(page)
            else:
                page.go("/login")

        # ANIME DETAIL
        elif route.startswith("/detail/"):

            if user_id:

                try:
                    anime_id = int(route.split("/")[-1])
                    anime_detail_view(page, anime_id=anime_id)

                except:
                    page.add(
                        ft.Text(
                            "Invalid Anime ID",
                            color="red",
                            size=18,
                        )
                    )

            else:
                page.go("/login")

        # ADMIN
        elif route == "/admin":

            if role == "admin":
                admin_view(page)
            else:
                page.go("/login")

        # PROFILE
        elif route == "/profile":

            if user_id:
                profile_view(page)
            else:
                page.go("/login")

        # 404
        else:

            page.add(
                ft.Container(
                    content=ft.Column(
                        [
                            ft.Text(
                                "404",
                                size=60,
                                weight="bold",
                                color="#E50914",
                            ),

                            ft.Text(
                                "Page Not Found",
                                size=20,
                                color="white",
                            ),

                            ft.ElevatedButton(
                                "Go Home",
                                bgcolor="#E50914",
                                color="white",
                                on_click=lambda e: page.go("/home"),
                            ),
                        ],
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=15,
                    ),
                    expand=True,
                    alignment=ft.alignment.center,
                )
            )

        page.update()

    # =====================================================
    # ROUTE CHANGE LISTENER
    # =====================================================

    page.on_route_change = lambda e: navigate(page.route)

    # =====================================================
    # INITIAL ROUTE
    # =====================================================

    page.go("/")


# =========================================================
# RUN APP
# =========================================================

if __name__ == "__main__":
    ft.app(
        target=main,
        view=ft.AppView.FLET_APP
    )