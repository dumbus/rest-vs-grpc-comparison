from fastapi import FastAPI, HTTPException
from typing import Dict

from .models import Term
from .data import data

app = FastAPI()

@app.get("/", response_model=Dict[str, Term])
async def get_all_terms():
  """
  Получить список всех терминов
  """
  return data
  
@app.post('/term/{keyword}', response_model=Term)
async def create_term(keyword: str, term: Term) -> Term:
  """
  Добавить новый термин с описанием
  """
  if keyword in data:
    raise HTTPException(
      status_code=400, 
      detail=f"Термин '{keyword}' уже существует"
    )
  else:
    data[keyword] = term
  
  return data[keyword]

@app.delete("/term/{keyword}", response_model=Term)
async def delete_term(keyword: str) -> Term:
  """
  Удалить термин
  """
  if keyword not in data:
    raise HTTPException(
      status_code=404, 
      detail=f"Термин '{keyword}' не найден"
    )
  
  deleted_term = data.pop(keyword)
  return deleted_term