"""Local demo only: fills a SQLite database with sample people and posts. Not part of the app.

Run from backend/ with DATABASE_URL=sqlite:///demo.db and JWT_SECRET (32+ characters) set.
Every account gets the password "demo1234".
"""

from datetime import date, datetime, timedelta

from sqlalchemy.orm import Session

from app.db import engine
from app.models import Base, Profile, Role, User
from app.modules.blood.models import BloodRequest, StatusHistory
from app.modules.social.models import Comment, Post, Report, Vote
from app.security import hash_password

Base.metadata.create_all(engine)
password = hash_password("demo1234")
gave_long_ago = date.today() - timedelta(days=150)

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
        ("tanvir@kindcircle.test", "Tanvir Sheikh", ["donor"], "O+", "Dhaka"),
        ("mahin@kindcircle.test", "Mahin Rahman", ["donor"], "O+", "Dhaka"),
        ("farzana@kindcircle.test", "Farzana Akter", ["donor"], "O-", "Dhaka"),
        ("sadia@kindcircle.test", "Sadia Karim", ["donor"], "B+", "Sylhet"),
    ]:
        user = User(
            email=email,
            full_name=name,
            password_hash=password,
            roles=[roles["user"], *[roles[r] for r in extra]],
            profile=Profile(
                blood_group=group,
                district=district,
                is_donor_available=bool(group),
                location_consent=bool(group),
                last_donation_date=gave_long_ago if name.startswith("Mahin") else None,
            ),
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
    soon = datetime.now() + timedelta(hours=8)
    for who, group, units, urgency, hospital, district in [
        (r, "O+", 2, "critical", "MAG Osmani Medical College Hospital", "Sylhet"),
        (r, "B+", 1, "urgent", "Dhaka Medical College Hospital", "Dhaka"),
        (n, "A-", 3, "normal", "Chattogram Medical College Hospital", "Chattogram"),
        (a, "AB+", 1, "urgent", "Rajshahi Medical College Hospital", "Rajshahi"),
    ]:
        request = BloodRequest(
            requester_id=who.id, blood_group=group, units_needed=units, urgency=urgency,
            hospital_name=hospital, address_text=hospital, district=district,
            contact_phone="01712345678", needed_by=soon,
        )
        db.add(request)
        db.flush()
        db.add(StatusHistory(request_id=request.id, to_status="open", changed_by=who.id))
    db.add(Report(reporter_id=a.id, target_type="post", target_id=posts[3].id, reason="spam"))
    db.commit()
print("Demo data ready. Log in as ayesha@kindcircle.test or moderator@kindcircle.test (demo1234).")
