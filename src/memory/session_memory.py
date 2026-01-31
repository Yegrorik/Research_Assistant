from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import Column, Integer, Index, String, Text, DateTime, create_engine, select, ForeignKey, BigInteger, delete, text
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime

from ..config import config

Base = declarative_base()

class Sessions(Base):
    __tablename__ = 'sessions'

    id = Column(Integer, primary_key=True)
    user_id = Column(BigInteger, unique=True)

    messages = relationship("DialogMessage", back_populates = "session")

    __table_args__ = (
        Index('sessions_user_id', 'user_id'),
    )


class DialogMessage(Base):
    __tablename__ = 'dialog_messages'

    id = Column(Integer, primary_key=True)
    session_id = Column(Integer, ForeignKey("sessions.id"), nullable=False, index=True)
    role = Column(String(20), nullable=False)  # 'user' или 'assistant'
    content = Column(Text, nullable=False)  # Текст сообщения
    created_at = Column(DateTime, default=datetime.now, index=True)  # Индекс для сортировки

    session = relationship("Sessions", back_populates="messages")

    __table_args__ = (
        Index('idx_session_timestamp', 'session_id', 'created_at'),  # Быстрый поиск по сессии
    )


class SessionMemory:
    def __init__(self):
        print(f"🔗 Подключаюсь к БД:{config.DATA_BASE_URL}")


        # Проверяем подключение
        print("\n", config.DATA_BASE_URL, "\n")
        self.engine = create_engine(config.DATA_BASE_URL, echo=True)  # echo=True для дебага
        connection = self.engine.connect()
        connection.close()
        print("✅ Подключение к БД успешно!")

        # Создаем таблицы
        Base.metadata.create_all(self.engine)
        print("✅ Таблицы созданы/проверены!")


        self._Session = sessionmaker(bind=self.engine)

    def add_message(self, session_id, role, content):

        message = DialogMessage(session_id=session_id, role=role, content=content)
        with self._Session() as session:
            session.add(message)
            session.commit()

    def get_session_context(self, session_id):
        with self._Session() as session:
            messages_res = session.execute(select(DialogMessage).where(DialogMessage.session_id == session_id).order_by(DialogMessage.created_at.desc()).limit(15)).scalars().all()

        context = []
        if messages_res is not None:
            lenchik = len(messages_res) - 1
            for i in range(lenchik, -1, -1):
                if messages_res[i].role == "user":
                    context.append(f"Пользователь : {messages_res[i].content}")
                else:
                    context.append(f"Ассистент : {messages_res[i].content}")
                print(messages_res[i].created_at)

        print("\n", context)
        print(messages_res[0].created_at, "\n")


        with self._Session() as session:

            session.execute(delete(DialogMessage).where(DialogMessage.created_at < messages_res[len(messages_res) - 1].created_at))
            session.commit()



        return "\n".join(context)

    def create_session(self, user_id):
        sessi = Sessions(user_id=str(user_id))
        ids = None
        with self._Session() as session:
            session.add(sessi)
            ids = sessi.id
            session.commit()

        return ids

    def get_session_id(self, user_id):
        with self._Session() as session:
            session_id = session.execute(select(Sessions.id).where(Sessions.user_id == user_id)).scalar()


        return session_id