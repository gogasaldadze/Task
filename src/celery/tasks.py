import random
import time
from datetime import datetime

from sqlmodel import select

from src.celery.app import celery_app
from src.db.main_sync import SessionLocalSync
from src.db.models import Widget
from src.widget.service import simulate_widget


@celery_app.task(name="process_widget")
def process_widget(widget_id: int) -> None:
    time.sleep(random.randint(5, 15))

    with SessionLocalSync() as session:
        result = session.execute(select(Widget).where(Widget.id == widget_id))
        widget = result.scalar_one_or_none()

        if not widget or widget.status != "pending":
            return

        widget.status = "processing"
        widget.updated_at = datetime.utcnow()
        session.add(widget)
        session.commit()

        result = simulate_widget(
            name=widget.name,
            complexity_score=widget.complexity_score,
        )

        widget.status = result.status
        widget.updated_at = datetime.utcnow()
        session.add(widget)
        session.commit()
