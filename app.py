#----------------------------------------------------------------------------#
# Imports
#----------------------------------------------------------------------------#

import json
import dateutil.parser
import babel
from flask import Flask, render_template, request, Response, flash, redirect, url_for
from flask_moment import Moment
from flask_migrate import Migrate
from sqlalchemy.exc import SQLAlchemyError
from flask_sqlalchemy import SQLAlchemy
import logging
from logging import Formatter, FileHandler
from flask_wtf import Form
from forms import *
from datetime import datetime
from flask import render_template
from flask import jsonify


#----------------------------------------------------------------------------#
# App Config.
#----------------------------------------------------------------------------#

app = Flask(__name__)
moment = Moment(app)
app.config.from_object('config')
db = SQLAlchemy(app)
migrate=Migrate(app,db)
# TODO: connect to a local postgresql database

#----------------------------------------------------------------------------#
# Models.
#----------------------------------------------------------------------------#

#----------------------------------------------------------------------------#
# Models.
#----------------------------------------------------------------------------#

class Venue(db.Model):
    __tablename__ = 'Venue'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String)
    city = db.Column(db.String(120))
    state = db.Column(db.String(120))
    address = db.Column(db.String(120))
    phone = db.Column(db.String(120))
    image_link = db.Column(db.String(500))
    facebook_link = db.Column(db.String(120))
    genres = db.Column(db.ARRAY(db.String))
    website = db.Column(db.String(120))
    seeking_talent = db.Column(db.Boolean, default=False)
    seeking_description = db.Column(db.String(500))
    shows = db.relationship('Show', backref='venue', lazy=True, cascade='all, delete-orphan')


    def __repr__(self):
        return f'<Venue {self.id} {self.name}>'

class Artist(db.Model):
    __tablename__ = 'Artist'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String)
    city = db.Column(db.String(120))
    state = db.Column(db.String(120))
    phone = db.Column(db.String(120))
    genres = db.Column(db.ARRAY(db.String))
    image_link = db.Column(db.String(500))
    facebook_link = db.Column(db.String(120))
    website = db.Column(db.String(120))
    seeking_venue = db.Column(db.Boolean, default=False)
    seeking_description = db.Column(db.String(500))
    shows = db.relationship('Show', backref='artist', lazy=True)

    def __repr__(self):
        return f'<Artist {self.id} {self.name}>'

class Show(db.Model):
    __tablename__ = 'Show'

    id = db.Column(db.Integer, primary_key=True)
    venue_id = db.Column(db.Integer, db.ForeignKey('Venue.id'), nullable=False)
    artist_id = db.Column(db.Integer, db.ForeignKey('Artist.id'), nullable=False)
    start_time = db.Column(db.DateTime, nullable=False)
    venue_name = db.Column(db.String, nullable=False)
    artist_name = db.Column(db.String, nullable=False)
    artist_image_link = db.Column(db.String, nullable=True)  # Add this line

    def __repr__(self):
        return (f'<Show {self.id} venue_id: {self.venue_id} artist_id: {self.artist_id} '
                f'venue_name: {self.venue_name} artist_name: {self.artist_name} '
                f'artist_image_link: {self.artist_image_link}>')


def format_datetime(value, format='medium'):
  date = dateutil.parser.parse(value)
  if format == 'full':
      format="EEEE MMMM, d, y 'at' h:mma"
  elif format == 'medium':
      format="EE MM, dd, y h:mma"
  return babel.dates.format_datetime(date, format, locale='en')

app.jinja_env.filters['datetime'] = format_datetime

#----------------------------------------------------------------------------#
# Controllers.
#----------------------------------------------------------------------------#

@app.route('/')
def index():
  return render_template('pages/home.html')


#  Venues
#  ----------------------------------------------------------------

@app.route('/venues')
def venues():
    # Get current time to compare with show times
    current_time = datetime.now()

    # Query all distinct cities and states
    locations = db.session.query(
        Venue.city, 
        Venue.state
    ).distinct(Venue.city, Venue.state).all()

    data = []

    # Iterate through each location
    for location in locations:
        venues_in_location = Venue.query.filter_by(
            city=location.city,
            state=location.state
        ).all()

        # Format venue data for each location
        formatted_venues = []
        for venue in venues_in_location:
            # Count upcoming shows for this venue
            upcoming_shows = db.session.query(Show).filter(
                Show.venue_id == venue.id,
                Show.start_time > current_time
            ).count()

            formatted_venues.append({
                "id": venue.id,
                "name": venue.name,
                "num_upcoming_shows": upcoming_shows
            })

        # Add location data with its venues
        data.append({
            "city": location.city,
            "state": location.state,
            "venues": formatted_venues
        })

    return render_template('pages/venues.html', areas=data)


@app.route('/venues/search', methods=['POST'])
def search_venues():
    # Get the search term from the form
    search_term = request.form.get('search_term', '')
    
    # Perform case-insensitive search using ilike
    venues = Venue.query.filter(
        Venue.name.ilike(f'%{search_term}%')
    ).all()

    # Get current time for upcoming shows count
    current_time = datetime.now()

    response = {
        "count": len(venues),
        "data": []
    }

    # Format each venue in the search results
    for venue in venues:
        # Count upcoming shows for this venue
        upcoming_shows_count = Show.query.filter(
            Show.venue_id == venue.id,
            Show.start_time > current_time
        ).count()

        response["data"].append({
            "id": venue.id,
            "name": venue.name,
            "num_upcoming_shows": upcoming_shows_count,
        })

    return render_template('pages/search_venues.html', 
        results=response, 
        search_term=search_term
    )


@app.route('/venues/<int:venue_id>')
def show_venue(venue_id):
    # Get the venue by venue_id
    venue = Venue.query.get_or_404(venue_id)
    
    # Get current time
    current_time = datetime.now()

    # Query all shows for this venue in a single query
    shows = db.session.query(Show).join(Artist).filter(
        Show.venue_id == venue_id
    ).all()

    # Separate past and upcoming shows
    past_shows = []
    upcoming_shows = []

    for show in shows:
        show_data = {
            "artist_id": show.artist_id,
            "artist_name": show.artist.name,
            "artist_image_link": show.artist.image_link,
            "start_time": show.start_time.strftime('%Y-%m-%d %H:%M:%S')
        }
        
        if show.start_time <= current_time:
            past_shows.append(show_data)
        else:
            upcoming_shows.append(show_data)

    # Format data
    data = {
        "id": venue.id,
        "name": venue.name,
        "genres": venue.genres,
        "address": venue.address,
        "city": venue.city,
        "state": venue.state,
        "phone": venue.phone,
        "website": venue.website,
        "facebook_link": venue.facebook_link,
        "seeking_talent": venue.seeking_talent,
        "seeking_description": venue.seeking_description,
        "image_link": venue.image_link,
        "past_shows": past_shows,
        "upcoming_shows": upcoming_shows,
        "past_shows_count": len(past_shows),
        "upcoming_shows_count": len(upcoming_shows)
    }

    return render_template('pages/show_venue.html', venue=data)


#  Create Venue
#  ----------------------------------------------------------------

@app.route('/venues/create', methods=['GET'])
def create_venue_form():
  form = VenueForm()
  return render_template('forms/new_venue.html', form=form)

@app.route('/venues/create', methods=['POST'])
def create_venue_submission():
    error = False
    body = {}
    
    try:
        # Get form data and store in body dictionary
        body = {
            'name': request.form.get('name', ''),
            'city': request.form.get('city', ''),
            'state': request.form.get('state', ''),
            'address': request.form.get('address', ''),
            'phone': request.form.get('phone', ''),
            'genres': request.form.getlist('genres'),
            'facebook_link': request.form.get('facebook_link', ''),
            'image_link': request.form.get('image_link', ''),
            'website': request.form.get('website_link', ''),
            'seeking_talent': True if request.form.get('seeking_talent') else False,
            'seeking_description': request.form.get('seeking_description', '')
        }

        # Validate required fields
        required_fields = ['name', 'city', 'state', 'address', 'phone']
        for field in required_fields:
            if not body[field]:
                raise ValueError(f'{field} is required')

        # Create new venue
        new_venue = Venue(**body)
        
        # Add and commit to database
        db.session.add(new_venue)
        db.session.commit()

        # Flash success message
        flash('Venue ' + body['name'] + ' was successfully listed!')

    except ValueError as e:
        error = True
        db.session.rollback()
        flash(f'Validation error: {str(e)}')
        
    except Exception as e:
        error = True
        db.session.rollback()
        print(f"Error: {e}")  # For debugging
        flash('An error occurred. Venue ' + body.get('name', '') + ' could not be listed.')
    
    finally:
        db.session.close()

    if error:
        # Return to form page on error
        return render_template('forms/new_venue.html', form=VenueForm())
    else:
        # Redirect to home page on success
        return redirect(url_for('index'))


@app.route('/venues/<venue_id>', methods=['DELETE'])
def delete_venue(venue_id):
    error = False
    response = {}
    
    try:
        # Begin transaction
        venue = Venue.query.get_or_404(venue_id)
        venue_name = venue.name

        # Check if venue exists
        if not venue:
            response = {
                'success': False,
                'error': 'Venue not found'
            }
            return jsonify(response), 404

        # Get all associated shows
        shows = Show.query.filter_by(venue_id=venue_id).all()
        
        # Delete all associated shows
        for show in shows:
            db.session.delete(show)
        
        # Delete the venue
        db.session.delete(venue)
        
        # Commit the transaction
        db.session.commit()

        flash(f'Venue {venue_name} and all associated shows were successfully deleted.')
        
        response = {
            'success': True,
            'message': f'Venue {venue_name} was successfully deleted'
        }
        return jsonify(response)

    except SQLAlchemyError as e:
        error = True
        db.session.rollback()
        print(f"Database error: {str(e)}")
        response = {
            'success': False,
            'error': 'Database error occurred'
        }
        flash(f'An error occurred. Venue could not be deleted.')
        return jsonify(response), 500

    except Exception as e:
        error = True
        db.session.rollback()
        print(f"Error: {str(e)}")
        response = {
            'success': False,
            'error': 'An unexpected error occurred'
        }
        flash(f'An error occurred. Venue could not be deleted.')
        return jsonify(response), 500

    finally:
        db.session.close()



#  Artists
#  ----------------------------------------------------------------
@app.route('/artists')
def artists():
    try:
        # Get page number from query parameters, default to 1
        page = request.args.get('page', 1, type=int)
        per_page = 10  # Number of artists per page
        
        # Get filter parameters
        state = request.args.get('state', '')
        city = request.args.get('city', '')
        
        # Start with base query
        query = Artist.query
        
        # Apply filters if provided
        if state:
            query = query.filter(Artist.state.ilike(f'%{state}%'))
        if city:
            query = query.filter(Artist.city.ilike(f'%{city}%'))
        
        # Order by name and paginate
        pagination = query.order_by(Artist.name).paginate(
            page=page,
            per_page=per_page,
            error_out=False
        )
        
        # Get current time for upcoming shows
        current_time = datetime.now()
        
        data = []
        
        for artist in pagination.items:
            # Get upcoming shows count
            upcoming_shows_count = db.session.query(Show).filter(
                Show.artist_id == artist.id,
                Show.start_time > current_time
            ).count()
            
            # Get recent shows count
            recent_shows_count = db.session.query(Show).filter(
                Show.artist_id == artist.id,
                Show.start_time <= current_time
            ).count()
            
            artist_data = {
                "id": artist.id,
                "name": artist.name,
                "city": artist.city,
                "state": artist.state,
                "phone": artist.phone,
                "genres": artist.genres,
                "image_link": artist.image_link,
                "facebook_link": artist.facebook_link,
                "website": artist.website,
                "seeking_venue": artist.seeking_venue,
                "seeking_description": artist.seeking_description,
                "num_upcoming_shows": upcoming_shows_count,
                "num_past_shows": recent_shows_count
            }
            
            data.append(artist_data)
        
        # Get unique states and cities for filters
        states = db.session.query(Artist.state).distinct().order_by(Artist.state).all()
        cities = db.session.query(Artist.city).distinct().order_by(Artist.city).all()
        
        return render_template(
            'pages/artists.html',
            artists=data,
            pagination=pagination,
            states=[state[0] for state in states],
            cities=[city[0] for city in cities],
            current_state=state,
            current_city=city
        )
    
    except SQLAlchemyError as e:
        db.session.rollback()
        print(f"Database error occurred: {str(e)}")
        flash('An error occurred while loading artists.')
        return render_template('errors/500.html'), 500
        
    except Exception as e:
        print(f"An error occurred: {str(e)}")
        flash('An error occurred while processing your request.')
        return render_template('errors/500.html'), 500
    
    finally:
        db.session.close()


@app.route('/artists/search', methods=['POST'])
def search_artists():
    # Get the search term from the form
    search_term = request.form.get('search_term', '')
    
    # Perform case-insensitive search using ilike
    artists = Artist.query.filter(
        Artist.name.ilike(f'%{search_term}%')
    ).all()

    # Get current time for upcoming shows count
    current_time = datetime.now()

    response = {
        "count": len(artists),
        "data": []
    }

    # Format each artist in the search results
    for artist in artists:
        # Count upcoming shows for this artist
        upcoming_shows_count = Show.query.filter(
            Show.artist_id == artist.id,
            Show.start_time > current_time
        ).count()

        response["data"].append({
            "id": artist.id,
            "name": artist.name,
            "num_upcoming_shows": upcoming_shows_count,
        })

    return render_template('pages/search_artists.html', 
        results=response, 
        search_term=search_term
    )


@app.route('/artists/<int:artist_id>')
def show_artist(artist_id):
    try:
        # Get the artist by artist_id
        artist = Artist.query.get_or_404(artist_id)
        
        # Get current time
        current_time = datetime.now()

        # Query upcoming shows for this artist
        upcoming_shows_query = db.session.query(Show).join(Venue).filter(
            Show.artist_id == artist_id,
            Show.start_time > current_time
        ).all()

        # Query past shows for this artist
        past_shows_query = db.session.query(Show).join(Venue).filter(
            Show.artist_id == artist_id,
            Show.start_time <= current_time
        ).all()

        # Format upcoming shows
        upcoming_shows = []
        for show in upcoming_shows_query:
            upcoming_shows.append({
                "venue_id": show.venue_id,
                "venue_name": show.venue.name,
                "venue_image_link": show.venue.image_link,
                "start_time": show.start_time.strftime('%Y-%m-%d %H:%M:%S')
            })

        # Format past shows
        past_shows = []
        for show in past_shows_query:
            past_shows.append({
                "venue_id": show.venue_id,
                "venue_name": show.venue.name,
                "venue_image_link": show.venue.image_link,
                "start_time": show.start_time.strftime('%Y-%m-%d %H:%M:%S')
            })

        # Format data according to the requirements
        data = {
            "id": artist.id,
            "name": artist.name,
            "genres": artist.genres,
            "city": artist.city,
            "state": artist.state,
            "phone": artist.phone,
            "website": artist.website,
            "facebook_link": artist.facebook_link,
            "seeking_venue": artist.seeking_venue,
            "seeking_description": artist.seeking_description,
            "image_link": artist.image_link,
            "past_shows": past_shows,
            "upcoming_shows": upcoming_shows,
            "past_shows_count": len(past_shows),
            "upcoming_shows_count": len(upcoming_shows)
        }

        return render_template('pages/show_artist.html', artist=data)

    except SQLAlchemyError as e:
        db.session.rollback()
        print(f"Database error occurred: {str(e)}")
        flash('An error occurred while loading the artist.')
        return render_template('errors/500.html'), 500
        
    except Exception as e:
        print(f"An error occurred: {str(e)}")
        flash('An error occurred while processing your request.')
        return render_template('errors/500.html'), 500
    
    finally:
        db.session.close()


#  Update
#  ----------------------------------------------------------------
@app.route('/artists/<int:artist_id>/edit', methods=['GET'])
def edit_artist(artist_id):
    try:
        # Get the artist by ID
        artist = Artist.query.get_or_404(artist_id)
        
        # Create form and populate it with existing data
        form = ArtistForm(obj=artist)
        
        # Populate form with current artist data
        artist_data = {
            "id": artist.id,
            "name": artist.name,
            "genres": artist.genres,
            "city": artist.city,
            "state": artist.state,
            "phone": artist.phone,
            "website": artist.website,
            "facebook_link": artist.facebook_link,
            "seeking_venue": artist.seeking_venue,
            "seeking_description": artist.seeking_description,
            "image_link": artist.image_link
        }
        
        return render_template('forms/edit_artist.html', form=form, artist=artist_data)

    except SQLAlchemyError as e:
        print(f"Database error occurred: {str(e)}")
        flash('An error occurred while loading the artist data.')
        return redirect(url_for('index'))
        
    except Exception as e:
        print(f"Error: {str(e)}")
        flash('An error occurred while processing your request.')
        return redirect(url_for('index'))


@app.route('/artists/<int:artist_id>/edit', methods=['POST'])
def edit_artist_submission(artist_id):
    try:
        # Get the artist by ID
        artist = Artist.query.get_or_404(artist_id)
        form = ArtistForm()

        if form.validate_on_submit():
            # Update artist with form data
            artist.name = form.name.data
            artist.city = form.city.data
            artist.state = form.state.data
            artist.phone = form.phone.data
            artist.genres = form.genres.data
            artist.facebook_link = form.facebook_link.data
            artist.image_link = form.image_link.data
            artist.website = form.website_link.data
            artist.seeking_venue = form.seeking_venue.data
            artist.seeking_description = form.seeking_description.data

            db.session.commit()
            flash(f'Artist {artist.name} was successfully updated!')
            return redirect(url_for('show_artist', artist_id=artist_id))
        else:
            flash('An error occurred. Please check your inputs.')
            return render_template('forms/edit_artist.html', form=form, artist=artist)

    except SQLAlchemyError as e:
        db.session.rollback()
        print(f"Database error occurred: {str(e)}")
        flash(f'An error occurred. Artist {artist_id} could not be updated.')
        return redirect(url_for('show_artist', artist_id=artist_id))
        
    except Exception as e:
        db.session.rollback()
        print(f"Error: {str(e)}")
        flash('An error occurred. Please try again.')
        return redirect(url_for('show_artist', artist_id=artist_id))
    
    finally:
        db.session.close()


@app.route('/venues/<int:venue_id>/edit', methods=['GET'])
def edit_venue(venue_id):
    try:
        # Get the venue by ID
        venue = Venue.query.get_or_404(venue_id)
        
        # Create form instance
        form = VenueForm()
        
        # Populate form with existing venue data
        form.name.data = venue.name
        form.genres.data = venue.genres
        form.address.data = venue.address
        form.city.data = venue.city
        form.state.data = venue.state
        form.phone.data = venue.phone
        form.website_link.data = venue.website
        form.facebook_link.data = venue.facebook_link
        form.seeking_talent.data = venue.seeking_talent
        form.seeking_description.data = venue.seeking_description
        form.image_link.data = venue.image_link

        # Prepare venue data for template
        venue_data = {
            "id": venue.id,
            "name": venue.name,
            "genres": venue.genres,
            "address": venue.address,
            "city": venue.city,
            "state": venue.state,
            "phone": venue.phone,
            "website": venue.website,
            "facebook_link": venue.facebook_link,
            "seeking_talent": venue.seeking_talent,
            "seeking_description": venue.seeking_description,
            "image_link": venue.image_link
        }

        return render_template('forms/edit_venue.html', form=form, venue=venue_data)

    except SQLAlchemyError as e:
        db.session.rollback()
        print(f"Database error occurred: {str(e)}")
        flash('An error occurred while loading the venue data.')
        return redirect(url_for('index'))
        
    except Exception as e:
        print(f"Error: {str(e)}")
        flash('An error occurred while processing your request.')
        return redirect(url_for('index'))
    
    finally:
        db.session.close()


@app.route('/venues/<int:venue_id>/edit', methods=['POST'])
def edit_venue_submission(venue_id):
    error = False
    venue = None
    form = VenueForm()

    try:
        # Get the venue by ID
        venue = Venue.query.get_or_404(venue_id)
        old_name = venue.name

        if form.validate_on_submit():
            try:
                # Update basic information
                venue.name = form.name.data
                venue.city = form.city.data
                venue.state = form.state.data
                venue.address = form.address.data
                venue.phone = form.phone.data
                venue.genres = form.genres.data
                venue.facebook_link = form.facebook_link.data
                venue.image_link = form.image_link.data
                venue.website = form.website_link.data
                venue.seeking_talent = form.seeking_talent.data
                venue.seeking_description = form.seeking_description.data

                db.session.commit()
                flash(f'Venue {old_name} was successfully updated to {venue.name}!')

            except Exception as e:
                error = True
                db.session.rollback()
                print(f"Error updating venue: {str(e)}")
                flash(f'An error occurred. Venue {old_name} could not be updated.')

        else:
            error = True
            for field, errors in form.errors.items():
                for error in errors:
                    flash(f'Error in {field}: {error}')
            return render_template('forms/edit_venue.html', form=form, venue=venue)

    except SQLAlchemyError as e:
        error = True
        db.session.rollback()
        print(f"Database error occurred: {str(e)}")
        flash('A database error occurred. Please try again.')

    except Exception as e:
        error = True
        db.session.rollback()
        print(f"Error: {str(e)}")
        flash('An error occurred. Please try again.')

    finally:
        db.session.close()

    if error:
        return render_template('forms/edit_venue.html', form=form, venue=venue)

    return redirect(url_for('show_venue', venue_id=venue_id))


#  Create Artist
#  ----------------------------------------------------------------

@app.route('/artists/create', methods=['GET'])
def create_artist_form():
  form = ArtistForm()
  return render_template('forms/new_artist.html', form=form)

@app.route('/artists/create', methods=['POST'])
def create_artist_submission():
    error = False
    form = ArtistForm()

    try:
        if form.validate_on_submit():
            # Create new artist object
            new_artist = Artist(
                name=form.name.data.strip(),
                city=form.city.data.strip(),
                state=form.state.data,
                phone=form.phone.data,
                genres=form.genres.data,
                facebook_link=form.facebook_link.data.strip() if form.facebook_link.data else None,
                image_link=form.image_link.data.strip() if form.image_link.data else None,
                website=form.website_link.data.strip() if form.website_link.data else None,
                seeking_venue=form.seeking_venue.data,
                seeking_description=form.seeking_description.data.strip() if form.seeking_description.data else None
            )

            # Add and commit to database
            db.session.add(new_artist)
            db.session.commit()

            # on successful db insert, flash success
            flash('Artist ' + request.form['name'] + ' was successfully listed!')
            
        else:
            error = True
            for field, errors in form.errors.items():
                for error in errors:
                    flash(f'Error in {field}: {error}')

    except SQLAlchemyError as e:
        error = True
        db.session.rollback()
        print(f"Database error occurred: {str(e)}")
        flash('An error occurred. Artist ' + request.form['name'] + ' could not be listed.')

    except Exception as e:
        error = True
        db.session.rollback()
        print(f"Error: {str(e)}")
        flash('An error occurred. Artist ' + request.form['name'] + ' could not be listed.')

    finally:
        db.session.close()

    if error:
        return render_template('forms/new_artist.html', form=form)

    return render_template('pages/home.html')



#  Shows
#  ----------------------------------------------------------------

@app.route('/shows')
def shows():
    try:
        # Query all shows with venue and artist information
        shows_query = db.session.query(Show).join(Artist).join(Venue).all()
        
        data = []
        
        for show in shows_query:
            data.append({
                "venue_id": show.venue_id,
                "venue_name": show.venue.name,
                "artist_id": show.artist_id,
                "artist_name": show.artist.name,
                "artist_image_link": show.artist.image_link,
                "start_time": show.start_time.strftime('%Y-%m-%d %H:%M:%S')
            })

        return render_template('pages/shows.html', shows=data)

    except SQLAlchemyError as e:
        print(f"Database error occurred: {str(e)}")
        flash('An error occurred while loading shows.')
        return render_template('pages/home.html')
        
    except Exception as e:
        print(f"Error: {str(e)}")
        flash('An error occurred while processing your request.')
        return render_template('pages/home.html')


@app.route('/shows/create')
def create_shows():
  # renders form. do not touch.
  form = ShowForm()
  return render_template('forms/new_show.html', form=form)

@app.route('/shows/create', methods=['POST'])
def create_show_submission():
    error = False
    form = ShowForm()

    try:
        if form.validate_on_submit():
            # Get form data
            artist_id = form.artist_id.data
            venue_id = form.venue_id.data
            start_time = form.start_time.data

            # Validate that artist exists
            artist = Artist.query.get(artist_id)
            if not artist:
                flash('Artist does not exist.')
                return render_template('forms/new_show.html', form=form)

            # Validate that venue exists
            venue = Venue.query.get(venue_id)
            if not venue:
                flash('Venue does not exist.')
                return render_template('forms/new_show.html', form=form)

            # Check for scheduling conflicts
            existing_show = Show.query.filter_by(
                venue_id=venue_id,
                start_time=start_time
            ).first()
            
            if existing_show:
                flash('This venue is already booked for that time.')
                return render_template('forms/new_show.html', form=form)

            # Create new show
            new_show = Show(
                artist_id=artist_id,
                venue_id=venue_id,
                start_time=start_time
            )

            db.session.add(new_show)
            db.session.commit()

            # on successful db insert, flash success
            flash('Show was successfully listed!')
            return render_template('pages/home.html')

        else:
            error = True
            for field, errors in form.errors.items():
                for error in errors:
                    flash(f'Error in {field}: {error}')

    except SQLAlchemyError as e:
        error = True
        db.session.rollback()
        print(f"Database error occurred: {str(e)}")
        flash('An error occurred. Show could not be listed.')

    except Exception as e:
        error = True
        db.session.rollback()
        print(f"Error: {str(e)}")
        flash('An error occurred. Show could not be listed.')

    finally:
        db.session.close()

    if error:
        return render_template('forms/new_show.html', form=form)

    return render_template('pages/home.html')


@app.errorhandler(404)
def not_found_error(error):
    return render_template('errors/404.html'), 404

@app.errorhandler(500)
def server_error(error):
    return render_template('errors/500.html'), 500


if not app.debug:
    file_handler = FileHandler('error.log')
    file_handler.setFormatter(
        Formatter('%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]')
    )
    app.logger.setLevel(logging.INFO)
    file_handler.setLevel(logging.INFO)
    app.logger.addHandler(file_handler)
    app.logger.info('errors')

#----------------------------------------------------------------------------#
# Launch.
#----------------------------------------------------------------------------#

# Default port:
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run()

# Or specify port manually:
'''
if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
'''