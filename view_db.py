import sqlite3
from tabulate import tabulate

def view_database():
    conn = sqlite3.connect('instance/infinite_moment.db')
    cursor = conn.cursor()
    
    print("=== INFINITE MOMENT DATABASE CONTENTS ===\n")
    
    # View Users
    print("📋 USERS TABLE:")
    cursor.execute("SELECT id, user_id, created_at FROM user")
    users = cursor.fetchall()
    if users:
        headers = ["ID", "User ID", "Created At"]
        print(tabulate(users, headers=headers, tablefmt="grid"))
    else:
        print("No users found")
    print()
    
    # View Inits
    print("🌱 INITS TABLE:")
    cursor.execute("""
        SELECT i.id, i.name, i.description, u.user_id, i.created_at, i.updated_at 
        FROM init i 
        JOIN user u ON i.created_by = u.id
    """)
    inits = cursor.fetchall()
    if inits:
        headers = ["ID", "Name", "Description", "Created By", "Created At", "Updated At"]
        print(tabulate(inits, headers=headers, tablefmt="grid"))
    else:
        print("No inits found")
    print()
    
    # View User-Init Relationships
    print("👥 USER-INIT RELATIONSHIPS:")
    cursor.execute("""
        SELECT ui.id, u.user_id, i.name, ui.joined_at 
        FROM user_init ui 
        JOIN user u ON ui.user_id = u.id
        JOIN init i ON ui.init_id = i.id
        ORDER BY ui.init_id, ui.joined_at
    """)
    user_inits = cursor.fetchall()
    if user_inits:
        headers = ["ID", "User ID", "Init Name", "Joined At"]
        print(tabulate(user_inits, headers=headers, tablefmt="grid"))
    else:
        print("No user-init relationships found")
    print()
    
    # View Loops
    print("🔄 LOOPS TABLE:")
    cursor.execute("""
        SELECT l.id, l.content, u.user_id, i.name, l.created_at, l.updated_at 
        FROM loop l 
        JOIN user u ON l.user_id = u.id
        JOIN init i ON l.init_id = i.id
    """)
    loops = cursor.fetchall()
    if loops:
        headers = ["ID", "Content", "Author", "Init", "Created At", "Updated At"]
        print(tabulate(loops, headers=headers, tablefmt="grid"))
    else:
        print("No loops found")
    print()
    
    # View Revisions
    print("📝 REVISIONS TABLE:")
    cursor.execute("""
        SELECT lr.id, lr.loop_id, lr.version, lr.change_description, u.user_id, lr.created_at 
        FROM loop_revision lr 
        JOIN user u ON lr.user_id = u.id
        ORDER BY lr.loop_id, lr.version DESC
    """)
    revisions = cursor.fetchall()
    if revisions:
        headers = ["ID", "Loop ID", "Version", "Change Description", "Author", "Created At"]
        print(tabulate(revisions, headers=headers, tablefmt="grid"))
    else:
        print("No revisions found")
    print()
    
    # View Loop Access
    print("🔐 LOOP ACCESS TABLE:")
    cursor.execute("""
        SELECT la.id, la.loop_id, u1.user_id as user, u2.user_id as granted_by, la.granted_at 
        FROM loop_access la 
        JOIN user u1 ON la.user_id = u1.id
        JOIN user u2 ON la.granted_by = u2.id
        ORDER BY la.granted_at DESC
    """)
    loop_access = cursor.fetchall()
    if loop_access:
        headers = ["ID", "Loop ID", "User", "Granted By", "Granted At"]
        print(tabulate(loop_access, headers=headers, tablefmt="grid"))
    else:
        print("No loop access records found")
    print()
    
    # Summary
    print("📊 SUMMARY:")
    cursor.execute("SELECT COUNT(*) FROM user")
    user_count = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM init")
    init_count = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM user_init")
    user_init_count = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM loop")
    loop_count = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM loop_revision")
    revision_count = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM loop_access")
    loop_access_count = cursor.fetchone()[0]
    print(f"Total Users: {user_count}")
    print(f"Total Inits: {init_count}")
    print(f"Total User-Init Relationships: {user_init_count}")
    print(f"Total Loops: {loop_count}")
    print(f"Total Revisions: {revision_count}")
    print(f"Total Loop Access Records: {loop_access_count}")
    
    conn.close()

if __name__ == "__main__":
    view_database() 