import pytest
from playwright.sync_api import Browser


@pytest.mark.api
@pytest.mark.parametrize("role", ["primary"])
def test_api_login_authenticated_context(
    browser: Browser,
    app_config: dict,
    get_auth_session,
    test_logger,
    role: str,
):
    auth = get_auth_session(role)
    context = browser.new_context(
        base_url=app_config["base_url"],
        extra_http_headers={"Authorization": f"Bearer {auth['token']}"},
    )
    try:
        resp = context.request.get("/contacts")
        if resp.status == 401:
            test_logger.warning("Token rejected early for role=%s; renewing", role)
            auth = get_auth_session(role, force_refresh=True)
            context.close()
            context = browser.new_context(
                base_url=app_config["base_url"],
                extra_http_headers={"Authorization": f"Bearer {auth['token']}"},
            )
            resp = context.request.get("/contacts")
        assert resp.ok
    finally:
        context.close()


@pytest.mark.api
@pytest.mark.parametrize("role", ["primary"])
def test_api_add_authenticated_context(
    browser: Browser,
    app_config: dict,
    get_auth_session,
    test_logger,
    role: str,
):
    auth = get_auth_session(role)
    context = browser.new_context(
        base_url=app_config["base_url"],
        extra_http_headers={"Authorization": f"Bearer {auth['token']}"},
    )
    payload = {
        "firstName": "John",
        "lastName": "Doe",
        "birthdate": "1970-01-01",
        "email": "jdoe@fake.com",
        "phone": "8005555555",
        "street1": "1 Main St.",
        "street2": "Apartment A",
        "city": "Anytown",
        "stateProvince": "KS",
        "postalCode": "12345",
        "country": "USA"
    }
    try:
        resp = context.request.post("/contacts" , data = payload)
        if resp.status == 401:
            test_logger.warning("Token rejected early for role=%s; renewing", role)
            auth = get_auth_session(role, force_refresh=True)
            context.close()
        context = browser.new_context(
            base_url=app_config["base_url"],
            extra_http_headers={"Authorization": f"Bearer {auth['token']}"},
        )
        resp = context.request.get("/contacts")
        assert resp.ok
        test_logger.info(resp.json())
        resp_json = resp.json()[0]
        assert isinstance(resp.json() , list)
        assert len(resp.json()) > 1
        assert type(resp_json['_id'])== str
        assert payload['firstName'] == resp_json['firstName']
        assert resp.ok
    finally:
        context.close()