1.
Question - What potential race conditions or data inconsistency issues could arise
            between the API and the Celery worker updating the same database record?
            How did your design mitigate them?


Answer - The main risks were race conditions and inconsisstent state.
        since the widget is created by the API and later updated by a celery worker, 
        there is a risk that multiple workers (due to retries or duplicate tasks) could update the same record, 
        or that a late update could overwrite a newer status. 
        this could result in incorrect final states, such as a widget moving from success back to failed.
        To mitigate this, I used a single-writer rule: the API only creates the widget with pending staus, 
        and only the worker is allowed to change the status afterward. 
        To handle retries or dupplicate tasks, the worker updates the record only if the status is still pending,
        making the update idempotent and preventing late or duplicate executions from changing a final result


2.
Question - The current API design returns a 202 and forces the client to poll for status.
            How would you redesign the system to provide real-time status updates to
            the user without polling? Describe the technologies you would use (e.g.,
            WebSockets, Server-Sent Events) and the new architecture


Answer - Right now, after the API returns 202, the only way for the client to know when the widget is finished is to keep calling the endpoint that returns the widget status and check if it has changed.
        This works, but it creates extra requests and unnecessary load.
        To improve this, i'd redesign the flow so the server pushes status updates to the client instead of the client polling.
        I'd keep the existing routes and add a new one specifically for real-time updates, using Server-Sent Events. After creating a widget, 
        the client would open this events endpoint and wait for updates. When the Celery worker finishes processing and updates the widget status in the database, 
        the API would stream that update to the client immediately, so the UI updates without polling.
        WebSockets could also be used, but the're not really needed here since there's no two-way communication. 
        Server-Sent Events are simpler and fit this use case better. For testing, i used a small React frontend to validate the real-time behavior 
        and it worked well and if you request i can send the version with react frontnd.


3.
Question -  Explain your strategy for handling a "poison pill" message in the Celery
            queue — a task that repeatedly fails and gets re-queued, blocking other
            tasks.


Answer - First thing I'd do is to make the task idempodent and add good logging and alerts, because you should always assume something will break eventualy and you want to notice it fast.
        For poison pill tasks, I wouldnt treat all failures the same. If it s a temporary issue like a network or database glitch, 
        i'd configure max_retries with exponential backoff and let celery handle the retry logic.
        But if its something obviously broken that will never succeed, meaning like bad input or missing data,
        i'd fail it early using reject with requeue=False so it doesn't keep cycling back into the queue.
        I'd move those permanently failed tasks to a dead letter queue where we can inspect them later without blocking other workers.
        And I'd set up monitoring on things like retry counts and queue depth so we catch patterns early. If a specific task type keep failing, 
        thats a signal something's fundamentally broken and needs an atenttion.
        The key is isolating the problem, but timing matters. It always matters at what stage you isolate it, so categorizing the issue correctly is fundamental.