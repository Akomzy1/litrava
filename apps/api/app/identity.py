"""Loopback-only OTP rehearsal. The browser holds random capabilities, never role claims."""

import hashlib
import hmac
import secrets
from typing import Literal
from uuid import UUID

from fastapi import APIRouter, HTTPException, Request, Response
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import text

from app import journal

LOGIN = "le_challenge"
SESSION = "le_session"
ORIGINS = {"http://127.0.0.1:3000", "http://localhost:3000"}


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class Contact(Input):
    workspace: Literal["buyer", "supplier"] | None = None
    mobile: str = Field(pattern=r"^000000000[0-9]{2}$")


class Proof(Input):
    code: str = Field(pattern=r"^[0-9]{6}$")


class Step(BaseModel):
    stage: Literal["mobile", "operations", "signed_in", "signed_out"]


async def protect(request: Request):
    if request.url.hostname not in ("localhost", "127.0.0.1"):
        raise HTTPException(403, "Local simulation only.")
    # A non-simple header requires a successful preflight. No CORS is enabled.
    if request.headers.get("x-litrava") != "workspace" or (
        "origin" in request.headers and request.headers["origin"] not in ORIGINS
    ):
        raise HTTPException(403, "Open the local workspace and try again.")
    if request.method == "POST":
        if request.headers.get("content-type", "").split(";")[0] != "application/json":
            raise HTTPException(415, "Send JSON.")
        length = request.headers.get("content-length", "")
        # Larger payloads are allowed only for bounded private file staging.
        suffix=request.url.path.removeprefix("/api/v1/")
        limit = 180000 if suffix=="portfolio/workbook" else 16384 if suffix in {
            "portfolio/invitations","portfolio/invitations/preview"
        } else 2048
        if not length.isdigit() or len(length)>8 or int(length) > limit:
            raise HTTPException(413, "Request too large.")


def digest(token):
    return hashlib.sha256(token.encode()).hexdigest()


def audit(conn, member, action, subject=None):
    conn.execute(
        text("""INSERT INTO access_audit(member_id,action,subject_id)
                 VALUES (:member,:action,:subject)"""),
        dict(member=member, action=action, subject=subject),
    )


def cookie(response, name, value, ttl):
    response.set_cookie(
        name, value, max_age=ttl, httponly=True, secure=True, samesite="strict", path="/api/v1"
    )


def actor(conn, request):
    row = (
        conn.execute(
            text("""
        SELECT m.id AS member,m.role,m.organisation_id AS org,o.name AS company,o.kind,
            s.site_id,s.version,s.digest
        FROM sessions s JOIN memberships m ON m.id=s.member_id
        JOIN organisations o ON o.id=m.organisation_id
        WHERE s.digest=:digest AND s.expires_at>clock_timestamp() AND NOT s.revoked
            AND s.last_action>clock_timestamp()-interval '15 minutes'
            AND m.revoked_at IS NULL AND m.version=s.member_version AND NOT m.invited
            AND (o.kind<>'operations' OR s.mfa)
            AND (s.site_id IS NULL OR EXISTS (
                SELECT 1 FROM permitted_grants g WHERE g.member_id=m.id AND g.site_id=s.site_id))
        FOR UPDATE OF m,s
    """),
            dict(digest=digest(request.cookies.get(SESSION, ""))),
        )
        .mappings()
        .first()
    )
    if not row:
        raise HTTPException(401, "Access ended. Sign in again or ask your administrator.")
    if row["role"] == "zone_reviewer":
        path = request.url.path
        if row["kind"] != "operations" or not (
            path in ("/api/v1/me", "/api/v1/operations", "/api/v1/operations/audit")
            or path.startswith(("/api/v1/operations/zones/", "/api/v1/commands/"))
        ):
            raise HTTPException(403, "This reviewer can only manage assigned coverage.")
    conn.info["evidence_key"] = journal.evidence_key(request.app.state.journal_key)
    expected = request.headers.get("x-workspace-scope")
    if expected and expected != digest(f"{row['digest']}/{row['version']}/{row['site_id']}"):
        raise HTTPException(409, "Your workspace changed. Refresh and review again.")
    # Background workspace reads cannot extend the idle timeout.
    if (
        request.method == "POST"
        or "/eligibility/" in request.url.path
        or request.url.path.endswith("/evidence")
    ):
        conn.execute(
            text("UPDATE sessions SET last_action=clock_timestamp() WHERE digest=:d"),
            dict(d=row["digest"]),
        )
    return row


def require(a, kind, role):
    if a["kind"] != kind or a["role"] != role:
        raise HTTPException(403, "Your account cannot do this.")


def authentication(router: APIRouter, engine, secret):
    def issue(conn, response, member, version, factor):
        token = secrets.token_urlsafe(32)
        conn.execute(
            text("""INSERT INTO challenges
            (digest,member_id,member_version,factor,expires_at)
            VALUES (:digest,:member,:version,:factor,clock_timestamp()+interval '5 minutes')"""),
            dict(digest=digest(token), member=member, version=version, factor=factor),
        )
        cookie(response, LOGIN, token, 300)
        audit(conn, member, "challenge." + factor)
        return Step(stage=factor)

    def code(token):
        # Stateless local inbox. A database read alone cannot recover a code.
        mac = hmac.digest(secret.encode(), ("inbox." + token).encode(), "sha256")
        return f"{int.from_bytes(mac, 'big') % 1000000:06d}"

    @router.post("/auth/challenges", status_code=201)
    def start(body: Contact, response: Response) -> Step:
        with engine.begin() as conn:
            matches = conn.execute(
                text("""SELECT m.id,m.version FROM users u
                JOIN memberships m ON m.user_id=u.id
                JOIN organisations o ON o.id=m.organisation_id
                WHERE u.mobile=:mobile AND m.revoked_at IS NULL
                  AND (CAST(:workspace AS text) IS NULL OR o.kind=:workspace)
                ORDER BY m.id LIMIT 2 FOR UPDATE OF m"""),
                body.model_dump(),
            ).all()
            if len(matches) > 1:
                raise HTTPException(409, "Select the authorised buyer or supplier workspace.")
            member = matches[0] if matches else None
            if not member:
                raise HTTPException(
                    403, "Choose an active fictional number or ask for an invitation."
                )
            count = conn.scalar(
                text("""SELECT count(*) FROM challenges WHERE member_id=:id
                AND issued_at>now()-interval '10 minutes' AND factor='mobile'"""),
                dict(id=member.id),
            )
            if count >= 12:
                raise HTTPException(429, "Too many requests. Try again in ten minutes.")
            conn.execute(
                text("UPDATE challenges SET consumed=true WHERE member_id=:id AND NOT consumed"),
                dict(id=member.id),
            )
            return issue(conn, response, member.id, member.version, "mobile")

    def challenge(conn, request):
        token = request.cookies.get(LOGIN, "")
        row = conn.execute(
            text("""SELECT c.digest,c.factor,m.id,m.version,m.invited,o.kind
            FROM challenges c JOIN memberships m ON m.id=c.member_id
            JOIN organisations o ON o.id=m.organisation_id
            WHERE c.digest=:digest AND NOT c.consumed AND c.attempts<5
             AND c.expires_at>clock_timestamp() AND m.revoked_at IS NULL AND c.member_version=m.version
            FOR UPDATE OF m,c"""),
            dict(digest=digest(token)),
        ).one_or_none()
        if not row:
            raise HTTPException(401, "Code used, expired or locked. Request another code.")
        return row, code(token)

    @router.get("/auth/inbox")
    def inbox(request: Request) -> Proof:
        with engine.begin() as conn:
            return Proof(code=challenge(conn, request)[1])

    @router.post("/auth/verify")
    def verify(request: Request, response: Response, body: Proof) -> Step:
        with engine.begin() as conn:
            c, expected = challenge(conn, request)
            if not hmac.compare_digest(expected, body.code):
                conn.execute(
                    text("UPDATE challenges SET attempts=attempts+1 WHERE digest=:d"),
                    dict(d=c.digest),
                )
                audit(conn, c.id, "proof.denied")
                # Commit the failed attempt.
                return JSONResponse(
                    {"detail": "Incorrect code. Check the local inbox."}, status_code=403
                )
            conn.execute(
                text("UPDATE challenges SET consumed=true WHERE digest=:d"), dict(d=c.digest)
            )
            if c.kind == "operations" and c.factor == "mobile":
                return issue(conn, response, c.id, c.version, "operations")
            if c.invited:
                conn.execute(
                    text("UPDATE memberships SET invited=false WHERE id=:id"), dict(id=c.id)
                )
                audit(conn, c.id, "invitation.accepted")
            token = secrets.token_urlsafe(32)
            conn.execute(
                text("UPDATE sessions SET revoked=true WHERE digest=:d"),
                dict(d=digest(request.cookies.get(SESSION, ""))),
            )
            conn.execute(
                text("""INSERT INTO sessions
                 (digest,member_id,member_version,site_id,mfa,expires_at)
                 VALUES (:digest,:member,:version,
                   (SELECT site_id FROM permitted_grants WHERE member_id=:member ORDER BY site_id LIMIT 1),
                   :mfa,clock_timestamp()+interval '1 hour')"""),
                dict(
                    digest=digest(token),
                    member=c.id,
                    version=c.version,
                    mfa=c.factor == "operations",
                ),
            )
            cookie(response, SESSION, token, 3600)
            cookie(response, LOGIN, "", 0)
            audit(conn, c.id, "session.open")
            return Step(stage="signed_in")

    @router.post("/logout")
    def logout(request: Request, response: Response) -> Step:
        with engine.begin() as conn:
            member = conn.scalar(
                text("""UPDATE sessions SET revoked=true WHERE digest=:digest
                       AND NOT revoked RETURNING member_id"""),
                dict(digest=digest(request.cookies.get(SESSION, ""))),
            )
            conn.execute(
                text("UPDATE challenges SET consumed=true WHERE digest=:d"),
                dict(d=digest(request.cookies.get(LOGIN, ""))),
            )
            if member:
                audit(conn, member, "session.close")
            cookie(response, SESSION, "", 0)
            cookie(response, LOGIN, "", 0)
            return Step(stage="signed_out")


class Receipt(BaseModel):
    operation: str
    version: int


def command(conn, request, a, operation, subject, version, body, apply):
    """Caller has locked the session and actor, and checked up-to-date record scope."""
    try:
        key = UUID(request.headers.get("idempotency-key", ""))
        expected = int(request.headers.get("if-match", "").strip('"'))
    except ValueError:
        raise HTTPException(422, "A command key and version are required.") from None
    fingerprint = digest(f"{operation}/{subject}/{expected}/{body.model_dump_json()}")
    params = dict(member=a["member"], key=key)
    existing = conn.execute(
        text("""SELECT fingerprint,result_version FROM commands
        WHERE member_id=:member AND key=:key"""),
        params,
    ).first()
    if existing:
        if existing.fingerprint != fingerprint:
            raise HTTPException(409, "Command key already used.")
        return Receipt(operation=operation, version=existing.result_version)
    if expected != version:
        raise HTTPException(412, "This record changed. Refresh before trying again.")
    apply()
    conn.execute(
        text("""INSERT INTO commands(member_id,key,fingerprint,operation,result_version)
            VALUES (:member,:key,:fingerprint,:operation,:version)"""),
        dict(**params, fingerprint=fingerprint, operation=operation, version=version + 1),
    )
    journal.record(
        conn,
        request,
        a,
        operation,
        subject,
        version + 1,
        key,
        body.model_dump() if operation.startswith("desk.") else None,
    )
    audit(conn, a["member"], operation, subject)
    return Receipt(operation=operation, version=version + 1)
