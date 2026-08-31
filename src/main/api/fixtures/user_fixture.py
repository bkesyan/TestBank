import pytest
from sqlalchemy.orm import sessionmaker

from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.generators.model_generator import RandomModelGenerator
from src.main.api.db.engine import engine
from src.main.api.db.models.user_table import User

@pytest.fixture
def create_user_request(api_manager):
    user_request = RandomModelGenerator.generate(CreateUserRequest)
    api_manager.admin_steps.create_user(user_request)
    return user_request


@pytest.fixture
def sender_account(create_user_request, api_manager):
    return api_manager.user_steps.create_account(create_user_request)


@pytest.fixture
def receiver_account(api_manager):
    user_request = RandomModelGenerator.generate(CreateUserRequest)
    api_manager.admin_steps.create_user(user_request)
    return api_manager.user_steps.create_account(user_request)


@pytest.fixture
def credit_user_request(api_manager):
    user_request = RandomModelGenerator.generate(CreateUserRequest)
    api_manager.admin_steps.create_user(user_request)

    db_session = sessionmaker(bind=engine)()
    user_from_db = None

    try:
        user_from_db = db_session.query(User).filter_by(
            username=user_request.username
        ).first()

        assert user_from_db is not None

        user_from_db.role = "ROLE_CREDIT_SECRET"
        db_session.commit()

        yield user_request

    finally:
        if user_from_db is not None:
            user_from_db.role = "ROLE_USER"
            db_session.commit()

        db_session.close()