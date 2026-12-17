from fastapi import FastAPI, Depends, HTTPException
from schemas import Todo as TodoSchemaResponse, TodoCreate
from sqlalchemy.orm import Session
from database import SessionLocal, Base, engine
from models import Todo
Base.metadata.create_all(bind = engine)
app = FastAPI()

# Dependency for DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# POST - Create TODO Task
@app.post("/todos", response_model=TodoSchemaResponse)
def create(todo: TodoCreate, db: Session = Depends(get_db)):
    db_todo = Todo(**todo.model_dump())
    db.add(db_todo)
    db.commit()
    db.refresh(db_todo)
    return db_todo


# GET - Read All TODO Task
@app.get("/todos", response_model=list[TodoSchemaResponse])
def read_all(db: Session = Depends(get_db)):
    return db.query(Todo).all()

# GET - Read TODO Task by ID
@app.get("/todos/{todo_id}", response_model=TodoSchemaResponse)
def read(todo_id: int, db: Session = Depends(get_db)):
    db_todo = db.query(Todo).filter(Todo.id == todo_id).first()
    if not db_todo:
        raise HTTPException(status_code=404, detail="Todo not found")
    return db_todo

# PUT - Update TODO Task
@app.put("/todos/{todo_id}", response_model=TodoSchemaResponse)
def update(todo_id: int, todo: TodoCreate, db: Session = Depends(get_db)):
    db_todo = db.query(Todo).filter(Todo.id == todo_id).first()
    if not db_todo:
        raise HTTPException(status_code=404, detail="Todo not found")
    for key, value in todo.model_dump().items():
        setattr(db_todo, key, value)
    db.commit()
    db.refresh(db_todo)
    return db_todo

# POST - Delete TODO Task
@app.delete("/todos/{todo_id}", response_model=TodoSchemaResponse)
def delete(todo_id: int, db: Session = Depends(get_db)):
    db_todo = db.query(Todo).filter(Todo.id == todo_id).first()
    if not db_todo:
        raise HTTPException(status_code=404, detail="Todo not found")
    db.delete(db_todo)
    db.commit()
    return db_todo