import os
from typing import List, Dict
from langchain_community.vectorstores import FAISS


class KnowledgeBase:
    def __init__(self, persist_directory: str = "./data/knowledge_base"):
        self.persist_directory = persist_directory

        # Используем FakeEmbeddings - работают без зависимостей
        from langchain_community.embeddings import FakeEmbeddings
        self.embeddings = FakeEmbeddings(size=384)
        print("✅ Использую Fake эмбеддинги")

        self.vector_store = None
        self._load_vector_store()

    def _load_vector_store(self):
        """Загрузка или создание векторной базы"""
        index_path = os.path.join(self.persist_directory, "index.faiss")

        try:
            if os.path.exists(index_path):
                print("📁 Загружаю существующую базу знаний...")
                self.vector_store = FAISS.load_local(
                    self.persist_directory,
                    self.embeddings,
                    allow_dangerous_deserialization=True
                )
            else:
                print("🆕 Создаю новую базу знаний...")
                initial_docs = [
                    "Research assistant помогает с поиском информации",
                    "Погода может влиять на исследования",
                    "Wikipedia содержит структурированные знания"
                ]
                self.vector_store = FAISS.from_texts(initial_docs, self.embeddings)
                self.save()
        except Exception as e:
            print(f"⚠️ Ошибка загрузки базы знаний: {e}")
            # Создаем простую базу
            self.vector_store = FAISS.from_texts(["Резервная база знаний"], self.embeddings)

    def add_document(self, text: str, metadata: Dict = None):
        """Добавление документа в базу знаний"""
        if metadata is None:
            metadata = {}
        self.vector_store.add_texts([text], [metadata])
        self.save()

    def search(self, query: str, k: int = 3) -> List[Dict]:
        """Поиск в базе знаний"""
        try:
            docs = self.vector_store.similarity_search(query, k=k)
            return [
                {
                    "content": doc.page_content,
                    "metadata": doc.metadata,
                }
                for doc in docs
            ]
        except Exception as e:
            print(f"⚠️ Ошибка поиска: {e}")
            return []

    def save(self):
        """Сохранение базы знаний"""
        try:
            os.makedirs(self.persist_directory, exist_ok=True)
            self.vector_store.save_local(self.persist_directory)
        except Exception as e:
            print(f"⚠️ Ошибка сохранения: {e}")