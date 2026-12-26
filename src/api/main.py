"""TalentMatch NLP web servisi."""
import os
import smtplib
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import Depends, FastAPI, File, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from starlette.middleware.trustedhost import TrustedHostMiddleware

from ..cv_parser.reader import UnreadableFile
from ..notifications.notifier import EmailNotifier
from ..service import TalentService

ROOT = Path(__file__).resolve().parents[2]
MAX_FILE_BYTES = 5 * 1024 * 1024


def create_service() -> TalentService:
    from ..nlp_processor.embeddings import EmbeddingsGenerator

    uri = os.getenv("MONGODB_URI")
    if uri:
        from ..database.mongodb_manager import MongoStore
        store = MongoStore(uri)
    else:
        from ..database.sqlite_store import SQLiteStore
        store = SQLiteStore(os.getenv("TALENTMATCH_DB", ROOT / "data" / "talentmatch.db"))
    return TalentService(store, EmbeddingsGenerator())


class Job(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    company: str = Field(min_length=1, max_length=200)
    location: str = Field(default="", max_length=200)
    description: str = Field(min_length=1, max_length=20_000)
    requirements: str = Field(default="", max_length=20_000)


class MatchRequest(BaseModel):
    job_id: str | None = None
    job_description: str | None = Field(default=None, max_length=40_000)
    k: int = Field(default=5, ge=1, le=50)


class SummarizeRequest(BaseModel):
    text: str = Field(min_length=1, max_length=100_000)


class NotifyRequest(BaseModel):
    job_id: str


def public(resume: dict) -> dict:
    return {key: value for key, value in resume.items() if key not in ("embedding", "full_text")}


def create_app(service_factory=create_service) -> FastAPI:
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        app.state.service = service_factory()
        app.state.notifier = EmailNotifier()
        yield
        app.state.service.store.close()

    app = FastAPI(title="TalentMatch NLP", version="2.0.0", lifespan=lifespan)
    # Kimlik doğrulama olmadığı için yalnızca bu bilgisayardan açılan sayfaya yanıt verilir.
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost"])

    @app.middleware("http")
    async def same_origin(request: Request, call_next):
        origin = request.headers.get("origin")
        if origin and origin != f"{request.url.scheme}://{request.headers['host']}":
            from fastapi.responses import JSONResponse
            return JSONResponse({"detail": "Bu istek başka bir siteden geldi."}, status_code=403)
        return await call_next(request)

    def service(request: Request) -> TalentService:
        return request.app.state.service

    def read(file: UploadFile) -> bytes:
        content = file.file.read(MAX_FILE_BYTES + 1)
        if len(content) > MAX_FILE_BYTES:
            raise HTTPException(413, "Dosya en fazla 5 MB olabilir.")
        return content

    def find(collection: str, record_id: str, svc: TalentService) -> dict:
        record = svc.store.get(collection, record_id)
        if record is None:
            raise HTTPException(404, "Kayıt bulunamadı.")
        return record

    @app.get("/", include_in_schema=False)
    def panel():
        return FileResponse(ROOT / "src" / "admin_interface" / "admin_panel.html")

    @app.get("/health")
    def health():
        return {"status": "healthy"}

    @app.get("/stats")
    def stats(request: Request, svc: TalentService = Depends(service)):
        return {"resumes": len(svc.matcher.resumes), "jobs": len(svc.store.all("jobs")),
                "email_enabled": request.app.state.notifier.configured}

    @app.post("/parse-cv")
    def parse_cv(file: UploadFile = File(...), svc: TalentService = Depends(service)):
        """CV'yi analiz eder, kaydetmez."""
        try:
            return public(svc.parse(read(file), file.filename or ""))
        except UnreadableFile as exc:
            raise HTTPException(422, str(exc)) from exc

    @app.get("/resumes")
    def list_resumes(svc: TalentService = Depends(service)):
        return [public(r) for r in svc.store.all("resumes")]

    @app.post("/resumes", status_code=201)
    def add_resume(file: UploadFile = File(...), svc: TalentService = Depends(service)):
        try:
            return public(svc.add_resume(read(file), file.filename or ""))
        except UnreadableFile as exc:
            raise HTTPException(422, str(exc)) from exc

    @app.delete("/resumes/{resume_id}", status_code=204)
    def delete_resume(resume_id: str, svc: TalentService = Depends(service)):
        if not svc.delete_resume(resume_id):
            raise HTTPException(404, "Kayıt bulunamadı.")

    @app.get("/jobs")
    def list_jobs(svc: TalentService = Depends(service)):
        return svc.store.all("jobs")

    @app.post("/jobs", status_code=201)
    def add_job(job: Job, svc: TalentService = Depends(service)):
        return svc.add_job(job.model_dump())

    @app.delete("/jobs/{job_id}", status_code=204)
    def delete_job(job_id: str, svc: TalentService = Depends(service)):
        if not svc.store.delete("jobs", job_id):
            raise HTTPException(404, "Kayıt bulunamadı.")

    @app.post("/find-matches")
    def find_matches(body: MatchRequest, svc: TalentService = Depends(service)):
        if body.job_id:
            text = svc.job_text(find("jobs", body.job_id, svc))
        else:
            text = (body.job_description or "").strip()
        if not text:
            raise HTTPException(422, "Bir ilan seçin veya ilan metni yazın.")
        return svc.match(text, body.k)

    @app.post("/summarize-text")
    def summarize_text(body: SummarizeRequest, svc: TalentService = Depends(service)):
        return {"summary": svc.summarizer.summarize_text(body.text)}

    @app.post("/resumes/{resume_id}/notify", status_code=204)
    def notify(resume_id: str, body: NotifyRequest, request: Request, svc: TalentService = Depends(service)):
        notifier = request.app.state.notifier
        if not notifier.configured:
            raise HTTPException(409, "E-posta ayarlanmamış. EMAIL_USERNAME ve EMAIL_PASSWORD değişkenlerini tanımlayın.")
        resume, job = find("resumes", resume_id, svc), find("jobs", body.job_id, svc)
        if not resume["contact_info"]["email"]:
            raise HTTPException(422, "Bu CV'de e-posta adresi yok.")
        try:
            notifier.send_match(resume["contact_info"]["email"][0], resume["name"], job["title"], job["company"])
        except (smtplib.SMTPException, OSError) as exc:
            raise HTTPException(502, "E-posta gönderilemedi. SMTP ayarlarını kontrol edin.") from exc

    return app


app = create_app()
