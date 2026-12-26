# Student Grade Calculator

## What the application does
A Flask web app. You enter a student's name and Maths, English and Science scores (0 to 100). It calculates the total, average and grade, and saves the result in a database.

## How to build and run it
```
docker build -t student-grade-calculator .
docker run -p 5000:5000 student-grade-calculator
```
Open http://localhost:5000. Run this way, the app uses SQLite inside the container.

## How to start it with Docker Compose
```
docker compose up -d --build
docker compose ps
docker compose down
```

## How the Docker volume works
PostgreSQL stores its files in the named volume `grade-data`, mounted at `/var/lib/postgresql/data`. The volume is kept when the containers are removed, so saved results remain. `docker compose down -v` deletes it.

## How the containers communicate
The `web` and `db` services share the network `grade-network`. The web app reaches the database by its service name, `db`, on port 5432. Only the web app's port 5000 is published to the computer.

## Docker Hub
https://hub.docker.com/r/rhexxy1485/student-grade-calculator
