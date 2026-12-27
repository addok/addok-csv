import uuid

import pytest
from falcon import testing


def pytest_configure():
    from addok import hooks
    import addok_csv

    hooks.register(addok_csv)


class Client(testing.TestClient):
    """Send forms with files, which Falcon's test client does not do."""

    def post(self, path, files, data=None, **kwargs):
        parts = [
            (f'name="{name}"; filename="{filename}"', content)
            for name, (content, filename) in files.items()
        ]
        for name, values in (data or {}).items():
            for value in values if isinstance(values, list) else [values]:
                parts.append((f'name="{name}"', value))
        boundary = uuid.uuid4().hex
        body = b""
        for name, content in parts:
            if isinstance(content, str):
                content = content.encode()
            head = f"--{boundary}\r\nContent-Disposition: form-data; {name}\r\n\r\n"
            body += head.encode() + content + b"\r\n"
        body += f"--{boundary}--\r\n".encode()
        content_type = f"multipart/form-data; boundary={boundary}"
        return self.simulate_post(
            path, body=body, headers={"Content-Type": content_type}, **kwargs
        )


@pytest.fixture
def client(app):
    return Client(app)
