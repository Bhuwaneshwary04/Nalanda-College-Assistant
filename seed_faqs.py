import json
from pathlib import Path

from app import create_app
from app.extensions import db
from app.models.admin import Admin
from app.models.faq import FAQ


def main():

    app = create_app()

    with app.app_context():

        username = input("Enter existing admin username: ").strip()

        admin = Admin.query.filter_by(username=username).first()

        if admin is None:
            print("Admin not found. Run create_admin.py first.")
            return

        if FAQ.query.count() > 0:
            print("FAQs already exist. Import cancelled to prevent duplicates.")
            return

        path = Path(__file__).resolve().parent / "data" / "demo_faqs.json"

        with path.open(encoding="utf-8") as file:
            faqs = json.load(file)

        if len(faqs) != 50:
            raise ValueError("Expected 50 demonstration FAQs.")

        try:

            for item in faqs:

                faq = FAQ(
                    admin_id=admin.admin_id,
                    question=item["question"],
                    question_variants=item["question_variants"],
                    answer=item["answer"],
                    category=item["category"]
                )

                db.session.add(faq)

            db.session.commit()

            print("50 demonstration FAQs imported successfully!")

        except Exception:

            db.session.rollback()
            raise


if __name__ == "__main__":
    main()
