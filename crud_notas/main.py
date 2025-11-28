from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from sqlmodel import SQLModel, Field, Session, create_engine, select
from typing import Optional, List

# ------------------ CONFIGURACIÓN BD ------------------ #

sqlite_url = "sqlite:///./notas.db"
engine = create_engine(sqlite_url, echo=True)


# ------------------ MODELO DE BD ------------------ #

class Nota(SQLModel, table=True):
    id: int = Field(primary_key=True)
    estudiante: str
    materia: str
    nota: float
    observacion: Optional[str] = None


# Crear tablas
SQLModel.metadata.create_all(engine)


# ------------------ APP FASTAPI ------------------ #

app = FastAPI()

# Servir archivos estáticos desde la carpeta "static"
app.mount("/static", StaticFiles(directory="static"), name="static")


# Servir index.html en la raíz "/"
@app.get("/", response_class=FileResponse)
def serve_index():
    return "static/index.html"


# ---------- ENDPOINTS API NOTAS ---------- #

@app.get("/notas", response_model=List[Nota])
def listar_notas():
    with Session(engine) as session:
        notas = session.exec(select(Nota)).all()
        return notas


@app.post("/notas", response_model=Nota)
def crear_nota(nota: Nota):
    with Session(engine) as session:
        existente = session.get(Nota, nota.id)
        if existente:
            raise HTTPException(status_code=400, detail="Ya existe una nota con ese id")

        session.add(nota)
        session.commit()
        session.refresh(nota)
        return nota


@app.get("/notas/{nota_id}", response_model=Nota)
def obtener_nota(nota_id: int):
    with Session(engine) as session:
        nota = session.get(Nota, nota_id)
        if not nota:
            raise HTTPException(status_code=404, detail="Nota no encontrada")
        return nota


@app.put("/notas/{nota_id}", response_model=Nota)
def actualizar_nota(nota_id: int, nota_actualizada: Nota):
    with Session(engine) as session:
        nota = session.get(Nota, nota_id)
        if not nota:
            raise HTTPException(status_code=404, detail="Nota no encontrada")

        nota.estudiante = nota_actualizada.estudiante
        nota.materia = nota_actualizada.materia
        nota.nota = nota_actualizada.nota
        nota.observacion = nota_actualizada.observacion

        session.add(nota)
        session.commit()
        session.refresh(nota)
        return nota


@app.delete("/notas/{nota_id}")
def eliminar_nota(nota_id: int):
    with Session(engine) as session:
        nota = session.get(Nota, nota_id)
        if not nota:
            raise HTTPException(status_code=404, detail="Nota no encontrada")

        session.delete(nota)
        session.commit()
        return {"mensaje": f"Nota con id {nota_id} eliminada correctamente"}
