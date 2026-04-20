from app.config import settings
from app.db import initialize_database


def main() -> None:
    initialize_database()
    print(settings.database_path)


if __name__ == "__main__":
    main()
