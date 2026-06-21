import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from x import _xquik_result_from_body, _xquik_search_path, xquik


def test_xquik_connection_uses_api_key_header() -> None:
    assert xquik.auth_header_name == "x-api-key"
    assert xquik.auth_header_format == "{api_key}"


def test_xquik_search_path_encodes_query_and_cursor() -> None:
    path = _xquik_search_path("from:openai AI", 25, "next cursor")

    assert path == "/x/tweets/search?q=from%3Aopenai%20AI&limit=25&cursor=next%20cursor"


def test_xquik_search_path_clamps_limit() -> None:
    assert _xquik_search_path("python", 250, None) == "/x/tweets/search?q=python&limit=100"
    assert _xquik_search_path("python", 0, None) == "/x/tweets/search?q=python&limit=1"


def test_xquik_result_from_body_maps_tweet_fields() -> None:
    result = _xquik_result_from_body(
        {
            "tweets": [
                {
                    "id": "123",
                    "text": "hello",
                    "createdAt": "2026-06-21T09:00:00.000Z",
                    "conversationId": "456",
                    "lang": "en",
                    "retweetCount": 2,
                    "replyCount": 3,
                    "likeCount": 5,
                    "quoteCount": 7,
                    "viewCount": 11,
                    "bookmarkCount": 13,
                    "author": {"id": "42"},
                }
            ],
            "next_cursor": "cursor-1",
        }
    )

    assert result.success is True
    assert result.meta == {"result_count": 1, "next_token": "cursor-1"}
    assert result.data == [
        {
            "id": "123",
            "text": "hello",
            "public_metrics": {
                "retweet_count": 2,
                "reply_count": 3,
                "like_count": 5,
                "quote_count": 7,
                "impression_count": 11,
                "bookmark_count": 13,
            },
            "author_id": "42",
            "created_at": "2026-06-21T09:00:00.000Z",
            "conversation_id": "456",
            "lang": "en",
        }
    ]
