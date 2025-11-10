from app import db, app

def create_tables():
    with app.app_context():
        try:
            db.drop_all()
            db.create_all()
            print("Successfully created all database tables")
        except Exception as e:
            print(f"Error creating tables: {str(e)}")

if __name__ == '__main__':
    create_tables()
