"""
Mock LinkedIn API for testing post creation and rate limits.
"""

from typing import Dict, Any, Optional, List
from dataclasses import dataclass
from datetime import datetime, timedelta


@dataclass
class MockLinkedInPost:
    """Mock LinkedIn post."""
    id: str
    author: str
    text: str
    created_at: str
    visibility: str = "PUBLIC"
    likes: int = 0
    comments: int = 0
    shares: int = 0

    def to_api_format(self) -> Dict[str, Any]:
        """Convert to LinkedIn API format."""
        return {
            "id": self.id,
            "author": f"urn:li:person:{self.author}",
            "lifecycleState": "PUBLISHED",
            "specificContent": {
                "com.linkedin.ugc.ShareContent": {
                    "shareCommentary": {
                        "text": self.text
                    },
                    "shareMediaCategory": "NONE"
                }
            },
            "visibility": {
                "com.linkedin.ugc.MemberNetworkVisibility": self.visibility
            },
            "created": {"time": self.created_at},
            "lastModified": {"time": self.created_at},
            "engagement": {
                "likes": self.likes,
                "comments": self.comments,
                "shares": self.shares
            }
        }


class MockLinkedInAPI:
    """Mock LinkedIn API client."""

    def __init__(self):
        self.posts: List[MockLinkedInPost] = []
        self._next_id = 1
        self._api_calls: List[Dict[str, Any]] = []
        self._rate_limit_calls: List[datetime] = []
        self._rate_limit_per_day = 100

    def _generate_id(self) -> str:
        """Generate unique post ID."""
        post_id = f"urn:li:share:{self._next_id:010d}"
        self._next_id += 1
        return post_id

    def _log_api_call(self, method: str, **kwargs) -> None:
        """Log API call for testing."""
        self._api_calls.append({
            "method": method,
            "timestamp": datetime.now().isoformat(),
            **kwargs
        })

    def _check_rate_limit(self) -> None:
        """Check rate limiting (100 posts per day)."""
        now = datetime.now()
        cutoff = now - timedelta(days=1)

        # Remove old calls
        self._rate_limit_calls = [
            call for call in self._rate_limit_calls
            if call > cutoff
        ]

        if len(self._rate_limit_calls) >= self._rate_limit_per_day:
            raise Exception(f"Rate limit exceeded: {self._rate_limit_per_day} posts per day")

        self._rate_limit_calls.append(now)

    def create_post(
        self,
        text: str,
        author: str = "me",
        visibility: str = "PUBLIC"
    ) -> Dict[str, Any]:
        """Create LinkedIn post."""
        self._check_rate_limit()
        self._log_api_call("create_post", text_length=len(text), visibility=visibility)

        post = MockLinkedInPost(
            id=self._generate_id(),
            author=author,
            text=text,
            created_at=datetime.now().isoformat(),
            visibility=visibility
        )

        self.posts.append(post)

        return {
            "id": post.id,
            "created": {"time": post.created_at},
            "status": "SUCCESS"
        }

    def get_post(self, post_id: str) -> Dict[str, Any]:
        """Get post by ID."""
        self._log_api_call("get_post", post_id=post_id)

        for post in self.posts:
            if post.id == post_id:
                return post.to_api_format()

        raise Exception(f"Post not found: {post_id}")

    def delete_post(self, post_id: str) -> Dict[str, Any]:
        """Delete post."""
        self._log_api_call("delete_post", post_id=post_id)

        for post in self.posts:
            if post.id == post_id:
                self.posts.remove(post)
                return {"status": "SUCCESS"}

        raise Exception(f"Post not found: {post_id}")

    def list_posts(self, author: str = "me", limit: int = 10) -> Dict[str, Any]:
        """List posts by author."""
        self._log_api_call("list_posts", author=author, limit=limit)

        filtered = [p for p in self.posts if p.author == author]
        filtered = filtered[:limit]

        return {
            "elements": [p.to_api_format() for p in filtered],
            "paging": {
                "count": len(filtered),
                "start": 0,
                "total": len([p for p in self.posts if p.author == author])
            }
        }

    def get_api_calls(self) -> List[Dict[str, Any]]:
        """Get all API calls (for testing)."""
        return self._api_calls

    def reset(self) -> None:
        """Reset all data."""
        self.posts.clear()
        self._api_calls.clear()
        self._rate_limit_calls.clear()
        self._next_id = 1

    def simulate_engagement(self, post_id: str, likes: int = 0, comments: int = 0, shares: int = 0) -> None:
        """Simulate engagement on post (for testing)."""
        for post in self.posts:
            if post.id == post_id:
                post.likes += likes
                post.comments += comments
                post.shares += shares
                return

        raise Exception(f"Post not found: {post_id}")


def build_mock_linkedin_client() -> MockLinkedInAPI:
    """Build mock LinkedIn client."""
    return MockLinkedInAPI()
