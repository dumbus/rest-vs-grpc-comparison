import random
import string

from locust import HttpUser, task, between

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

def calculate_weights():
  """
  Рассчитывает веса задач для распределения нагрузки
  """
  # 60% - получение, 30% - создание, 10% - удаление
  return (6, 3, 1)

class GlossaryRestUser(HttpUser):
  """
  Locust пользователь для нагрузочного тестирования REST сервиса глоссария
  """
  wait_time = between(1, 3)

  GET_WEIGHT, CREATE_WEIGHT, DELETE_WEIGHT = calculate_weights()
  
  def __init__(self, *args, **kwargs):
    super().__init__(*args, **kwargs)
    self.terms = EXISTING_TERMS.copy()

  @task(GET_WEIGHT)
  def get_all_terms(self):
    """Получить все термины - самая частая операция"""
    with self.client.get("/", catch_response=True, name="Get All Terms") as response:
      if response.status_code == 200:
        response.success()
      else:
        response.failure(f"Failed with status {response.status_code}")
  
  @task(CREATE_WEIGHT)
  def create_term(self):
    """Создать новый термин"""
    new_term = generate_random_term()
    keyword = generate_random_keyword()
    
    with self.client.post(f"/term/{keyword}", json=new_term, catch_response=True, name="Create Term") as response:
      if response.status_code == 200:
        response.success()
        self.terms.append(keyword)
      else:
        response.failure(f"Failed with status {response.status_code}")
  
  @task(DELETE_WEIGHT)
  def delete_term(self):
    """Удалить случайный термин"""
    if self.terms:
      term_to_delete = random.choice(self.terms)
      with self.client.delete(f"/term/{term_to_delete}", catch_response=True, name="Delete Term") as response:
        if response.status_code == 200:
          response.success()
          self.terms.remove(term_to_delete)
        else:
          response.failure(f"Failed with status {response.status_code}")