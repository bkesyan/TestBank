import pytest
from sqlalchemy.orm import sessionmaker

from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.generators.model_generator import RandomModelGenerator
from src.main.api.db.engine import engine
from src.main.api.db.models.user_table import User
from src.main.api.models.credit_request import CreditRequest
from src.main.api.models.login_user_request import LoginUserRequest
from src.main.api.models.deposit_request import DepositRequest
from src.main.api.generators.operation_data_generator import OperationDataGenerator
from src.main.api.models.transfer_request import TransferRequest
from src.main.api.models.repay_request import RepayRequest

@pytest.fixture
def create_user_request(api_manager):
    user_request = RandomModelGenerator.generate(CreateUserRequest)
    api_manager.admin_steps.create_user(user_request)
    return user_request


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
@pytest.fixture
def login_user_request(create_user_request):
    return LoginUserRequest(
        username=create_user_request.username,
        password=create_user_request.password
    )

@pytest.fixture
def wrong_password_login_user_request(create_user_request):
    return LoginUserRequest(
        username=create_user_request.username,
        password=OperationDataGenerator.get_wrong_password()
    )


@pytest.fixture
def credit_login_user_request(credit_user_request):
    return LoginUserRequest(
        username=credit_user_request.username,
        password=credit_user_request.password
    )


@pytest.fixture
def wrong_credit_login_user_request(credit_user_request):
    return LoginUserRequest(
        username=credit_user_request.username,
        password=OperationDataGenerator.get_wrong_password()
    )



