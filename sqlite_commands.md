# SQLite Database Editing Guide

## Quick Start

To edit your database directly, run:
```bash
sqlite3 infinite_moment.db
```

## Common Commands

### View Data
```sql
-- View all tables
.tables

-- View table structure
.schema user
.schema init
.schema loop
.schema user_init
.schema loop_access
.schema loop_revision

-- View all data in a table
SELECT * FROM user;
SELECT * FROM init;
SELECT * FROM loop;
SELECT * FROM user_init;
SELECT * FROM loop_access;
SELECT * FROM loop_revision;
```

### Edit Users
```sql
-- Update user ID
UPDATE user SET user_id = 'new_username' WHERE id = 1;

-- Add new user
INSERT INTO user (user_id, created_at) VALUES ('newuser', datetime('now'));

-- Delete user
DELETE FROM user WHERE id = 1;
```

### Edit Inits
```sql
-- Update init name
UPDATE init SET name = 'New Project Name' WHERE id = 1;

-- Update init description
UPDATE init SET description = 'New description' WHERE id = 1;

-- Add new init
INSERT INTO init (name, description, created_by, created_at, updated_at) 
VALUES ('New Project', 'Description', 1, datetime('now'), datetime('now'));
```

### Edit Loops
```sql
-- Update loop content
UPDATE loop SET content = 'new loop content' WHERE id = 1;

-- Change loop owner
UPDATE loop SET user_id = 2 WHERE id = 1;

-- Change loop init
UPDATE loop SET init_id = 2 WHERE id = 1;

-- Add new loop
INSERT INTO loop (content, user_id, init_id, created_at, updated_at)
VALUES ('new loop', 1, 1, datetime('now'), datetime('now'));
```

### Edit User-Init Relationships
```sql
-- Add user to init
INSERT INTO user_init (user_id, init_id, joined_at) VALUES (2, 1, datetime('now'));

-- Remove user from init
DELETE FROM user_init WHERE user_id = 2 AND init_id = 1;

-- Change user's init
UPDATE user_init SET init_id = 2 WHERE user_id = 1 AND init_id = 1;
```

### Edit Loop Access
```sql
-- Grant access to user
INSERT INTO loop_access (loop_id, user_id, granted_by, granted_at)
VALUES (1, 2, 1, datetime('now'));

-- Remove access
DELETE FROM loop_access WHERE loop_id = 1 AND user_id = 2;

-- Change who granted access
UPDATE loop_access SET granted_by = 2 WHERE loop_id = 1 AND user_id = 2;
```

### Useful Queries
```sql
-- Find all loops by a user
SELECT * FROM loop WHERE user_id = 1;

-- Find all users in an init
SELECT u.user_id FROM user u 
JOIN user_init ui ON u.id = ui.user_id 
WHERE ui.init_id = 1;

-- Find all loops in an init
SELECT * FROM loop WHERE init_id = 1;

-- Find who has access to a loop
SELECT u.user_id FROM user u
JOIN loop_access la ON u.id = la.user_id
WHERE la.loop_id = 1;
```

### Exit SQLite
```sql
.quit
```

## Using the Python Editor

For a more user-friendly experience, run:
```bash
python edit_database.py
```

This provides a menu-driven interface for editing your database.

## Backup Before Editing

Always backup your database before making changes:
```bash
cp infinite_moment.db infinite_moment_backup.db
``` 