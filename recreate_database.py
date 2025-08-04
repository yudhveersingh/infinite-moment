import sqlite3
from datetime import datetime
from werkzeug.security import generate_password_hash

def recreate_database():
    print("=== Recreating Database with Sample Data ===")
    
    # Connect to database
    conn = sqlite3.connect('infinite_moment.db')
    cursor = conn.cursor()
    
    # Drop existing tables
    cursor.execute("DROP TABLE IF EXISTS loop_access")
    cursor.execute("DROP TABLE IF EXISTS loop_revision")
    cursor.execute("DROP TABLE IF EXISTS loop")
    cursor.execute("DROP TABLE IF EXISTS user_init")
    cursor.execute("DROP TABLE IF EXISTS init")
    cursor.execute("DROP TABLE IF EXISTS user")
    
    # Create tables
    print("Creating tables...")
    
    # User table
    cursor.execute('''
        CREATE TABLE user (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id VARCHAR(80) UNIQUE NOT NULL,
            password_hash VARCHAR(120) NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Init table
    cursor.execute('''
        CREATE TABLE init (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name VARCHAR(100) NOT NULL,
            description TEXT,
            created_by INTEGER NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (created_by) REFERENCES user (id)
        )
    ''')
    
    # User-Init relationship table
    cursor.execute('''
        CREATE TABLE user_init (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            init_id INTEGER NOT NULL,
            joined_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES user (id),
            FOREIGN KEY (init_id) REFERENCES init (id)
        )
    ''')
    
    # Loop table
    cursor.execute('''
        CREATE TABLE loop (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            content TEXT NOT NULL,
            user_id INTEGER NOT NULL,
            init_id INTEGER NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES user (id),
            FOREIGN KEY (init_id) REFERENCES init (id)
        )
    ''')
    
    # Loop revision table
    cursor.execute('''
        CREATE TABLE loop_revision (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            loop_id INTEGER NOT NULL,
            content TEXT NOT NULL,
            user_id INTEGER NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            version INTEGER NOT NULL,
            change_description VARCHAR(200),
            FOREIGN KEY (loop_id) REFERENCES loop (id),
            FOREIGN KEY (user_id) REFERENCES user (id)
        )
    ''')
    
    # Loop access table
    cursor.execute('''
        CREATE TABLE loop_access (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            loop_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            granted_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            granted_by INTEGER NOT NULL,
            FOREIGN KEY (loop_id) REFERENCES loop (id),
            FOREIGN KEY (user_id) REFERENCES user (id),
            FOREIGN KEY (granted_by) REFERENCES user (id)
        )
    ''')
    
    # Insert sample data
    print("Inserting sample data...")
    
    # Create users
    cursor.execute("INSERT INTO user (user_id, password_hash, created_at) VALUES (?, ?, ?)",
                  ('loopwriter', generate_password_hash('1'), datetime.utcnow()))
    cursor.execute("INSERT INTO user (user_id, password_hash, created_at) VALUES (?, ?, ?)",
                  ('ghost', generate_password_hash('1'), datetime.utcnow()))
    
    # Create inits
    cursor.execute("INSERT INTO init (name, description, created_by, created_at, updated_at) VALUES (?, ?, ?, ?, ?)",
                  ('seed', 'Initial seed project for testing and development', 1, datetime.utcnow(), datetime.utcnow()))
    cursor.execute("INSERT INTO init (name, description, created_by, created_at, updated_at) VALUES (?, ?, ?, ?, ?)",
                  ('test-project', 'A test project for collaboration', 1, datetime.utcnow(), datetime.utcnow()))
    
    # Create user-init relationships
    cursor.execute("INSERT INTO user_init (user_id, init_id, joined_at) VALUES (?, ?, ?)",
                  (1, 1, datetime.utcnow()))
    cursor.execute("INSERT INTO user_init (user_id, init_id, joined_at) VALUES (?, ?, ?)",
                  (2, 1, datetime.utcnow()))
    cursor.execute("INSERT INTO user_init (user_id, init_id, joined_at) VALUES (?, ?, ?)",
                  (1, 2, datetime.utcnow()))
    
    # Create loops
    cursor.execute("INSERT INTO loop (content, user_id, init_id, created_at, updated_at) VALUES (?, ?, ?, ?, ?)",
                  ('while(true) { console.log("Hello World!"); }', 1, 1, datetime.utcnow(), datetime.utcnow()))
    cursor.execute("INSERT INTO loop (content, user_id, init_id, created_at, updated_at) VALUES (?, ?, ?, ?, ?)",
                  ('for(let i=0; i<10; i++) { console.log(i); }', 2, 1, datetime.utcnow(), datetime.utcnow()))
    cursor.execute("INSERT INTO loop (content, user_id, init_id, created_at, updated_at) VALUES (?, ?, ?, ?, ?)",
                  ('while(true) { console.log("Test project loop"); }', 1, 2, datetime.utcnow(), datetime.utcnow()))
    
    # Create loop revisions
    cursor.execute("INSERT INTO loop_revision (loop_id, content, user_id, version, change_description, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                  (1, 'while(true) { console.log("Hello World!"); }', 1, 1, 'Initial version', datetime.utcnow()))
    cursor.execute("INSERT INTO loop_revision (loop_id, content, user_id, version, change_description, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                  (2, 'for(let i=0; i<10; i++) { console.log(i); }', 2, 1, 'Initial version', datetime.utcnow()))
    cursor.execute("INSERT INTO loop_revision (loop_id, content, user_id, version, change_description, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                  (3, 'while(true) { console.log("Test project loop"); }', 1, 1, 'Initial version', datetime.utcnow()))
    
    # Create loop access (grant ghost access to loop 1)
    cursor.execute("INSERT INTO loop_access (loop_id, user_id, granted_by, granted_at) VALUES (?, ?, ?, ?)",
                  (1, 2, 1, datetime.utcnow()))
    
    conn.commit()
    conn.close()
    
    print("✅ Database recreated successfully!")
    print("\nSample data created:")
    print("- Users: loopwriter, ghost (password: 1)")
    print("- Inits: seed, test-project")
    print("- Loops: 3 sample loops")
    print("- Loop access: ghost can edit loop 1")

if __name__ == "__main__":
    recreate_database() 