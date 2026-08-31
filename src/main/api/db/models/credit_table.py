from sqlalchemy import Column, Integer, Float, ForeignKey, DateTime
from src.main.api.db.base import Base




class Credit(Base):
    __tablename__ = "credit"
    id = Column(Integer, primary_key=True, autoincrement=True)
    account_id = Column(Integer, ForeignKey("account.id"), nullable=False)
    amount = Column(Float, nullable=False)
    term_months = Column(Integer, nullable=False)
    balance = Column(Float, nullable=False)
    created_at = Column(DateTime, nullable=False)

    @classmethod
    def get_credit_by_id(cls, db_session, credit_id):
        return db_session.query(cls).filter_by(id=credit_id).first()

    @classmethod
    def get_credit_by_account_id(cls, db_session, account_id):
        return db_session.query(cls).filter_by(account_id=account_id).first()