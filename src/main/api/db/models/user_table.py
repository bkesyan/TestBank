
from sqlalchemy import Column, Integer, String, DateTime
from src.main.api.db.base import Base


class User(Base):
    __tablename__ = 'user'
    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String, unique=True, nullable=False)
    password = Column(String, nullable=False)
    role = Column(String, nullable=False)
    deleted_at = Column(DateTime, nullable=False)

    @classmethod
    def get_user_by_username(cls, db_session, username):
        return db_session.query(cls).filter_by(username=username).first()



    def __repr__(self):
        return f"<User(id={self.id}, username={self.username}), role={self.role}, deleted_at={self.deleted_at}>"