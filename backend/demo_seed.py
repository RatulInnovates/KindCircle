"""Local demo only: fills a SQLite database with sample people and posts. Not part of the app.

Run from backend/ with DATABASE_URL=sqlite:///demo.db and JWT_SECRET (32+ characters) set.
Every account gets the password "demo1234".
"""

from sqlalchemy.orm import Session

from app.db import engine
from app.models import Base, Profile, Role, User
from app.modules.social.models import Comment, Post, Report, Vote
from app.security import hash_password

Base.metadata.create_all(engine)
password = hash_password("demo1234")

with Session(engine) as db:
    roles = {n: Role(name=n) for n in ("user", "requester", "donor", "moderator", "admin")}
    db.add_all(roles.values())
    people = {}
    for email, name, extra, group, district in [
        ("admin@kindcircle.test", "Admin", ["admin"], None, None),
        ("moderator@kindcircle.test", "Moderator", ["moderator"], None, None),
        ("ayesha@kindcircle.test", "Ayesha Rahman", ["donor"], "O+", "Dhaka"),
        ("rahim@kindcircle.test", "Rahim Uddin", ["requester"], "B+", "Sylhet"),
        ("nusrat@kindcircle.test", "Nusrat Jahan", ["donor"], "A-", "Chattogram"),
    ]:
        user = User(
            email=email,
            full_name=name,
            password_hash=password,
            roles=[roles["user"], *[roles[r] for r in extra]],
            profile=Profile(blood_group=group, district=district, is_donor_available=bool(group)),
        )
        db.add(user)
        people[name] = user
    db.flush()

    a, r, n = people["Ayesha Rahman"], people["Rahim Uddin"], people["Nusrat Jahan"]
    posts = [
        Post(author_id=r.id, body="Looking for O+ donors near Sylhet MAG Osmani hospital this "
             "weekend. A family member needs 2 bags. Please comment if you can help."),
        Post(author_id=a.id, body="Our neighbourhood drain-cleaning drive is on Saturday 8 am. "
             "Gloves and bags are provided, just bring a friend."),
        Post(author_id=n.id, body="Reminder: you can donate blood every 3 months. I gave my "
             "fifth bag today and it took 20 minutes."),
        Post(author_id=r.id, body="Buy-and-sell spam: win a free phone, click my link!!!"),
    ]
    db.add_all(posts)
    db.flush()
    for post, voters in zip(posts, ([a, n], [r, n, a], [a, r], [])):
        for voter in voters:
            db.add(Vote(user_id=voter.id, post_id=post.id, value=1))
        post.score = len(voters)
    db.add_all([
        Comment(post_id=posts[0].id, author_id=a.id, body="I'm O+ and free on Saturday."),
        Comment(post_id=posts[0].id, author_id=n.id, body="Sharing this with my district group."),
    ])
    posts[0].comment_count = 2
    db.add(Report(reporter_id=a.id, target_type="post", target_id=posts[3].id, reason="spam"))
    db.commit()
print("Demo data ready. Log in as ayesha@kindcircle.test or moderator@kindcircle.test (demo1234).")
