CREATE DATABASE sample;
GRANT ALL PRIVILEGES ON DATABASE sample TO airflow;


-- Emulate CRM data
\c sample;

CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(100) NOT NULL UNIQUE
); 

CREATE TABLE IF NOT EXISTS sensors (
    id SERIAL PRIMARY KEY,
    user_id INTEGER
);

CREATE TABLE IF NOT EXISTS telemetry (
    id SERIAL PRIMARY KEY,
    sensor_id INTEGER,
    val INTEGER
);

-- add data
INSERT INTO users (id, username) VALUES
  (1, 'user1'),
  (2, 'user2')
ON CONFLICT (username) DO NOTHING;

INSERT INTO sensors (id, user_id) VALUES
  (1, 1),
  (2, 2)
ON CONFLICT (id) DO NOTHING;

INSERT INTO telemetry (id, sensor_id, val) VALUES
  (1, 1, 2),
  (2, 2, 1),
  (3, 3, 7),
  (4, 4, 4),
  (5, 1, 9),
  (6, 2, 4),
  (7, 3, 8),
  (8, 4, 1)
ON CONFLICT (id) DO NOTHING;

