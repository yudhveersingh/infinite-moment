import sqlite3
from datetime import datetime

def show_menu():
    print("\n=== DATABASE EDITOR ===")
    print("1. View all tables")
    print("2. Edit User data")
    print("3. Edit Init data")
    print("4. Edit Loop data")
    print("5. Edit User-Init relationships")
    print("6. Edit Loop Access")
    print("7. Delete records")
    print("8. Exit")
    return input("Choose an option (1-8): ")

def view_all_tables():
    conn = sqlite3.connect('infinite_moment.db')
    cursor = conn.cursor()
    
    print("\n=== ALL TABLES ===")
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = cursor.fetchall()
    
    for table in tables:
        table_name = table[0]
        print(f"\n📋 {table_name.upper()} TABLE:")
        cursor.execute(f"SELECT * FROM {table_name}")
        rows = cursor.fetchall()
        
        if rows:
            # Get column names
            cursor.execute(f"PRAGMA table_info({table_name})")
            columns = [col[1] for col in cursor.fetchall()]
            print(f"Columns: {', '.join(columns)}")
            
            for i, row in enumerate(rows[:5]):  # Show first 5 rows
                print(f"  Row {i+1}: {row}")
            if len(rows) > 5:
                print(f"  ... and {len(rows)-5} more rows")
        else:
            print("  No data")
    
    conn.close()

def edit_users():
    conn = sqlite3.connect('infinite_moment.db')
    cursor = conn.cursor()
    
    print("\n=== EDIT USERS ===")
    cursor.execute("SELECT id, user_id, created_at FROM user")
    users = cursor.fetchall()
    
    for user in users:
        print(f"ID: {user[0]}, User ID: {user[1]}, Created: {user[2]}")
    
    user_id = input("\nEnter user ID to edit (or 'new' to create): ")
    
    if user_id.lower() == 'new':
        new_user_id = input("Enter new user ID: ")
        cursor.execute("INSERT INTO user (user_id, created_at) VALUES (?, ?)", 
                      (new_user_id, datetime.utcnow()))
        print("✅ User created successfully!")
    else:
        try:
            user_id = int(user_id)
            new_user_id = input("Enter new user ID (or press Enter to skip): ")
            if new_user_id:
                cursor.execute("UPDATE user SET user_id = ? WHERE id = ?", (new_user_id, user_id))
                print("✅ User updated successfully!")
        except ValueError:
            print("❌ Invalid user ID")
    
    conn.commit()
    conn.close()

def edit_inits():
    conn = sqlite3.connect('infinite_moment.db')
    cursor = conn.cursor()
    
    print("\n=== EDIT INITS ===")
    cursor.execute("SELECT id, name, description, created_by FROM init")
    inits = cursor.fetchall()
    
    for init in inits:
        print(f"ID: {init[0]}, Name: {init[1]}, Description: {init[2]}, Created by: {init[3]}")
    
    init_id = input("\nEnter init ID to edit (or 'new' to create): ")
    
    if init_id.lower() == 'new':
        name = input("Enter init name: ")
        description = input("Enter description: ")
        created_by = input("Enter creator user ID: ")
        cursor.execute("INSERT INTO init (name, description, created_by, created_at, updated_at) VALUES (?, ?, ?, ?, ?)", 
                      (name, description, created_by, datetime.utcnow(), datetime.utcnow()))
        print("✅ Init created successfully!")
    else:
        try:
            init_id = int(init_id)
            name = input("Enter new name (or press Enter to skip): ")
            description = input("Enter new description (or press Enter to skip): ")
            
            if name or description:
                updates = []
                values = []
                if name:
                    updates.append("name = ?")
                    values.append(name)
                if description:
                    updates.append("description = ?")
                    values.append(description)
                
                values.append(datetime.utcnow())  # updated_at
                values.append(init_id)
                
                query = f"UPDATE init SET {', '.join(updates)}, updated_at = ? WHERE id = ?"
                cursor.execute(query, values)
                print("✅ Init updated successfully!")
        except ValueError:
            print("❌ Invalid init ID")
    
    conn.commit()
    conn.close()

def edit_loops():
    conn = sqlite3.connect('infinite_moment.db')
    cursor = conn.cursor()
    
    print("\n=== EDIT LOOPS ===")
    cursor.execute("SELECT id, content, user_id, init_id FROM loop")
    loops = cursor.fetchall()
    
    for loop in loops:
        print(f"ID: {loop[0]}, Content: {loop[1][:50]}..., User: {loop[2]}, Init: {loop[3]}")
    
    loop_id = input("\nEnter loop ID to edit (or 'new' to create): ")
    
    if loop_id.lower() == 'new':
        content = input("Enter loop content: ")
        user_id = input("Enter user ID: ")
        init_id = input("Enter init ID: ")
        cursor.execute("INSERT INTO loop (content, user_id, init_id, created_at, updated_at) VALUES (?, ?, ?, ?, ?)", 
                      (content, user_id, init_id, datetime.utcnow(), datetime.utcnow()))
        print("✅ Loop created successfully!")
    else:
        try:
            loop_id = int(loop_id)
            content = input("Enter new content (or press Enter to skip): ")
            user_id = input("Enter new user ID (or press Enter to skip): ")
            init_id = input("Enter new init ID (or press Enter to skip): ")
            
            if content or user_id or init_id:
                updates = []
                values = []
                if content:
                    updates.append("content = ?")
                    values.append(content)
                if user_id:
                    updates.append("user_id = ?")
                    values.append(user_id)
                if init_id:
                    updates.append("init_id = ?")
                    values.append(init_id)
                
                values.append(datetime.utcnow())  # updated_at
                values.append(loop_id)
                
                query = f"UPDATE loop SET {', '.join(updates)}, updated_at = ? WHERE id = ?"
                cursor.execute(query, values)
                print("✅ Loop updated successfully!")
        except ValueError:
            print("❌ Invalid loop ID")
    
    conn.commit()
    conn.close()

def edit_user_init_relationships():
    conn = sqlite3.connect('infinite_moment.db')
    cursor = conn.cursor()
    
    print("\n=== EDIT USER-INIT RELATIONSHIPS ===")
    cursor.execute("SELECT id, user_id, init_id, joined_at FROM user_init")
    relationships = cursor.fetchall()
    
    for rel in relationships:
        print(f"ID: {rel[0]}, User: {rel[1]}, Init: {rel[2]}, Joined: {rel[3]}")
    
    rel_id = input("\nEnter relationship ID to edit (or 'new' to create): ")
    
    if rel_id.lower() == 'new':
        user_id = input("Enter user ID: ")
        init_id = input("Enter init ID: ")
        cursor.execute("INSERT INTO user_init (user_id, init_id, joined_at) VALUES (?, ?, ?)", 
                      (user_id, init_id, datetime.utcnow()))
        print("✅ Relationship created successfully!")
    else:
        try:
            rel_id = int(rel_id)
            user_id = input("Enter new user ID (or press Enter to skip): ")
            init_id = input("Enter new init ID (or press Enter to skip): ")
            
            if user_id or init_id:
                updates = []
                values = []
                if user_id:
                    updates.append("user_id = ?")
                    values.append(user_id)
                if init_id:
                    updates.append("init_id = ?")
                    values.append(init_id)
                
                values.append(rel_id)
                
                query = f"UPDATE user_init SET {', '.join(updates)} WHERE id = ?"
                cursor.execute(query, values)
                print("✅ Relationship updated successfully!")
        except ValueError:
            print("❌ Invalid relationship ID")
    
    conn.commit()
    conn.close()

def edit_loop_access():
    conn = sqlite3.connect('infinite_moment.db')
    cursor = conn.cursor()
    
    print("\n=== EDIT LOOP ACCESS ===")
    cursor.execute("SELECT id, loop_id, user_id, granted_by, granted_at FROM loop_access")
    access_records = cursor.fetchall()
    
    if not access_records:
        print("No loop access records found.")
    else:
        for record in access_records:
            print(f"ID: {record[0]}, Loop: {record[1]}, User: {record[2]}, Granted by: {record[3]}, Granted: {record[4]}")
    
    record_id = input("\nEnter record ID to edit (or 'new' to create): ")
    
    if record_id.lower() == 'new':
        loop_id = input("Enter loop ID: ")
        user_id = input("Enter user ID: ")
        granted_by = input("Enter granted by user ID: ")
        cursor.execute("INSERT INTO loop_access (loop_id, user_id, granted_by, granted_at) VALUES (?, ?, ?, ?)", 
                      (loop_id, user_id, granted_by, datetime.utcnow()))
        print("✅ Loop access record created successfully!")
    else:
        try:
            record_id = int(record_id)
            loop_id = input("Enter new loop ID (or press Enter to skip): ")
            user_id = input("Enter new user ID (or press Enter to skip): ")
            granted_by = input("Enter new granted by user ID (or press Enter to skip): ")
            
            if loop_id or user_id or granted_by:
                updates = []
                values = []
                if loop_id:
                    updates.append("loop_id = ?")
                    values.append(loop_id)
                if user_id:
                    updates.append("user_id = ?")
                    values.append(user_id)
                if granted_by:
                    updates.append("granted_by = ?")
                    values.append(granted_by)
                
                values.append(record_id)
                
                query = f"UPDATE loop_access SET {', '.join(updates)} WHERE id = ?"
                cursor.execute(query, values)
                print("✅ Loop access record updated successfully!")
        except ValueError:
            print("❌ Invalid record ID")
    
    conn.commit()
    conn.close()

def delete_records():
    conn = sqlite3.connect('infinite_moment.db')
    cursor = conn.cursor()
    
    print("\n=== DELETE RECORDS ===")
    print("⚠️  WARNING: This will permanently delete data!")
    
    table = input("Enter table name (user/init/loop/user_init/loop_access/loop_revision): ")
    record_id = input("Enter record ID to delete: ")
    
    try:
        record_id = int(record_id)
        cursor.execute(f"DELETE FROM {table} WHERE id = ?", (record_id,))
        if cursor.rowcount > 0:
            print(f"✅ Deleted {cursor.rowcount} record(s) from {table}")
        else:
            print(f"❌ No record found with ID {record_id} in {table}")
    except ValueError:
        print("❌ Invalid record ID")
    except Exception as e:
        print(f"❌ Error: {e}")
    
    conn.commit()
    conn.close()

def main():
    while True:
        choice = show_menu()
        
        if choice == '1':
            view_all_tables()
        elif choice == '2':
            edit_users()
        elif choice == '3':
            edit_inits()
        elif choice == '4':
            edit_loops()
        elif choice == '5':
            edit_user_init_relationships()
        elif choice == '6':
            edit_loop_access()
        elif choice == '7':
            delete_records()
        elif choice == '8':
            print("Goodbye!")
            break
        else:
            print("❌ Invalid choice. Please try again.")

if __name__ == "__main__":
    main() 