from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'my_super_secret_key_change_this_later'

ADMIN_USERNAME = 'admin'
ADMIN_PASSWORD = 'password123'

def get_db_connection():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/')
def index():
    conn = get_db_connection()
    search_query = request.args.get('search')
    if search_query:
        properties = conn.execute('SELECT * FROM properties WHERE location LIKE ?', ('%' + search_query + '%',)).fetchall()
    else:
        properties = conn.execute('SELECT * FROM properties ORDER BY id DESC').fetchall()
    conn.close()
    return render_template('index.html', properties=properties, search_query=search_query)

@app.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        first_name = request.form['first_name']
        last_name = request.form['last_name']
        email = request.form['email']
        subject = request.form['subject']
        message = request.form['message']
        
        conn = get_db_connection()
        conn.execute('INSERT INTO inquiries (first_name, last_name, email, subject, message) VALUES (?, ?, ?, ?, ?)',
                     (first_name, last_name, email, subject, message))
        conn.commit()
        conn.close()
        
        flash('Thank you for your inquiry. Our concierge team will reach out shortly.')
        return redirect(url_for('contact'))
    return render_template('contact.html')

@app.route('/add', methods=('GET', 'POST'))
def add_property():
    if request.method == 'POST':
        title = request.form['title']
        description = request.form['description']
        location = request.form['location']
        price = request.form['price']
        image_url = request.form['image_url']
        conn = get_db_connection()
        conn.execute('INSERT INTO properties (title, description, location, price_per_night, image_url) VALUES (?, ?, ?, ?, ?)',
                     (title, description, location, price, image_url))
        conn.commit()
        conn.close()
        return redirect(url_for('index'))
    return render_template('add.html')

@app.route('/property/<int:id>', methods=('GET', 'POST'))
def property_detail(id):
    conn = get_db_connection()
    prop = conn.execute('SELECT * FROM properties WHERE id = ?', (id,)).fetchone()
    existing_bookings = conn.execute('SELECT check_in_date, check_out_date FROM bookings WHERE property_id = ? ORDER BY check_in_date ASC', (id,)).fetchall()
    
    if request.method == 'POST':
        guest_name = request.form['guest_name']
        check_in = request.form['check_in']
        check_out = request.form['check_out']
        
        if check_in >= check_out:
            flash('Check-out date must be after the Check-in date.')
            return redirect(url_for('property_detail', id=id))

        overlap = False
        for b in existing_bookings:
            if check_in < b['check_out_date'] and check_out > b['check_in_date']:
                overlap = True
                break
                
        if overlap:
            flash('Sorry, this property is already booked for those dates.')
            return redirect(url_for('property_detail', id=id))
        else:
            date_format = "%Y-%m-%d"
            a = datetime.strptime(check_in, date_format)
            b = datetime.strptime(check_out, date_format)
            nights = (b - a).days
            base_total = nights * prop['price_per_night']
            gst_amount = base_total * 0.18 
            final_total = base_total + gst_amount

            conn.execute('INSERT INTO bookings (property_id, guest_name, check_in_date, check_out_date, total_price) VALUES (?, ?, ?, ?, ?)',
                         (id, guest_name, check_in, check_out, final_total))
            conn.commit()
            flash('Success! Your booking has been confirmed.')
            return redirect(url_for('index'))

    conn.close()
    return render_template('property.html', prop=prop, existing_bookings=existing_bookings)

@app.route('/login', methods=('GET', 'POST'))
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session['logged_in'] = True
            return redirect(url_for('admin_dashboard'))
        else:
            flash('Invalid username or password.')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('logged_in', None)
    return redirect(url_for('index'))

@app.route('/admin')
def admin_dashboard():
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    conn = get_db_connection()
    
    query_bookings = '''
        SELECT bookings.id, bookings.guest_name, bookings.check_in_date, 
               bookings.check_out_date, bookings.total_price, properties.title 
        FROM bookings JOIN properties ON bookings.property_id = properties.id
        ORDER BY bookings.check_in_date ASC
    '''
    bookings = conn.execute(query_bookings).fetchall()
    properties = conn.execute('SELECT * FROM properties ORDER BY id DESC').fetchall()
    inquiries = conn.execute('SELECT * FROM inquiries ORDER BY id DESC').fetchall()
    
    conn.close()
    return render_template('admin.html', bookings=bookings, properties=properties, inquiries=inquiries)

@app.route('/delete_booking/<int:id>', methods=['POST'])
def delete_booking(id):
    if not session.get('logged_in'): return redirect(url_for('login'))
    conn = get_db_connection()
    conn.execute('DELETE FROM bookings WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    flash('Booking successfully cancelled.')
    return redirect(url_for('admin_dashboard'))

@app.route('/delete_property/<int:id>', methods=['POST'])
def delete_property(id):
    if not session.get('logged_in'): return redirect(url_for('login'))
    conn = get_db_connection()
    conn.execute('DELETE FROM bookings WHERE property_id = ?', (id,))
    conn.execute('DELETE FROM properties WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    flash('Partnership ended. Property and bookings removed.')
    return redirect(url_for('admin_dashboard'))

@app.route('/delete_inquiry/<int:id>', methods=['POST'])
def delete_inquiry(id):
    if not session.get('logged_in'): return redirect(url_for('login'))
    conn = get_db_connection()
    conn.execute('DELETE FROM inquiries WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    flash('Inquiry moved to archive (deleted).')
    return redirect(url_for('admin_dashboard'))

if __name__ == '__main__':
    app.run(debug=True)