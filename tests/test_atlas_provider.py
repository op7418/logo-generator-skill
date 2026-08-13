import importlib.util
import io
import tempfile
import unittest
from pathlib import Path
from unittest import mock
from PIL import Image


SCRIPT = Path(__file__).parents[1] / "scripts" / "generate_showcase.py"
SPEC = importlib.util.spec_from_file_location("generate_showcase", SCRIPT)
showcase = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(showcase)


class Response:
    def __init__(self, body=None, content=b"PNG", redirect=False):
        self._body = body or {}
        self._content = content
        self.is_redirect = redirect
        self.headers = {}

    def raise_for_status(self):
        return None

    def json(self):
        return self._body

    def iter_content(self, _size):
        yield self._content


class AtlasProviderTests(unittest.TestCase):
    def test_api_error_does_not_echo_key(self):
        response = Response({"code": "500", "message": "request failed"})
        with self.assertRaisesRegex(RuntimeError, "request failed"):
            showcase._atlas_data(response)

    def test_download_rejects_untrusted_host(self):
        with self.assertRaisesRegex(RuntimeError, "untrusted"):
            showcase._validate_atlas_output_url("https://127.0.0.1/file.png")

    def test_download_does_not_forward_authorization(self):
        image_bytes = io.BytesIO()
        Image.new("RGB", (2, 2), "white").save(image_bytes, format="JPEG")
        with tempfile.TemporaryDirectory() as directory, mock.patch.object(
            showcase.requests, "get", return_value=Response(content=image_bytes.getvalue())
        ) as request:
            output = str(Path(directory) / "showcase.png")
            showcase._download_atlas_output(
                "https://atlas-media.oss-us-west-1.aliyuncs.com/file.png", output
            )
            self.assertNotIn("Authorization", request.call_args.kwargs["headers"])
            with Image.open(output) as generated:
                self.assertEqual(generated.format, "PNG")

    def test_generation_posts_once_and_polls(self):
        submit = Response({"code": "200", "data": {"id": "prediction-1"}})
        completed = Response(
            {
                "code": "200",
                "data": {
                    "status": "completed",
                    "outputs": [
                        "https://atlas-media.oss-us-west-1.aliyuncs.com/file.png"
                    ],
                },
            }
        )
        with mock.patch.object(
            showcase, "_upload_atlas_reference", return_value="https://example.com/input.png"
        ), mock.patch.object(
            showcase, "ATLASCLOUD_API_KEY", "test-key"
        ), mock.patch.object(showcase.requests, "post", return_value=submit) as post, mock.patch.object(
            showcase.requests, "get", return_value=completed
        ), mock.patch.object(showcase.time, "sleep"), mock.patch.object(
            showcase, "_download_atlas_output"
        ):
            self.assertTrue(showcase._generate_atlas_showcase("prompt", "input.png", "out.png"))
        post.assert_called_once()


if __name__ == "__main__":
    unittest.main()
