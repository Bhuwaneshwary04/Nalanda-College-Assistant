
from getpass import getpass

from app import create_app
from app.admin.services import create_admin


def main():

    app = create_app()

    with app.app_context():

        print("\n--- EduBot Admin Account Setup ---\n")

        username = input("Enter admin username: ").strip()

        if not username:
            print("Username cannot be empty.")
            return

        password = getpass("Enter admin password: ")

        if len(password) < 12 or len(password) > 128:
            print("Password must contain between 12 and 128 characters.")
            return

        confirm_password = getpass("Confirm admin password: ")

        if password != confirm_password:
            print("Passwords do not match.")
            return

        try:
            admin = create_admin(username, password)

            print(
                f"\nAdmin account '{admin.username}' "
                "created successfully!"
            )

        except ValueError as error:
            print(f"\nUnable to create admin: {error}")


if __name__ == "__main__":
    main()
