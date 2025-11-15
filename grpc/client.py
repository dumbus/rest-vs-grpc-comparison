from __future__ import print_function

import grpc

import glossary_pb2
import glossary_pb2_grpc

def run():
  with grpc.insecure_channel('localhost:50051') as channel:
    stub = glossary_pb2_grpc.TermsServiceStub(channel)  # Исправлено

    print("--- Получение всех терминов ---")
    try:
      response = stub.GetAllTerms(glossary_pb2.Empty())  # Исправлено
      for keyword, term in response.terms.items():
        print(f"{keyword}: {term.title}")
        print(f"Определение: {term.definition}")
        if term.source_link:
          print(f"Источник: {term.source_link}")
        print()
    except grpc.RpcError as e:
      print(f"Ошибка: {e.details()}")

    print("\n\n--- Создание нового термина ---")
    try:
      new_term = glossary_pb2.Term(
        title='lcp',
        definition='Largest Contentful Paint - метрика производительности веб-страниц',
        source_link='https://web.dev/lcp/'
      )
      response = stub.CreateTerm(glossary_pb2.CreateTermRequest(
        keyword='lcp', 
        term=new_term
      ))
      print(f"Создан термин: {response.title}")  # Исправлено
    except grpc.RpcError as e:
      print(f"Ошибка: {e.details()}")

    print("\n\n--- Удаление термина ---")
    try:
      response = stub.DeleteTerm(glossary_pb2.DeleteTermRequest(keyword='lcp'))
      print(f"Удален термин: {response.title}")  # Исправлено
    except grpc.RpcError as e:
      print(f"Ошибка: {e.details()}")

if __name__ == '__main__':
  run()