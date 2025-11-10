# Fyyur - Musical Venue and Artist Booking Site

Fyyur is a musical venue and artist booking site that facilitates the discovery and bookings of shows between local performing artists and venues. This site lets you list new artists and venues, discover them, and list shows with artists as a venue owner.

## Features

- **Venue Management**: Create, view, edit, and delete venues
- **Artist Management**: Create, view, edit, and search for artists
- **Show Management**: Create and view shows between artists and venues
- **Search Functionality**: Search for venues and artists by name
- **Responsive Design**: Mobile-friendly interface
- **Database Integration**: PostgreSQL database with SQLAlchemy ORM
- **Form Validation**: Comprehensive form validation using WTForms

## Technology Stack

- **Backend**: Python 3.13, Flask 3.1.2
- **Database**: PostgreSQL with SQLAlchemy 2.0.31
- **Frontend**: HTML5, CSS3, Bootstrap 3, JavaScript
- **Forms**: Flask-WTF, WTForms
- **Database Migrations**: Flask-Migrate, Alembic
- **Date/Time**: Moment.js, Python-dateutil, Babel

## Project Structure

```
FinalFyurrProject/Project2/SQL/
├── app.py                 # Main Flask application
├── config.py             # Configuration settings
├── forms.py              # WTForms form definitions
├── requirements.txt      # Python dependencies
├── migrations/           # Database migration files
├── static/              # Static assets (CSS, JS, images)
│   ├── css/
│   ├── js/
│   ├── img/
│   └── fonts/
├── templates/           # Jinja2 templates
│   ├── layouts/
│   ├── pages/
│   ├── forms/
│   └── errors/
└── README.md           # This file
```

## Installation & Setup

### Prerequisites

- Python 3.8 or higher
- PostgreSQL 12 or higher
- pip (Python package manager)

### 1. Clone the Repository

```bash
git clone <repository-url>
cd FinalFyurrProject/Project2/SQL
```

### 2. Create Virtual Environment

```bash
python -m venv venv
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Database Setup

1. **Install PostgreSQL** and create a database named `project`

2. **Update Database Configuration** in `config.py`:
   ```python
   SQLALCHEMY_DATABASE_URI = 'postgresql://username:password@localhost:5432/project'
   ```

3. **Initialize Database**:
   ```bash
   flask db init
   flask db migrate -m "Initial migration"
   flask db upgrade
   ```

### 5. Run the Application

```bash
python app.py
```

The application will be available at `http://localhost:5000`

## Database Models

### Venue
- **id**: Primary key
- **name**: Venue name
- **city**: City location
- **state**: State location
- **address**: Street address
- **phone**: Contact phone number
- **genres**: Array of music genres
- **image_link**: Venue image URL
- **facebook_link**: Facebook page URL
- **website**: Website URL
- **seeking_talent**: Boolean for talent seeking
- **seeking_description**: Description of talent needs

### Artist
- **id**: Primary key
- **name**: Artist name
- **city**: City location
- **state**: State location
- **phone**: Contact phone number
- **genres**: Array of music genres
- **image_link**: Artist image URL
- **facebook_link**: Facebook page URL
- **website**: Website URL
- **seeking_venue**: Boolean for venue seeking
- **seeking_description**: Description of venue needs

### Show
- **id**: Primary key
- **venue_id**: Foreign key to Venue
- **artist_id**: Foreign key to Artist
- **start_time**: Show date and time
- **venue_name**: Venue name (denormalized)
- **artist_name**: Artist name (denormalized)
- **artist_image_link**: Artist image (denormalized)

## API Endpoints

### Venues
- `GET /venues` - List all venues grouped by city/state
- `GET /venues/<int:venue_id>` - Show specific venue details
- `GET /venues/create` - Show venue creation form
- `POST /venues/create` - Create new venue
- `GET /venues/<int:venue_id>/edit` - Show venue edit form
- `POST /venues/<int:venue_id>/edit` - Update venue
- `DELETE /venues/<int:venue_id>` - Delete venue
- `POST /venues/search` - Search venues by name

### Artists
- `GET /artists` - List all artists with pagination
- `GET /artists/<int:artist_id>` - Show specific artist details
- `GET /artists/create` - Show artist creation form
- `POST /artists/create` - Create new artist
- `GET /artists/<int:artist_id>/edit` - Show artist edit form
- `POST /artists/<int:artist_id>/edit` - Update artist
- `POST /artists/search` - Search artists by name

### Shows
- `GET /shows` - List all shows
- `GET /shows/create` - Show show creation form
- `POST /shows/create` - Create new show

## Configuration

### Environment Variables

Create a `.env` file in the project root:

```env
SECRET_KEY=your-secret-key-here
DATABASE_URL=postgresql://username:password@localhost:5432/project
FLASK_ENV=development
FLASK_DEBUG=True
```

### Database Configuration

Update `config.py` with your database credentials:

```python
SQLALCHEMY_DATABASE_URI = 'postgresql://username:password@localhost:5432/project'
SQLALCHEMY_TRACK_MODIFICATIONS = False
```

## Development

### Running in Development Mode

```bash
export FLASK_ENV=development
export FLASK_DEBUG=True
python app.py
```

### Database Migrations

```bash
# Create migration
flask db migrate -m "Description of changes"

# Apply migration
flask db upgrade

# Downgrade migration
flask db downgrade
```

### Adding Sample Data

Run the population script to add sample data:

```bash
python populate_shows.py
```

## Troubleshooting

### Common Issues

1. **Import Errors**: Ensure all dependencies are installed with correct versions
2. **Database Connection**: Verify PostgreSQL is running and credentials are correct
3. **Migration Issues**: Check database permissions and table existence
4. **Port Conflicts**: Ensure port 5000 is available or change in app.py

### Dependency Conflicts

If you encounter dependency conflicts, try:

```bash
pip install --force-reinstall -r requirements.txt
```

### Python Version Compatibility

This project requires Python 3.8+. For Python 3.13 compatibility, ensure you have:
- Flask 3.1.2+
- SQLAlchemy 2.0.31+
- Jinja2 3.1.6+

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/new-feature`)
3. Commit your changes (`git commit -am 'Add new feature'`)
4. Push to the branch (`git push origin feature/new-feature`)
5. Create a Pull Request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For support and questions:
- Create an issue in the repository
- Check the troubleshooting section above
- Review Flask and SQLAlchemy documentation

## Acknowledgments

- Flask framework and community
- SQLAlchemy ORM
- Bootstrap for responsive design
- Font Awesome for icons
- Moment.js for date formatting

---

**Note**: This is a learning project for understanding Flask web development, database modeling, and full-stack web application architecture.
