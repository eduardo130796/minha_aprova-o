import os
import uuid

from fastapi import (
    UploadFile,
    File,
    Depends,
    HTTPException,
)

from sqlalchemy.orm import Session

from app.database.session import get_db

from app.modules.exams.services.edital_service import (
    EditalService,
)


UPLOAD_DIR = "tmp/uploads"


async def upload_edital(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):

    if not file.filename.endswith(".pdf"):

        raise HTTPException(
            status_code=400,
            detail="Arquivo deve ser PDF."
        )

    os.makedirs(
        UPLOAD_DIR,
        exist_ok=True,
    )

    unique_name = (
        f"{uuid.uuid4()}.pdf"
    )

    file_path = os.path.join(
        UPLOAD_DIR,
        unique_name,
    )

    try:

        with open(file_path, "wb") as buffer:

            content = await file.read()

            buffer.write(content)

        result = await (
            EditalService.process_edital_pdf(
                db=db,
                file_path=file_path,
            )
        )

        return result

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e),
        )

    finally:

        if os.path.exists(file_path):

            os.remove(file_path)