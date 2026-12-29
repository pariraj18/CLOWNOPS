import json
from typing import List

from sqlalchemy.orm import Session

from app.models import Mission

DEFAULT_MISSIONS = [
    # MODE 1: SAVE THE LAUNCH
    {
        'mode': 'save_the_launch',
        'title': 'Operation: Friday 5PM Deploy',
        'prompt_text': (
            'Checkout latency spiked to 14 seconds right before the CEO keynote! '
            'Combine your squad clues and pick the exact root cause fix.'
        ),
        'clues': [
            'Clue A: Redis cache hit rate dropped to 0% after someone changed the key prefix.',
            'Clue B: Database CPU is at 99% running unindexed SELECT * FROM orders.',
            'Clue C: The staging feature flag `enable_v2_checkout` is still TRUE in prod.',
            'Clue D: Disabling `enable_v2_checkout` immediately restores cached checkout queries.',
        ],
        'options': [
            'Restart the office Wi-Fi router',
            'Disable feature flag enable_v2_checkout',
            'Delete the orders table to save CPU',
            'Blame the frontend CSS animation',
        ],
        'correct_answer': 'Disable feature flag enable_v2_checkout',
    },
    {
        'mode': 'save_the_launch',
        'title': 'Operation: Missing Env Var',
        'prompt_text': (
            'The mobile app shows "401 Unauthorized" for every VIP customer during launch. '
            'Piece together your team clues to save the demo.'
        ),
        'clues': [
            'Clue A: Auth tokens signed after 09:00 fail verification on API pod #3.',
            'Clue B: Pod #1 and Pod #2 verify tokens cleanly using the new JWT_SECRET.',
            'Clue C: Pod #3 was manually restarted with a stale `.env` config.',
            'Clue D: Syncing JWT_SECRET on Pod #3 and rolling the pod fixes all 401 errors.',
        ],
        'options': [
            'Sync JWT_SECRET on Pod #3 and roll the pod',
            'Disable authentication for launch week',
            'Ask users to clear their browser bookmarks',
            'Hardcode admin password in index.html',
        ],
        'correct_answer': 'Sync JWT_SECRET on Pod #3 and roll the pod',
    },
    # MODE 2: WHO DID IT?
    {
        'mode': 'who_did_it',
        'title': 'The Dropped Production Table',
        'prompt_text': (
            'Someone ran `DROP TABLE invoices;` thinking they were in staging. '
            'Interrogate the room and vote out the Chaos Agent!'
        ),
        'clues': [
            'Alibi Note: You saw someone drinking triple espresso near the prod terminal.',
            'Alibi Note: A commit message reading "yolo fix" appeared 3 minutes before the outage.',
            'Alibi Note: Slack status changed to "In a meeting (do not ping)" right as alerts fired.',
            'Alibi Note: Someone asked ChatGPT how to undo a DROP TABLE without backups.',
        ],
        'options': [],
        'correct_answer': None,
    },
    {
        'mode': 'who_did_it',
        'title': 'The Reply-All Catastrophe',
        'prompt_text': (
            'An unfiltered meme draft about the quarterly roadmap was emailed to 12,000 clients. '
            'Find who clicked Send All!'
        ),
        'clues': [
            'Alibi Note: A browser tab titled "Drafts - DO NOT SEND" was open on someone’s laptop.',
            'Alibi Note: Someone panicked and tried to recall the email using Outlook 4 times.',
            'Alibi Note: The sender IP matches the breakroom espresso bar.',
            'Alibi Note: Someone muttering "nobody reads newsletters anyway" left the desk fast.',
        ],
        'options': [],
        'correct_answer': None,
    },
    # MODE 3: MEME MAYHEM
    {
        'mode': 'meme_mayhem',
        'title': 'Friday 5:58 PM Slack Ping',
        'prompt_text': 'Manager: "Hey, got 2 mins for a quick thing?" — Drop your funniest caption.',
        'clues': [],
        'options': [],
        'correct_answer': None,
    },
    {
        'mode': 'meme_mayhem',
        'title': 'Works On My Machine',
        'prompt_text': 'When QA finds 19 critical bugs in a feature you called "minor refactor". Caption this!',
        'clues': [],
        'options': [],
        'correct_answer': None,
    },
    # MODE 4: CHAOS WHEEL
    {
        'mode': 'chaos_wheel',
        'title': 'Emoji Job Description',
        'prompt_text': 'Describe your daily job using ONLY emojis (zero words allowed!).',
        'clues': [],
        'options': [],
        'correct_answer': None,
    },
    {
        'mode': 'chaos_wheel',
        'title': 'Meeting Excuse Roulette',
        'prompt_text': 'Give the most unhinged yet believable excuse for missing a 9:00 AM standup.',
        'clues': [],
        'options': [],
        'correct_answer': None,
    },
    {
        'mode': 'chaos_wheel',
        'title': 'No-Jargon Bug Report',
        'prompt_text': 'Explain a memory leak or infinite loop without using ANY technical words.',
        'clues': [],
        'options': [],
        'correct_answer': None,
    },
]


def seed_missions_if_empty(db: Session) -> None:
    existing_count = db.query(Mission).count()
    if existing_count > 0:
        return

    rows: List[Mission] = []
    for item in DEFAULT_MISSIONS:
        rows.append(
            Mission(
                mode=item['mode'],
                title=item['title'],
                prompt_text=item['prompt_text'],
                clues_json=json.dumps(item['clues']),
                options_json=json.dumps(item['options']),
                correct_answer=item['correct_answer'],
            )
        )
    db.add_all(rows)
    db.commit()
