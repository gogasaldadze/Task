
# Widget Simulation Platform


The project is fully containerized and no venv or any local dependecy installation is required. as you will review the structure u see i have different layers ( API, service, database, background taks) because i tried to follow the SOLID principles. 
there are few things i want to emphasize: Regarding palindrome i was doubting which approach i had to use because we had 2 examples presented in instruction ('level' and 'racecar') and both of it are fully palindrome, so either i could use simple approach  e.g.  if word == word[::-1], or i should assume any 3 char in name is considered as palindrome. once again examples got me confused, however i went more with heavy logic, becuase simple palindrome check seemed way too easy for the task.  

another thing i want to mention is related to DB. Usually i love using async DB because of the nature of FastAPI i always consider it components to be async as well whereever its possible, however we have to handle background task (update the status of widget) which directly communicates to our DB and if we deep dive a bit into celery nature, by default it is not async-friendly. Celery workers are synchronous, so for DB operations inside Celery tasks, I used a regular (sync) SQLAlchemy session. This avoids issues with event loops and makes sure background jobs work reliably, even if the main app is async. So, the API uses async DB, but the worker uses sync DB access.



## Quick Start



## How to Run

1. Clone this repo:
   ```terminal
   git clone <your-repo-url>
   cd widget-simu
   ```

2. Start everything:
   ```terminal
   docker-compose up --build
   ```
   This will run:
   - FastAPI (http://localhost:8000)
   - Celery worker
   - PostgreSQL
   - Redis
   - Flower dashboard (http://localhost:5555)

3. Try the API:
   - I suggest using the Swagger docs at [http://localhost:8000/docs](http://localhost:8000/docs). It's simple and you can easily add headers like `X-User-ID` right in the interface. Just use `POST /widgets` to submit a widget and you'll get a `202 Accepted` with the widget ID and status.

4. Track background tasks:
   - For checking background task progress, just open [http://localhost:5555](http://localhost:5555) (the Flower dashboard). It's much easier than using the command line and gives you a live view of what's happening.

## Rate Limiting

-   to check rate limitting you can spam post requests and after 5 request it will return 429 (too Many requets) 
    inresponse. apart of that, you can check /api/v1/widgets/rate-limit/status endpoint for more detailed information based on our RateLimitStatus schema (serializer)


## useful-commands

- Logs: `docker-compose logs api`, `docker-compose logs worker`, etc.
- accessing PostgreSQL db using shell: docker compose exec db psql -U postgres -d widgets_db
    inside shell you can explore db by sql commands such as:    SELECT * FROM widgets; 
    SELECT * FROM widgets WHERE id=1; etc.


---

For design notes and thoughts, see [notes.md](notes.md).



note: For simplicity i keep .env file in the project so you wont need to configure the file.
