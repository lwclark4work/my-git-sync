from pathlib import Path

from my_git_sync.registry import (
    _normalize_entry,
    add_repo_entry,
    load_registry,
    parse_url_or_slug,
    save_registry,
    starter_data,
)


def test_legacy_github_field_is_normalized(tmp_path: Path) -> None:
    reg = tmp_path / "registry.json"
    save_registry(
        reg,
        {
            "version": 1,
            "repositories": [
                {"github": "octocat/Hello-World", "folder": "hello"},
                {"url": "https://gitlab.com/acme/proj.git"},
            ],
        },
    )
    repos, _ = load_registry(reg)
    assert len(repos) == 2
    assert repos[0].url == "https://github.com/octocat/Hello-World.git"
    assert repos[0].folder == "hello"
    assert repos[0].name == "hello"
    assert repos[1].url == "https://gitlab.com/acme/proj.git"


def test_invalid_github_slug_is_skipped(tmp_path: Path) -> None:
    reg = tmp_path / "registry.json"
    save_registry(reg, {"version": 1, "repositories": [{"github": "not-a-slug"}]})
    repos, _ = load_registry(reg)
    assert repos == []


def test_add_repo_entry_dedupes() -> None:
    data = starter_data()
    assert add_repo_entry(data, url="https://github.com/owner/repo.git") is True
    assert add_repo_entry(data, url="https://github.com/owner/repo.git") is False
    assert len(data["repositories"]) == 1


def test_parse_url_or_slug() -> None:
    assert (
        parse_url_or_slug("octocat/Hello-World")
        == "https://github.com/octocat/Hello-World.git"
    )
    assert (
        parse_url_or_slug("https://gitlab.com/acme/p.git")
        == "https://gitlab.com/acme/p.git"
    )
    assert (
        parse_url_or_slug("git@github.com:owner/repo.git")
        == "git@github.com:owner/repo.git"
    )


def test_repo_name_derivation() -> None:
    assert _normalize_entry({"url": "https://gitlab.com/acme/proj.git"}).name == "proj"
    assert (
        _normalize_entry({"url": "git@github.com:owner/repo.git"}).name == "repo"
    )
    assert (
        _normalize_entry({"url": "https://example.com/path/no-suffix"}).name
        == "no-suffix"
    )


def test_url_field_takes_precedence_over_legacy(tmp_path: Path) -> None:
    reg = tmp_path / "registry.json"
    save_registry(
        reg,
        {
            "repositories": [
                {
                    "url": "https://gitlab.com/acme/p.git",
                    "github": "ignored/wrong",
                }
            ]
        },
    )
    repos, _ = load_registry(reg)
    assert repos[0].url == "https://gitlab.com/acme/p.git"
