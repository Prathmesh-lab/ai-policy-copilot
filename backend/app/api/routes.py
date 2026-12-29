# from fastapi import APIRouter, Depends, HTTPException
# from pydantic import BaseModel
# from sqlalchemy.orm import Session

# from app.core.database import SessionLocal
# from app.services.qa_service import answer_question
# from app.models.document import Document

# router = APIRouter(
#     prefix="/api/v1",
#     tags=["Chat"],
# )


# # Request body schema
# class ChatRequest(BaseModel):
#     question: str
#     source_filename: str


# # database dependency
# def get_db():
#     db = SessionLocal()

#     try:
#         yield db
#     finally:
#         db.close()


# # chat endpoint
# @router.post("/chat")
# def chat(
#     request: ChatRequest,
#     db: Session = Depends(get_db),
# ):
#     try:
#         result = answer_question(
#             db=db,
#             query=request.question,
#             source_filename=request.source_filename,
#         )
#         return result
#     except ValueError as error:
#         raise HTTPException(status_code=400, detail=str(error))


# @router.get("/documents")
# def get_documents(db: Session = Depends(get_db)):
#     documents = db.query(Document).order_by(Document.uploaded_at.desc()).all()

#     return [
#         {
#             "id": str(document.id),
#             "filename": document.filename,
#             "status": document.status,
#             "uploaded_at": (
#                 document.uploaded_at.isoformat() if document.uploaded_at else None
#             ),
#         }
#         for document in documents
#     ]

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File

router = APIRouter(prefix="/api/v1", tags=["Chat"])


@router.post("/documents")
def upload_document(file: UploadFile = File(...)):
    print(file.filename)
    print(file.content_type)
    print(file.size)
    return {"message": "File Received successfully"}
