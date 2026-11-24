from playwright.sync_api import Page, expect
from uuid import uuid4

import pytest
import httpx
from uuid import uuid4

BASE_URL = "http://127.0.0.1:8001"


@pytest.fixture
def issue_title():
    title = f"E2E issue {uuid4().hex[:8]}"

    # Give the unique title to the test
    yield title

    # Teardown: run even if the test assertion fails
    with httpx.Client(base_url=BASE_URL) as api:
        response = api.get("/issues")
        response.raise_for_status()

        for issue in response.json()["issues"]:
            if issue["title"] == title:
                delete_response = api.delete(f"/issues/{issue['id']}")
                delete_response.raise_for_status()


@pytest.fixture
def two_issue_titles():
    titles = [
        f"E2E issue A {uuid4().hex[:8]}",
        f"E2E issue B {uuid4().hex[:8]}",
    ]

    yield titles

    # Teardown: remove records created by this test
    with httpx.Client(base_url=BASE_URL) as api:
        response = api.get("/issues")
        response.raise_for_status()

        for issue in response.json()["issues"]:
            if issue["title"] in titles:
                delete_response = api.delete(f"/issues/{issue['id']}")
                delete_response.raise_for_status()


def test_homepage_title(page: Page):
    page.goto(BASE_URL)

    expect(page.get_by_role("heading", name="IssueFlow")).to_be_visible()


def test_create_form_visible(page: Page):
    page.goto(BASE_URL)

    expect(page.get_by_placeholder("Enter issue title")).to_be_visible()

    expect(page.get_by_role("button", name="Add Issue")).to_be_visible()


def test_issues_table_visible(page: Page):
    page.goto(BASE_URL)
    expect(page.get_by_role("table")).to_be_visible()
    expect(page.get_by_role("columnheader", name="Title")).to_have_text("Title")
    expect(page.get_by_role("columnheader", name="Status")).to_have_text("Status")


def test_issue_crud_workflow(page: Page, issue_title: str):
    page.goto(BASE_URL)

    page.get_by_placeholder("Enter issue title").fill(issue_title)
    page.get_by_role("button", name="Add Issue").click()

    # Locate the table row containing title
    row = page.locator("#issues-body tr").filter(has_text=issue_title)
    # Assert the row is visible
    expect(row).to_have_count(1)
    expect(row).to_be_visible()

    status_cell = row.locator("td").nth(2)
    expect(status_cell).to_have_text("open")

    # Close
    row.get_by_role("button", name="Close").click()
    expect(status_cell).to_have_text("closed")

    # Reopen
    row.get_by_role("button", name="Reopen").click()
    expect(status_cell).to_have_text("open")

    # Delete
    row.get_by_role("button", name="Delete").click()
    expect(row).to_have_count(0)


def test_empty_title_validation(page: Page):
    page.goto(BASE_URL)

    # Locate the title input
    # Fill it with an empty string ""
    title_input = page.get_by_placeholder("Enter issue title")
    title_input.fill("")
    page.get_by_role("button", name="Add Issue").click()

    # Verify that the input is invalid because
    # the required field is empty.
    value_missing = title_input.evaluate("(element) => element.validity.valueMissing")
    assert value_missing is True

    # Verify that "Issue created successfully"
    # is NOT displayed
    expect(page.locator("#message")).not_to_have_text("Issue created successfully")


def test_create_issue_after_reload(page: Page, issue_title: str):
    page.goto(BASE_URL)

    # Create an Issue using issue_title
    page.get_by_placeholder("Enter issue title").fill(issue_title)
    page.get_by_role("button", name="Add Issue").click()

    # Locate the matching table row
    row = page.locator("#issues-body tr").filter(has_text=issue_title)
    expect(row).to_have_count(1)
    page.reload()

    # Verify the Issue still exists
    # and its status is "open"
    expect(row).to_be_visible()
    status_cell = row.locator("td").nth(2)
    expect(status_cell).to_have_text("open")


def test_status_persistence_after_reload(page: Page, issue_title: str):
    page.goto(BASE_URL)

    page.get_by_placeholder("Enter issue title").fill(issue_title)
    page.get_by_role("button", name="Add Issue").click()
    row = page.locator("#issues-body tr").filter(has_text=issue_title)
    status_cell = row.locator("td").nth(2)
    expect(status_cell).to_have_text("open")

    row.get_by_role("button", name="Close").click()
    expect(status_cell).to_have_text("closed")
    page.reload()

    expect(status_cell).to_have_text("closed")

    row.get_by_role("button", name="Reopen").click()

    expect(status_cell).to_have_text("open")
    page.reload()
    expect(status_cell).to_have_text("open")


def test_get_issues_api_failure(page: Page):
    # Intercept GET /issues using page.route()
    # Simulate HTTP 500
    page.route(
        "**/issues",
        lambda route: route.fulfill(
            status=500,
            content_type="application/json",
            body='{"detail":"Internal server error"}',
        ),
    )

    page.goto(BASE_URL)
    expect(page.locator("#message")).to_have_text("Failed to load issues")


def test_update_only_selected_issue(page: Page, two_issue_titles: list[str]):
    page.goto(BASE_URL)

    title_a, title_b = two_issue_titles
    title_input = page.get_by_placeholder("Enter issue title")
    add_button = page.get_by_role("button", name="Add Issue")

    title_input.fill(title_a)
    add_button.click()
    a_row = page.locator("#issues-body tr").filter(has_text=title_a)
    expect(a_row).to_have_count(1)
    expect(title_input).to_have_value("")

    title_input.fill(title_b)
    add_button.click()
    b_row = page.locator("#issues-body tr").filter(has_text=title_b)
    expect(b_row).to_have_count(1)
    expect(title_input).to_have_value("")

    # Verify both Issues initially have status "open"
    status_cell_a = a_row.locator("td").nth(2)
    status_cell_b = b_row.locator("td").nth(2)

    expect(status_cell_a).to_have_text("open")
    expect(status_cell_b).to_have_text("open")

    # Click Close only inside Issue A's row
    a_row.get_by_role("button", name="Close").click()

    # Verify:
    # Issue A status == "closed"
    # Issue B status == "open"
    expect(status_cell_a).to_have_text("closed")
    expect(status_cell_b).to_have_text("open")
    page.reload()

    expect(status_cell_a).to_have_text("closed")
    expect(status_cell_b).to_have_text("open")


def test_update_issue_ui_and_api(page: Page, issue_title: str):
    page.goto(BASE_URL)

    # Create an Issue using issue_title
    page.get_by_placeholder("Enter issue title").fill(issue_title)
    page.get_by_role("button", name="Add Issue").click()

    # Locate the matching row
    # Assert exactly one matching row exists
    row = page.locator("#issues-body tr").filter(has_text=issue_title)
    expect(row).to_have_count(1)

    issue_id_txt = row.locator("td").nth(0).inner_text()
    issue_id = int(issue_id_txt)

    status_cell = row.locator("td").nth(2)
    row.get_by_role("button", name="Close").click()
    expect(status_cell).to_have_text("closed")
    page.reload()

    with httpx.Client(base_url=BASE_URL) as api:
        response = api.get(f"/issues/{issue_id}")
        assert response.status_code == 200
        db_response = response.json()

        assert db_response["id"] == issue_id
        assert db_response["title"] == issue_title
        assert db_response["status"] == "closed"
