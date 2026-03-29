import sqlite3

connection = sqlite3.connect('database.db')

# 1. Properties Table
connection.execute('''
    CREATE TABLE IF NOT EXISTS properties (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        description TEXT NOT NULL,
        location TEXT NOT NULL,
        price_per_night INTEGER NOT NULL,
        image_url TEXT NOT NULL
    );
''')

# 2. Bookings Table (with billing)
connection.execute('''
    CREATE TABLE IF NOT EXISTS bookings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        property_id INTEGER NOT NULL,
        guest_name TEXT NOT NULL,
        check_in_date TEXT NOT NULL,
        check_out_date TEXT NOT NULL,
        total_price REAL NOT NULL,
        FOREIGN KEY (property_id) REFERENCES properties (id)
    );
''')

# 3. NEW: Inquiries Table for Contact Form
connection.execute('''
    CREATE TABLE IF NOT EXISTS inquiries (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        first_name TEXT NOT NULL,
        last_name TEXT NOT NULL,
        email TEXT NOT NULL,
        subject TEXT NOT NULL,
        message TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
''')

# Insert Sample Properties (if they don't exist)
cur = connection.cursor()
cur.execute("INSERT INTO properties (title, description, location, price_per_night, image_url) VALUES (?, ?, ?, ?, ?)",
            ('Oceanview Villa', 'A beautiful 3-bedroom villa right on the beach with stunning sunset views. Includes a private pool and direct beach access.', 'Malibu, CA', 450, 'https://images.unsplash.com/photo-1499793983690-e29da59ef1c2?ixlib=rb-4.0.3&auto=format&fit=crop&w=800&q=80'))
cur.execute("INSERT INTO properties (title, description, location, price_per_night, image_url) VALUES (?, ?, ?, ?, ?)",
            ('Mountain Retreat', 'Cozy modern cabin perfect for a weekend getaway. Features a hot tub, fireplace, and is just minutes away from the ski slopes.', 'Aspen, CO', 250, 'https://images.unsplash.com/photo-1518780664697-55e3ad937233?ixlib=rb-4.0.3&auto=format&fit=crop&w=800&q=80'))

connection.commit()
connection.close()
print("Master database updated with Inquiries table!")