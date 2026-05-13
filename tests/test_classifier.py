"""Tests for path classification per SPEC."""

from __future__ import annotations

from urlsmith.classifier import classify_url


def test_api_path() -> None:
    tags = classify_url("https://ex.com/api/v1/users")
    assert "api" in tags


def test_admin() -> None:
    assert "admin" in classify_url("https://ex.com/admin")


def test_login_auth_tags() -> None:
    tags = classify_url("https://ex.com/login")
    assert "auth" in tags
    assert "login" in tags


def test_logout() -> None:
    tags = classify_url("https://ex.com/logout")
    assert "auth" in tags
    assert "logout" in tags


def test_signup_register() -> None:
    assert "signup" in classify_url("https://ex.com/signup")
    assert "signup" in classify_url("https://ex.com/register")


def test_reset_password_tags() -> None:
    tags = classify_url("https://ex.com/reset-password")
    assert "auth" in tags
    assert "password-reset" in tags


def test_graphql_api_tags() -> None:
    tags = classify_url("https://ex.com/graphql")
    assert "api" in tags
    assert "graphql" in tags


def test_swagger_openapi_paths() -> None:
    assert "swagger" in classify_url("https://ex.com/swagger.json")
    assert "swagger" in classify_url("https://ex.com/openapi.json")
    tags = classify_url("https://ex.com/api-docs")
    assert "api" in tags
    assert "swagger" in tags


def test_js_css_static() -> None:
    js_tags = classify_url("https://ex.com/static/app.js")
    assert "static" in js_tags
    assert "javascript" in js_tags
    css_tags = classify_url("https://ex.com/assets/main.css")
    assert "static" in css_tags
    assert "css" in css_tags


def test_env_config_interesting() -> None:
    tags = classify_url("https://ex.com/.env")
    assert "config" in tags
    assert "interesting" in tags


def test_parameterized_tag() -> None:
    assert "parameterized" in classify_url("https://ex.com/a?x=1")


def test_archive_backup_interesting() -> None:
    tags = classify_url("https://ex.com/dump.zip")
    assert "archive" in tags
    assert "backup" in tags
    assert "interesting" in tags
