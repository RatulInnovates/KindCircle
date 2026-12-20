from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException, Response
from pydantic import BaseModel, Field, StringConstraints
from sqlalchemy import func, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db import get_db
from app.deps import current_user, optional_user, require_roles
from app.models import User, iso, utcnow
from app.modules.social.models import Comment, Media, Post, PostMedia, Report, Vote
from app.schemas import Page, media_url, user_summary

router = APIRouter(tags=["social"])

PostText = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=5000)]
CommentText = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=2000)
]


class PostCreate(BaseModel):
    body: PostText
    media_ids: list[int] = Field(default_factory=list, max_length=4)


class PostUpdate(BaseModel):
    body: PostText


class VoteRequest(BaseModel):
    value: Literal[1, -1]


class CommentCreate(BaseModel):
    body: CommentText
    parent_id: int | None = None


class CommentUpdate(BaseModel):
    body: CommentText


class ReportCreate(BaseModel):
    target_type: Literal["post", "comment", "user"]
    target_id: int
    reason: Literal["spam", "harassment", "misinformation", "violence", "other"]
    details: str | None = Field(None, max_length=500)


class ReportDecision(BaseModel):
    action: Literal["remove", "dismiss"]
    note: str | None = Field(None, max_length=500)


def media_shape(media: Media) -> dict:
    return {
        "id": media.id,
        "kind": media.kind,
        "mime_type": media.mime_type,
        "size_bytes": media.size_bytes,
        "url": media_url(media.storage_key),
    }


def post_shapes(db: Session, viewer: User | None):
    def shape(post: Post) -> dict:
        my_vote = None
        if viewer:
            my_vote = db.scalar(
                select(Vote.value).where(Vote.user_id == viewer.id, Vote.post_id == post.id)
            )
        return {
            "id": post.id,
            "author": user_summary(post.author),
            "body": post.body,
            "media": [media_shape(a.media) for a in post.attachments],
            "score": post.score,
            "comment_count": post.comment_count,
            "my_vote": my_vote,
            "created_at": iso(post.created_at),
            "updated_at": iso(post.updated_at),
        }

    return shape


def comment_shape(comment: Comment, replies: list[Comment] = ()) -> dict:
    return {
        "id": comment.id,
        "post_id": comment.post_id,
        "parent_id": comment.parent_id,
        "author": user_summary(comment.author),
        "body": comment.body,
        "replies": [comment_shape(r) for r in replies],
        "created_at": iso(comment.created_at),
    }


def live(db: Session, model, item_id: int):
    item = db.get(model, item_id)
    if item is None or item.status != "active":
        raise HTTPException(404, "This was removed or doesn't exist.")
    return item


def live_comment(db: Session, comment_id: int) -> Comment:
    """A comment on a removed post is gone too."""
    comment = live(db, Comment, comment_id)
    live(db, Post, comment.post_id)
    return comment


def owned(item, user: User, admin_allowed: bool):
    if item.author_id != user.id and not (admin_allowed and "admin" in user.role_names):
        raise HTTPException(403, "You can only change your own content.")


def recount_comments(db: Session, post_id: int):
    db.flush()
    count = select(func.count()).where(Comment.post_id == post_id, Comment.status == "active")
    db.execute(update(Post).where(Post.id == post_id).values(comment_count=db.scalar(count)))


# ---------------------------------------------------------------- posts
@router.get("/posts")
def list_posts(
    author_id: int | None = None,
    page: Page = Depends(),
    viewer: User | None = Depends(optional_user),
    db: Session = Depends(get_db),
):
    query = select(Post).where(Post.status == "active")
    if author_id:
        query = query.where(Post.author_id == author_id)
    query = query.order_by(Post.created_at.desc(), Post.id.desc())
    return page.of(db, query, post_shapes(db, viewer))


@router.post("/posts", status_code=201)
def create_post(
    body: PostCreate, user: User = Depends(current_user), db: Session = Depends(get_db)
):
    ids = list(dict.fromkeys(body.media_ids))
    found = db.scalars(select(Media).where(Media.id.in_(ids), Media.owner_id == user.id)).all()
    if len(found) != len(ids) or any(m.kind == "document" for m in found):
        raise HTTPException(422, "Attach photos or a video that you uploaded.")
    if any(m.kind == "video" for m in found) and len(found) > 1:
        raise HTTPException(422, "A post can have up to 4 photos or 1 video.")
    post = Post(author_id=user.id, body=body.body)
    post.attachments = [PostMedia(media_id=i, position=n) for n, i in enumerate(ids)]
    db.add(post)
    db.commit()
    db.refresh(post)
    return post_shapes(db, user)(post)


@router.get("/posts/{post_id}")
def get_post(
    post_id: int, viewer: User | None = Depends(optional_user), db: Session = Depends(get_db)
):
    return post_shapes(db, viewer)(live(db, Post, post_id))


@router.patch("/posts/{post_id}")
def update_post(
    post_id: int,
    body: PostUpdate,
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
):
    post = live(db, Post, post_id)
    owned(post, user, admin_allowed=False)
    post.body = body.body
    db.commit()
    return post_shapes(db, user)(post)


@router.delete("/posts/{post_id}", status_code=204)
def delete_post(post_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    post = live(db, Post, post_id)
    owned(post, user, admin_allowed=True)
    post.status = "removed"
    db.commit()
    return Response(status_code=204)


# ---------------------------------------------------------------- votes
def set_vote(db: Session, user: User, post_id: int, value: int | None):
    # Lock the post row so two votes at once can't leave a stale score.
    post = db.get(Post, live(db, Post, post_id).id, with_for_update=True, populate_existing=True)
    vote = db.scalar(select(Vote).where(Vote.user_id == user.id, Vote.post_id == post.id))
    if value is None:
        if vote:
            db.delete(vote)
    elif vote:
        vote.value = value
    else:
        db.add(Vote(user_id=user.id, post_id=post.id, value=value))
    try:
        db.flush()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Your vote was already being saved. Try again.") from None
    total = select(func.coalesce(func.sum(Vote.value), 0)).where(Vote.post_id == post.id)
    post.score = int(db.scalar(total))
    db.commit()
    return {"score": post.score, "my_vote": value}


@router.put("/posts/{post_id}/vote")
def vote_post(
    post_id: int,
    body: VoteRequest,
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
):
    return set_vote(db, user, post_id, body.value)


@router.delete("/posts/{post_id}/vote")
def unvote_post(post_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    return set_vote(db, user, post_id, None)


# ---------------------------------------------------------------- comments
@router.get("/posts/{post_id}/comments")
def list_comments(post_id: int, page: Page = Depends(), db: Session = Depends(get_db)):
    live(db, Post, post_id)
    active = select(Comment).where(Comment.post_id == post_id, Comment.status == "active")

    def shape(comment: Comment) -> dict:
        replies = db.scalars(active.where(Comment.parent_id == comment.id).order_by(Comment.id))
        return comment_shape(comment, replies.all())

    top = active.where(Comment.parent_id.is_(None)).order_by(Comment.created_at, Comment.id)
    return page.of(db, top, shape)


@router.post("/posts/{post_id}/comments", status_code=201)
def create_comment(
    post_id: int,
    body: CommentCreate,
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
):
    live(db, Post, post_id)
    if body.parent_id:
        parent = live(db, Comment, body.parent_id)
        if parent.post_id != post_id or parent.parent_id:
            raise HTTPException(422, "You can only reply to a comment on this post.")
    comment = Comment(post_id=post_id, author_id=user.id, parent_id=body.parent_id, body=body.body)
    db.add(comment)
    recount_comments(db, post_id)
    db.commit()
    return comment_shape(comment)


@router.patch("/comments/{comment_id}")
def update_comment(
    comment_id: int,
    body: CommentUpdate,
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
):
    comment = live_comment(db, comment_id)
    owned(comment, user, admin_allowed=False)
    comment.body = body.body
    db.commit()
    return comment_shape(comment)


@router.delete("/comments/{comment_id}", status_code=204)
def delete_comment(
    comment_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)
):
    comment = live_comment(db, comment_id)
    owned(comment, user, admin_allowed=True)
    comment.status = "removed"
    recount_comments(db, comment.post_id)
    db.commit()
    return Response(status_code=204)


# ---------------------------------------------------------------- reports and moderation
TARGETS = {"post": Post, "comment": Comment, "user": User}


def report_shape(db: Session, report: Report) -> dict:
    target = db.get(TARGETS[report.target_type], report.target_id)
    preview = None
    if target is not None:
        preview = (target.full_name if report.target_type == "user" else target.body)[:200]
    return {
        "id": report.id,
        "target_type": report.target_type,
        "target_id": report.target_id,
        "reason": report.reason,
        "details": report.details,
        "status": report.status,
        "reporter": user_summary(db.get(User, report.reporter_id)),
        "target_preview": preview,
        "reviewed_by": report.reviewed_by,
        "reviewed_at": iso(report.reviewed_at),
        "created_at": iso(report.created_at),
    }


@router.post("/reports", status_code=201)
def create_report(
    body: ReportCreate, user: User = Depends(current_user), db: Session = Depends(get_db)
):
    if body.target_type == "user":
        if db.get(User, body.target_id) is None:
            raise HTTPException(404, "That account doesn't exist.")
    elif body.target_type == "comment":
        live_comment(db, body.target_id)
    else:
        live(db, Post, body.target_id)
    report = Report(reporter_id=user.id, **body.model_dump())
    db.add(report)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "You've already reported this.") from None
    return report_shape(db, report) | {"target_preview": None}  # previews are for moderators


@router.get("/moderation/reports")
def list_reports(
    status: Literal["open", "actioned", "dismissed"] = "open",
    page: Page = Depends(),
    _: User = Depends(require_roles("moderator", "admin")),
    db: Session = Depends(get_db),
):
    query = select(Report).where(Report.status == status).order_by(Report.created_at, Report.id)
    return page.of(db, query, lambda report: report_shape(db, report))


@router.patch("/moderation/reports/{report_id}")
def resolve_report(
    report_id: int,
    body: ReportDecision,
    moderator: User = Depends(require_roles("moderator", "admin")),
    db: Session = Depends(get_db),
):
    report = db.get(Report, report_id)
    if report is None:
        raise HTTPException(404, "No such report.")
    if report.status != "open":
        raise HTTPException(409, "This report was already handled.")
    closed = [report]
    if body.action == "remove":
        if report.target_type == "user":
            raise HTTPException(409, "Accounts are deactivated by an admin, not removed here.")
        target = db.get(TARGETS[report.target_type], report.target_id)
        target.status = "removed"
        if report.target_type == "comment":
            recount_comments(db, target.post_id)
        closed = db.scalars(
            select(Report).where(
                Report.target_type == report.target_type,
                Report.target_id == report.target_id,
                Report.status == "open",
            )
        ).all()
    for item in closed:
        item.status = "actioned" if body.action == "remove" else "dismissed"
        item.reviewed_by, item.reviewed_at = moderator.id, utcnow()
    db.commit()
    return report_shape(db, report)
