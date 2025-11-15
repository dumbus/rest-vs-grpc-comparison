import grpc
import sys
import os
import random
import string

from locust import User, task, between

sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'grpc'))

import glossary_pb2
import glossary_pb2_grpc

import random
import string

EXISTING_TERMS = ['fps', 'fcp', 'fid', 'tbt', 'cls']

def generate_random_term():
  """
  Генерирует случайный термин для тестирования операций создания
  """
  random_id = ''.join(random.choices(string.ascii_lowercase + string.digits, k=6))
  return {
    "title": f"term_{random_id}",
    "definition": f"Test definition for term_{random_id}",
    "source_link": f"https://example.com/{random_id}"
  }

def generate_random_keyword():
  """
  Генерирует случайный ключ для нового термина
  """
  return f"test_{''.join(random.choices(string.ascii_lowercase + string.digits, k=6))}"

def create_grpc_term(term_data):
  """
  Создает gRPC объект Term
  """
  import glossary_pb2
  return glossary_pb2.Term(
    title=term_data["title"],
    definition=term_data["definition"],
    source_link=term_data["source_link"]
  )

def calculate_weights():
  """
  Рассчитывает веса задач для распределения нагрузки
  """
  # 60% - получение, 30% - создание, 10% - обновление
  return (6, 3, 1)

class GlossaryGrpcUser(User):
  """
  Locust пользователь для нагрузочного тестирования gRPC сервиса глоссария
  """
  
  wait_time = between(1, 3)
  
  def __init__(self, *args, **kwargs):
    super().__init__(*args, **kwargs)
    self.terms = EXISTING_TERMS.copy()
    self.channel = grpc.insecure_channel('localhost:50051')
    self.stub = glossary_pb2_grpc.TermsServiceStub(self.channel)

  GET_WEIGHT, CREATE_WEIGHT, UPDATE_WEIGHT = calculate_weights()
  
  def _fire_request_event(self, name, exception=None):
    """Вспомогательный метод для отправки метрик в Locust"""
    self.environment.events.request.fire(
      request_type="grpc",
      name=name,
      response_time=0,
      response_length=0,
      exception=exception,
    )
  
  @task(GET_WEIGHT)
  def get_all_terms(self):
    """Получить все термины - самая частая операция"""
    try:
      self.stub.GetAllTerms(glossary_pb2.Empty())
      self._fire_request_event("gRPC Get All Terms")
    except Exception as e:
      self._fire_request_event("gRPC Get All Terms", e)
  
  @task(CREATE_WEIGHT)
  def create_term(self):
    """Создать новый термин"""
    try:
      new_term_data = generate_random_term()
      new_term = create_grpc_term(new_term_data)
      
      self.stub.CreateTerm(glossary_pb2.CreateTermRequest(
        keyword=generate_random_keyword(), 
        term=new_term
      ))
      self._fire_request_event("gRPC Create Term")
    except Exception as e:
      self._fire_request_event("gRPC Create Term", e)
  
  @task(UPDATE_WEIGHT)
  def update_term(self):
    """Обновить существующий термин"""
    if not self.terms:
      return
        
    try:
      term_to_update = random.choice(self.terms)
      update_data = glossary_pb2.TermUpdate(
        definition=f"Updated definition for {term_to_update}",
        source_link=f"https://updated.com/{term_to_update}"
      )
      
      self.stub.UpdateTerm(glossary_pb2.UpdateTermRequest(
        keyword=term_to_update,
        term_update=update_data
      ))
      self._fire_request_event("gRPC Update Term")
    except Exception as e:
      self._fire_request_event("gRPC Update Term", e)